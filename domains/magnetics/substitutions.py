"""Matched substitutions and sampled refutations. Keep sources separate."""
import csv
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations, product

from lakatos.protocols import sampled
from lakatos.refuter import Conjecture, refute
from .branch_data import GROUP, Observation
from .composition import ELEMENTS
from .pilot import BAND
from .records import DATA, UNIT, external, paper, ticks

WIDTH = 2 * BAND


@dataclass(frozen=True)
class Pair:
    a: str
    b: str
    left: int
    right: int
    nv: int
    vy: int

    @property
    def delta(self):
        return self.right - self.left

    def record(self):
        return {"a": self.a, "b": self.b, "from": self.left / UNIT,
                "to": self.right / UNIT, "nv": self.nv, "vy": self.vy}


def pairs(rows, site=0):
    """Identical prototype, valences and spectators. Orient by increasing period."""
    groups = defaultdict(list)
    for r in rows:
        atoms = r.elements
        key = r.prototype, r.features, atoms[:site] + atoms[site+1:]
        groups[key].append(r)
    for group in groups.values():
        ordered = sorted(group, key=lambda r: ELEMENTS[r.elements[site]].period)
        for a, b in combinations(ordered, 2):
            if ELEMENTS[a.elements[site]].period == ELEMENTS[b.elements[site]].period:
                raise ValueError("cannot orient a same-period pair")
            yield Pair(a.formula, b.formula, a.moment, b.moment, a.nv, a.features[2])


def regular(rows):
    return [Observation(r.formula, "L21", r.electrons, abs(r.moment)) for r in rows]


def faleev():
    """Table I, m_r. Pd is a boundary case outside the predictor vocabulary."""
    result = []
    with (DATA / "faleev.csv").open(encoding="ascii", newline="") as stream:
        for a, b, y, z, left, right in list(csv.reader(stream))[1:]:
            if (a, b) not in (("Fe", "Ru"), ("Co", "Rh"), ("Ni", "Pd")):
                raise ValueError("unexpected X substitution")
            nv = 2*GROUP[a] + GROUP[y] + GROUP[z]
            result.append(Pair(a+"2"+y+z, b+"2"+y+z, ticks(left), ticks(right), nv, GROUP[y]))
    return result


def panels_for_pairs(data):
    primary = list(pairs(data["L21"]))
    known = {p.a for p in primary}
    archive = list(pairs(regular(external())))
    other = faleev()
    return dict(L21=primary, restored=[p for p in archive if p.a not in known],
                paper=list(pairs(regular([r for group in paper() for r in group]))),
                faleev=[p for p in other if not p.a.startswith("Ni")],
                boundary=[p for p in other if p.a.startswith("Ni")],
                C1b=list(pairs(data["C1b"])))


def counts(batch, width=WIDTH):
    return dict(n=len(batch), down=sum(p.delta < -width for p in batch),
                up=sum(p.delta > width for p in batch),
                inside=sum(abs(p.delta) <= width for p in batch))


def attack(seed, challenge):
    """Does a later X avoid increasing the magnitude by more than two bands?"""
    @sampled
    def test(stage, i):
        p = (seed, challenge)[stage][i]
        ok = p.delta <= WIDTH
        return ok, None if ok else dict(**p.record(), change=p.delta / UNIT), 1

    conjecture = Conjecture(
        "isovalent X", "No increase above 0.30 mu_B for a later-period X",
        test, lambda stage, i: 1 + stage, [(0, i) for i in range(len(seed))],
        boundary=[(1, i) for i in range(len(challenge))])
    result = refute(conjecture, verbose=False)
    return {k: result[k] for k in ("status", "scope", "witness") if k in result}


def predicts_drop(p, rule):
    low, high = rule
    return (low is not None and p.nv < low) or (high is not None and p.vy >= high)


def fit_drop(train):
    """Exploratory grammar chosen after inspection. Disable either clause."""
    low = [None, *sorted({p.nv for p in train})]
    high = [None, *sorted({p.vy for p in train})]

    def key(rule):
        errors = sum(predicts_drop(p, rule) != (p.delta < -WIDTH) for p in train)
        return errors, -rule.count(None)

    return min(product(low, high), key=key)


def classify(predictions):
    outcomes = [(pred, p.delta < -WIDTH) for p, pred in predictions]
    return dict(n=len(outcomes), correct=sum(a == b for a, b in outcomes),
                tp=outcomes.count((True, True)), fp=outcomes.count((True, False)),
                fn=outcomes.count((False, True)), tn=outcomes.count((False, False)),
                misses=[p.a for p, pred in predictions if pred != (p.delta < -WIDTH)])


def transfer(batch, group):
    guesses = []
    majority = []
    for value in sorted({group(p) for p in batch}):
        train = [p for p in batch if group(p) != value]
        rule = fit_drop(train)
        default = 2 * sum(p.delta < -WIDTH for p in train) > len(train)
        for p in batch:
            if group(p) == value:
                guesses.append((p, predicts_drop(p, rule)))
                majority.append((p, default))
    return dict(**classify(guesses), majority=classify(majority)["correct"])


def study(data):
    groups = panels_for_pairs(data)
    first = groups["L21"]
    rule = fit_drop(first)
    atom = {r.formula: r.elements for r in data["L21"]}
    known = set(atom) | {r.formula for g in paper() for r in g}
    fresh = [p for p in groups["faleev"] if {p.a, p.b}.isdisjoint(known)]
    # A pair may share one endpoint with a different source or the primary set.
    by_source = {}
    for name, group in groups.items():
        by_source[name] = dict(**counts(group),
                               above_half=counts(group, UNIT // 2),
                               endpoint_overlap_with_313=[
                                   sum((int(p.a in atom) + int(p.b in atom)) == j for p in group)
                                   for j in range(3)])
    return dict(
        summaries=by_source, full_archive=counts(first + groups["restored"]),
        unseen_in_pilot_or_primary=[p.record() for p in fresh],
        z_swaps={name: counts(list(pairs(rows, 2))) for name, rows in data.items()},
        refutations={k: attack(first, groups[k]) for k in ("restored", "boundary", "C1b")},
        drop=dict(fitted=rule, series=transfer(first, lambda p: atom[p.a][:2]),
                  X=transfer(first, lambda p: atom[p.a][0]),
                  Y=transfer(first, lambda p: atom[p.a][1]),
                  Z=transfer(first, lambda p: atom[p.a][2]),
                  locked={name: classify([(p, predicts_drop(p, rule)) for p in groups[name]])
                          for name in ("L21", "restored", "paper", "faleev")}),
        pairs={name: [p.record() for p in group] for name, group in groups.items()})
