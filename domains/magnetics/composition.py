"""Fit one small composition-only exception to the regular Heusler rule."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from statistics import median
from types import MappingProxyType

from .branch_data import GROUP
from .branches import ANCHOR
from .elements import load_elements
from .pilot import BAND
from .records import UNIT


ELEMENTS = load_elements()
BASE = ("Nv", "vX", "vY", "vZ", "vX-Y", "vX-Z", "vY-Z")
PROPERTIES = ("period", "radius", "chi", "mass", "s", "p", "d", "f")
GRID = range(0, 10 * UNIT + 1, UNIT // 20)


@lru_cache(maxsize=None)
def features(atoms):
    """Only the ordered chemical symbols can enter. Assumes L21 stoichiometry."""
    x, y, z = (GROUP[a] for a in atoms)
    result = dict(zip(BASE, (2*x+y+z, x, y, z, x-y, x-z, y-z)))
    for name in PROPERTIES:
        values = [getattr(ELEMENTS[a], name) for a in atoms]
        for site, value in zip("XYZ", values):
            result[name + site] = value
        if name in ("period", "radius", "chi", "mass"):
            for i, j in combinations(range(3), 2):
                # Quantize decimal subtraction to the precision of the table.
                key = name + "XYZ"[i] + "-" + "XYZ"[j]
                result[key] = round(values[i] - values[j], 8)
                result["abs_" + key] = abs(result[key])
    return MappingProxyType(result)


def baseline(atoms):
    return abs(features(atoms)["Nv"] - ANCHOR) * UNIT


@dataclass(frozen=True)
class Cut:
    name: str
    low: bool
    threshold: float

    def applies(self, f):
        return (f[self.name] <= self.threshold) == self.low

    def __str__(self):
        return f"{self.name} {'<=' if self.low else '>'} {self.threshold}"


@dataclass(frozen=True)
class Rule:
    cuts: tuple = ()
    value: int = 0

    def __call__(self, atoms):
        if self.cuts and all(c.applies(features(atoms)) for c in self.cuts):
            return self.value
        return baseline(atoms)

    def __str__(self):
        if not self.cuts:
            return "baseline"
        return " & ".join(map(str, self.cuts)) + f" => {self.value/UNIT:g}"


def predicates(inputs):
    """Increasing thresholds at training values. Each bit denotes a training row."""
    full = (1 << len(inputs)) - 1
    for name in inputs[0]:
        masks = defaultdict(int)
        for i, f in enumerate(inputs):
            masks[f[name]] |= 1 << i
        low = 0
        for value in sorted(masks)[:-1]:
            low |= masks[value]
            yield Cut(name, True, value), low
            yield Cut(name, False, value), full ^ low


def regions(inputs):
    """At most one elemental cut, on its own or with one valence cut."""
    cuts = list(predicates(inputs))
    for cut, mask in cuts:
        yield (cut,), mask
    for i, (a, left) in enumerate(cuts):
        if a.name not in BASE:
            break
        for b, right in cuts[i+1:]:
            mask = left & right
            if mask and mask != left and mask != right:
                yield (a, b), mask


@lru_cache(maxsize=None)
def family(name):
    if name in BASE:
        return "valence"
    for label in PROPERTIES:
        if name.removeprefix("abs_").startswith(label):
            return "orbital" if label in ("s", "p", "d", "f") else label
    raise ValueError(name)


FAMILIES = ("valence", "period", "radius", "chi", "mass", "orbital")


def fit(train):
    """Return matched valence and enriched rules. No inputs from outside train."""
    if not train or any(r.prototype != "L21" for r in train):
        raise ValueError("need regular L21 training rows")
    inputs = [features(r.elements) for r in train]
    hits = 0
    constants = defaultdict(int)
    for i, r in enumerate(train):
        if abs(baseline(r.elements) - r.moment) <= BAND:
            hits |= 1 << i
        for value in GRID:
            if abs(value - r.moment) <= BAND:
                constants[value] |= 1 << i
    # Discard an override if even rescuing every possible miss cannot
    # reach the incumbent score. This does not change the optimum.
    candidates = sorted(((mask & ~hits).bit_count(), -v, mask)
                        for v, mask in constants.items())[::-1]
    best = dict.fromkeys(FAMILIES, (0, 0, 0, 0, 0))
    rules = dict.fromkeys(FAMILIES, Rule())
    for cuts, mask in regions(inputs):
        label = family(cuts[-1].name)
        score = max(best[label], best["valence"])
        previous = mask & hits
        cost = previous.bit_count()
        if mask.bit_count() - cost < score[0]:
            continue
        for possible, minus_value, cover in candidates:
            if possible < score[0]:
                break
            gain = (mask & cover).bit_count() - cost
            if gain < score[0]:
                continue
            key = (gain, -len(cuts), -int(label != "valence"), -(previous & ~cover).bit_count(), minus_value)
            if key > score:
                best[label] = score = key
                rules[label] = Rule(cuts, -minus_value)
    rules["enriched"] = rules[max(FAMILIES, key=best.get)]
    for label in FAMILIES[1:]:
        if best["valence"] >= best[label]:
            rules[label] = rules["valence"]
    return rules


def partitions(rows, split):
    """Hold every X2YZ series together under the primary valence-series split."""
    groups = defaultdict(list)
    for r in rows:
        if split == "series":
            key = r.features[1:3]
        elif split == "XY":
            key = r.elements[:2]
        else:
            key = (r.elements[("X", "Y", "Z").index(split)],)
        groups[key].append(r)
    for key, test in sorted(groups.items()):
        yield "/".join(map(str, key)), test


def neighbors(atoms, training, k=5):
    """Unrestricted predictions. All ties at the kth distance enter the median."""
    f = features(atoms)
    distances = []
    for g, moment in training:
        dv = sum(abs(f["v"+j] - g["v"+j]) for j in "XYZ")
        dp = sum(abs(f["period"+j] - g["period"+j]) for j in "XYZ")
        distances.append((dv, dv + dp, moment))
    for index in (0, 1):
        radius = sorted(d[index] for d in distances)[min(k, len(distances))-1]
        yield median(d[2] for d in distances if d[index] <= radius)


MODELS = ("baseline", "valence", "enriched", *FAMILIES[1:], "knn_valence", "knn_period")


def evaluate(train, test):
    """Score a disjoint panel. Keep a formula-level prediction ledger in ticks."""
    if any(len({r.formula for r in rows}) != len(rows) for rows in (train, test)):
        raise ValueError("duplicate formula within a panel")
    if {r.formula for r in train} & {r.formula for r in test}:
        raise ValueError("overlapping formulas")
    if not test or any(r.prototype != "L21" for r in test):
        raise ValueError("need regular L21 test rows")
    rules = fit(train)
    training = [(features(r.elements), r.moment) for r in train]
    predictions = {}
    for r in test:
        atoms = r.elements
        predictions[r.formula] = (baseline(atoms), *(rules[m](atoms) for m in MODELS[1:-2]),
                                  *neighbors(atoms, training))
    return (str(rules["valence"]), str(rules["enriched"])), predictions


def metrics(rows, estimates):
    errors = [abs(estimates[r.formula] - r.moment) for r in rows]
    return dict(hits=sum(e <= BAND for e in errors),
                above_band_hits=sum(e <= BAND and r.moment > BAND
                                    for e, r in zip(errors, rows)),
                mae=round(sum(errors) / len(errors) / UNIT, 5),
                median=median(errors) / UNIT)


def compare(rows, predictions):
    results = {k: metrics(rows, {f: p[i] for f, p in predictions.items()})
               for i, k in enumerate(MODELS)}
    changes = {"gains": [], "losses": []}
    for r in rows:
        _, before, after = (abs(x - r.moment) <= BAND for x in predictions[r.formula][:3])
        if before != after:
            changes["gains" if after else "losses"].append(r.formula)
    return dict(n=len(rows), **results, **changes)


def grouped(rows, split):
    predictions, rules = {}, []
    for group, test in partitions(rows, split):
        exclude = set(test)
        chosen, ledger = evaluate([r for r in rows if r not in exclude], test)
        predictions.update(ledger)
        rules.append((group, *chosen))
    results = compare(rows, predictions)
    results["folds"] = len(rules)
    results["rules"] = {key: dict(Counter(r[i] for r in rules))
                        for i, key in enumerate(("valence", "enriched"), 1)}
    return results, rules, predictions
