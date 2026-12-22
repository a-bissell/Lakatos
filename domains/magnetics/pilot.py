"""Fit one signed law and test composition guards before a separate DFT diagnostic."""
from dataclasses import asdict
from hashlib import sha256
from itertools import combinations
from random import Random
from statistics import median

from lakatos.empirical import consensus
from lakatos.protocols import sampled
from lakatos.refuter import Conjecture, refute
from lakatos.repair import repair_domain
from .records import DATA, UNIT, external, paper, parse

# Fixed design choices for a retrospective benchmark, not uncertainty estimates.
BAND = 1500
SWEEP = (500, 1000, BAND, 2000, 2500)
FIELDS = ("X", "Y", "Z", "Nv")


def fit(train, tolerance=BAND):
    if any(r.magnitude for r in train):
        raise ValueError("signed training observations required")
    return consensus([(r.features, r.moment) for r in train],
                     unit=UNIT, tolerance=tolerance)


def record(r, model):
    prediction = r.predict(model)
    return dict(formula=r.formula, source=r.source, observed=r.moment / UNIT,
                predicted=prediction / UNIT,
                error=(r.moment - prediction) / UNIT)


def tester(rows, model, tolerance):
    @sampled
    def test(i):
        row = rows[i]
        ok = abs(row.moment - row.predict(model)) <= tolerance
        return ok, None if ok else record(row, model), 1
    return test


def accepts(row, clause):
    field, op, bound = clause
    value = (*row.features, row.electrons)[FIELDS.index(field)]
    return value >= bound if op == ">=" else value <= bound


def matches(row, clauses):
    return all(accepts(row, clause) for clause in clauses)


def restrictions(rows):
    """Up to two composition thresholds. No DFT outputs or formula IDs."""
    clauses = []
    for j, field in enumerate(FIELDS):
        values = sorted({(*r.features, r.electrons)[j] for r in rows})
        clauses += [(field, ">=", v) for v in values[1:]]
        clauses += [(field, "<=", v) for v in values[:-1]]
    choices = {frozenset(range(len(rows))): ()}
    for size in (1, 2):
        for rule in combinations(clauses, size):
            indices = frozenset(i for i, r in enumerate(rows) if matches(r, rule))
            # Fold training-equivalent clauses by shortest, then generation order.
            if len(indices) >= 4:
                choices.setdefault(indices, rule)
    return choices


def restrict(rows, model, tolerance=BAND):
    # Keep the calibrated domain separate from every later test.
    choices = restrictions(rows)
    names = {indices: " and ".join(f"{key}{op}{v}" for key, op, v in clauses)
             or "all" for indices, clauses in choices.items()}
    trace = repair_domain("Heusler band", tester(rows, model, tolerance),
                          names, require_exact=False, max_repairs=len(rows))
    history = [dict(rule=step["description"], scope=step["scope"],
                    rows=len(step["choices"]), witness=step.get("witness"))
               for step in trace["history"]]
    selected = trace.get("selected")
    rule = choices[frozenset(selected)] if selected else None
    return rule, dict(stop=trace["stop"], conditions=rule, history=history,
                      distinct_subsets=len(choices))


def challenge_rule(calibration, unseen, model, rule, tolerance=BAND):
    """Route clean calibration and new predictions through the Lakatos refuter."""
    if {r.formula for r in calibration} & {r.formula for r in unseen}:
        raise ValueError("overlap in evaluation")
    known = [r for r in calibration if matches(r, rule)]
    new = [r for r in unseen if matches(r, rule)]
    if not known or not new:
        return dict(status="NO_COVERAGE", scope="sampled")
    points = known + new
    # The scale is constant. Source changes are not complexity escalations.
    claim = Conjecture("held-out chemistry", "Every selected moment is in band",
                       tester(points, model, tolerance), lambda i: 1,
                       [(i,) for i in range(len(known))],
                       boundary=[(i,) for i in range(len(known), len(points))])
    run = refute(claim, verbose=False)
    return {k: run[k] for k in ("status", "scope", "cases", "witness") if k in run}


def score(rows, model, rule=(), tolerance=BAND):
    chosen = [] if rule is None else [r for r in rows if matches(r, rule)]
    errors = [abs(r.predict(model) - r.moment) for r in chosen]
    return dict(total=len(rows), selected=len(chosen),
                in_band=sum(e <= tolerance for e in errors),
                median_abs_error=round(median(errors) / UNIT, 6) if errors else None)


def compare_sources(original, other, model):
    """Report on magnitudes so that sign conventions cannot create flips."""
    secondary = {r.formula: r for r in other}
    overlap = []
    for r in original:
        if r.formula not in secondary:
            continue
        b = secondary[r.formula]
        expected = abs(r.predict(model))
        overlap.append(dict(formula=r.formula, predicted=expected / UNIT,
                            galanakis=abs(r.moment) / UNIT, matminer=b.moment / UNIT,
                            first_in_band=abs(abs(r.moment) - expected) <= BAND,
                            second_in_band=abs(b.moment - expected) <= BAND))
    return overlap


