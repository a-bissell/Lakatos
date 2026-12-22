"""Audit the composition override against a small direct search."""
from dataclasses import replace
from itertools import combinations
import re

import pytest

from domains.magnetics.branch_data import Observation, panels
from domains.magnetics.composition import (BASE, Cut, evaluate, features, fit,
                                           grouped, metrics, neighbors, partitions)
from domains.magnetics.records import UNIT


def sample():
    # Isovalent Fe/Ru and Al/In. Only Ru2ScZ needs a correction. Its two
    # labels can share a grid prediction only at exactly 0.5 muB.
    return [Observation(x + "2" + y + z, "L21", n,
                        m if (x, y) == ("Ru", "Sc") else abs(n-24)*UNIT)
            for x in ("Fe", "Ru") for y, n in (("Sc", 22), ("Mn", 26))
            for z, m in (("Al", 3500), ("In", 6500))]


def brute_force(rows):
    # Ordinary sets and direct scores, independent of the bit-mask pruning.
    fs = [features(r.elements) for r in rows]
    before = {i for i, r in enumerate(rows) if abs(abs(r.nv-24)*UNIT-r.moment) <= 1500}
    grid = {v: {i for i, r in enumerate(rows) if abs(v-r.moment) <= 1500}
            for v in range(0, 100001, 500)}
    cuts = []
    for name in fs[0]:
        prop = re.split("[XYZ]", name.removeprefix("abs_"))[0]
        label = "valence" if name in BASE else ("orbital" if prop in "spdf" else prop)
        for t in sorted({f[name] for f in fs})[:-1]:
            for low in (True, False):
                cuts.append((label, {i for i, f in enumerate(fs) if (f[name] <= t) == low}))
    best = {k: (0, 0, 0, 0, 0) for k in
            ("valence", "period", "radius", "chi", "mass", "orbital", "enriched")}
    for size in (1, 2):
        for region in combinations(cuts, size):
            extras = [k for k, _ in region if k != "valence"]
            if len(extras) > 1:
                continue
            mask = set.intersection(*(s for _, s in region))
            for v, covered in grid.items():
                if not covered:
                    continue
                after = (before - mask) | (covered & mask)
                score = (len(after)-len(before), -size, -len(extras), -len(before-after), -v)
                for key in best:
                    if not extras or key in (*extras, "enriched"):
                        best[key] = max(best[key], score)
    return best


@pytest.mark.parametrize("rows", [sample(), sample()[4:]])
def test_direct_search(rows):
    before = {r.formula for r in rows if abs(abs(r.nv-24)*UNIT-r.moment) <= 1500}
    rules = fit(rows)
    for k, expected in brute_force(rows).items():
        rule = rules[k]
        after = {r.formula for r in rows if abs(rule(r.elements)-r.moment) <= 1500}
        assert (len(after)-len(before), -len(rule.cuts),
                -sum(c.name not in BASE for c in rule.cuts),
                -len(before-after), -rule.value) == expected
    assert rules["period"].value == 5000
    assert fit(list(reversed(rows))) == rules


def test_boundary_and_tied_neighbors():
    atoms = ("Fe", "Sc", "Al")
    f = features(atoms)
    assert Cut("Nv", True, 22).applies(f)
    assert not Cut("Nv", False, 22).applies(f)
    rows = sample()[:2]
    assert metrics(rows, {rows[0].formula: 18500, rows[1].formula: 21501})["hits"] == 1
    # Three valence twins. Two are one period step away, the third is two.
    training = [(features(a), m) for a, m in [
        (("Fe", "Sc", "Ga"), 10), (("Ru", "Sc", "Al"), 21), (("Fe", "Sc", "In"), 80)]]
    for order in (training, training[::-1]):
        assert list(neighbors(atoms, order, k=1)) == [21, 15.5]


def test_series_folds_and_held_out_labels():
    rows = panels()["L21"]
    expected = {r.features[1:3] for r in rows}
    groups = list(partitions(rows, "series"))
    assert len(groups) == len(expected) == 45
    for _, test in groups:
        key = test[0].features[1:3]
        assert set(test) == {r for r in rows if r.features[1:3] == key}
    assert {r for _, test in groups for r in test} == set(rows)

    train, test = ([r for r in sample() if r.nv == n] for n in (22, 26))
    with pytest.raises(ValueError, match="overlap"):
        evaluate(train, train[:1])
    changed = [replace(r, moment=99999) for r in test]
    chosen, ledger = evaluate(train, test)
    assert evaluate(train, changed) == (chosen, ledger)
    for panel in (test, changed):
        _, _, predictions = grouped(train + panel, "series")
        assert {r.formula: predictions[r.formula] for r in test} == ledger