def polar_cut(rows, model):
    """Largest failure-free subset in a nested family of whole-percent cuts."""
    if not rows or any(r.polarization is None for r in rows):
        raise ValueError("missing polarization")
    # A cut must exclude the highest-polarization failure. This closed-form
    # search is equivalent to testing 0, 1, ..., 100 in order.
    worst = max((r.polarization for r in rows
                 if abs(r.predict(model) - r.moment) > BAND), default=-1)
    cutoff = worst // 100 + 1
    if sum(r.polarization >= 100 * cutoff for r in rows) < 4:
        return None
    return cutoff


def diagnostic(rows, model):
    """Post hoc. Both moment and polarization come from the same DFT run."""
    folds = []
    for x in sorted({parse(r.formula)[0] for r in rows}):
        calibration = [r for r in rows if parse(r.formula)[0] != x]
        test = [r for r in rows if parse(r.formula)[0] == x]
        cut = polar_cut(calibration, model) if calibration else None
        keep = [] if cut is None else [r for r in test if r.polarization >= 100 * cut]
        failures = [dict(record(r, model), polarization_pct=r.polarization / 100)
                    for r in keep if abs(r.moment - r.predict(model)) > BAND]
        folds.append(dict(x=x, cutoff_pct=cut, total=len(test), selected=len(keep),
                          in_band=len(keep) - len(failures), failures=failures))
    return dict(folds=folds, total=len(rows), selected=sum(f["selected"] for f in folds),
                in_band=sum(f["in_band"] for f in folds),
                descriptive={str(p): score([r for r in rows if r.polarization >= 100*p], model)
                             for p in (80, 90, 92, 95, 98, 100)})


def evaluate(train, challenge, panel):
    if not train or not challenge or not panel:
        raise ValueError("all panels must be nonempty")
    if len({r.formula for r in train + challenge}) != len(train) + len(challenge):
        raise ValueError("repeated composition in fit and challenge")
    if any(r.magnitude for r in challenge) or not all(r.magnitude for r in panel):
        raise ValueError("incompatible moment conventions")
    if any(r.polarization is None for r in panel):
        raise ValueError("missing external polarization")
    if len({r.formula for r in panel}) != len(panel):
        raise ValueError("duplicate external composition")

    # Only these fifteen signed observations participate in model selection.
    search = fit(train)
    result = dict(scope="sampled", unit="mu_B/f.u.", band=BAND / UNIT,
                  search=asdict(search))
    if search.model is None:
        return result
    model = search.model
    first, trace = restrict(train, model)
    original = train + challenge
    # The second rule uses the challenge failures. Never score it as held out there.
    revised, revision = restrict(original, model)
    seen = {r.formula for r in original}
    fresh = [r for r in panel if r.formula not in seen]
    if not fresh:
        raise ValueError("no new external compositions")
    ternary = [r for r in fresh if len(set(parse(r.formula))) == 3]
    result.update(
        calibration=score(train, model),
        first_repair=trace,
        challenge=dict(unrestricted=score(challenge, model),
                       restricted=score(challenge, model, first),
                       refuter=challenge_rule(train, challenge, model, first)
                       if first is not None else None),
        revision=revision,
        external_new=dict(unrestricted=score(fresh, model),
                          first=score(fresh, model, first),
                          revised=score(fresh, model, revised),
                          refuter=challenge_rule(original, fresh, model, revised)
                          if revised is not None else None),
        ternary_only=score(ternary, model),
        polarization_diagnostic=diagnostic(fresh, model),
        overlap=compare_sources(original, panel, model),
        paper_rows=[record(r, model) for r in original],
        sensitivity=[dict(band=t / UNIT, training=score(train, model, tolerance=t)["in_band"],
                          challenge=score(challenge, model, tolerance=t)["in_band"],
                          external_new=score(fresh, model, tolerance=t)["in_band"])
                     for t in SWEEP],
    )
    return result


def shuffle_control(rows, observed, draws=99, seed=1907):
    """A descriptive check of the same grammar under shuffled training labels."""
    rng = Random(seed)
    labels = [r.moment for r in rows]
    scores = []
    for _ in range(draws):
        rng.shuffle(labels)
        search = consensus([(row.features, y) for row, y in zip(rows, labels)],
                           unit=UNIT, tolerance=BAND)
        scores.append(search.support)
    return dict(seed=seed, shuffles=draws, max_support=max(scores),
                reached_observed=sum(n >= observed for n in scores))


def run():
    train, challenge = paper()
    result = evaluate(train, challenge, external())
    result["label_shuffle"] = shuffle_control(train, result["search"]["support"])
    result["inputs_lf_sha256"] = {
        name: sha256((DATA / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for name in ("galanakis.csv", "l21.csv")
    }
    return result
