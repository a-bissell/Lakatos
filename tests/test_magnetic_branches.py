"""Cross-check the envelope, transfer tests and finite representation bound."""
from collections import Counter, defaultdict
from dataclasses import replace
from itertools import combinations, permutations, product
import json
from pathlib import Path

import pytest

from domains.magnetics.branch_data import Observation, panels
from domains.magnetics.branch_study import explorer, render, run
from domains.magnetics.branch_transfer import fold, learn_all
from domains.magnetics.branches import (EVEN, compatible, cover_certificate,
                                       edges_for, frontier, offsets, primary,
                                       representation_limit, residual_control)
from domains.magnetics.records import UNIT, paper


@pytest.fixture(scope="module")
def data():
    return panels()


def test_filtered_panels(data):
    assert {s: len(r) for s, r in data.items()} == {"L21": 313, "Xa": 95, "C1b": 371}
    assert not {r.formula for r in data["L21"]} & {r.formula for g in paper() for r in g}
    for invalid in [("CoMnSi", "L21", 20, 0), ("V2CrAl", "Xa", 21, 0),
                    ("V2CrAl", "L21", 19, -1), ("Co2MnSi", "C1b", 29, 0)]:
        with pytest.raises(ValueError):
            Observation(*invalid)


def test_sign_and_tolerance_edges(data):
    assert offsets(19, 8500) == (18, 20)
    assert offsets(19, 11500) == (18, 20)
    assert offsets(19, 11501) == ()
    assert offsets(19, 1500) == (19,)
    assert offsets(19, 1501) == ()
    with pytest.raises(ValueError):
        offsets(20, 5000, 5000)
    for rows in data.values():
        for r in rows:
            naive = tuple(c for c in range(-10, 60)
                          if abs(abs(r.nv-c)*UNIT - r.moment) <= 1500)
            assert compatible(r) == naive
            assert all(0 <= c <= 48 for c in naive)


def test_best_unions_independent(data):
    for name, rows in data.items():
        hits = {c: {r.formula for r in rows if abs(abs(r.nv-c)*UNIT - r.moment) <= 1500}
                for c in EVEN}
        result = frontier(rows)
        assert result["best"][0]["winners"] == [(18 if name == "C1b" else 24,)]
        for item in result["best"]:
            scores = {cs: len(set().union(*(hits[c] for c in cs)))
                      for cs in combinations(EVEN, item["size"])}
            assert item["hits"] == max(scores.values())
            assert item["winners"] == [cs for cs, k in scores.items() if k == item["hits"]]


def test_graph_proof(data):
    edges = edges_for(data["L21"])
    cert = cover_certificate(edges)
    assert len(edges) == 13 and cert["covers"] == [(18, 22, 26)]
    assert all(set(e["offsets"]) & {18, 22, 26} for e in edges)
    assert set(cert["disjoint"]) <= {e["offsets"] for e in edges}
    assert len(set().union(*cert["disjoint"])) == 2 * len(cert["disjoint"]) == 6
    # Cover and matching certify both directions. Parallel edges count once
    # for the cover problem and once per compound for the support problem.
    assert primary(data["L21"])["above_band"] == dict(
        total=246, anchor=115, even_rescue=13, odd_only=21, no_integer=97)


def test_conditional_control_by_brute_force(data):
    edges = edges_for(data["L21"])
    groups = []
    for parity in (0, 1):
        sub = [e for e in edges if e["nv"] % 2 == parity]
        ns = [e["nv"] for e in sub]
        moments = [round(e["mu"]) for e in sub]
        groups.append([tuple(zip(ns, p)) for p in sorted(set(permutations(moments)))
                       if all(abs(n-24) != m for n, m in zip(ns, p))])
    hist = Counter(max(sum(abs(n-c) == m for n, m in a + b) for c in EVEN if c != 24)
                   for a, b in product(*groups))
    assert {str(k): v for k, v in hist.items()} == residual_control(edges)["histogram"]
    assert sum(hist.values()) == 72 and sum(v for k,v in hist.items() if k >= 6) == 63


def test_ceiling_with_independent_interval_sweep(data):
    # Inclusive interval endpoints. Covering overlapping intervals with one
    # point is dual to putting a fixed window around the observed values.
    for sites, expected in [(False, 174), (True, 254)]:
        events = defaultdict(list)
        for r in data["L21"]:
            key = r.features if sites else r.nv
            events[key].extend([(r.moment-1500, 1), (r.moment+1501, -1)])
        result = 0
        for bucket in events.values():
            current = peak = 0
            for _, change in sorted(bucket):
                current += change
                peak = max(peak, current)
            result += peak
        assert representation_limit(data["L21"], sites)["any_value"] == result == expected


def test_synthetic_composition_switch():
    rows = [Observation(f, "L21", n, UNIT*abs(n-c))
            for f, n, c in [("V2CrAl",19,18), ("V2MnAl",20,18),
                            ("Co2MnAl",28,24), ("Fe2MnSi",27,24)]]
    rules = learn_all(rows)
    assert rules[0].alternative == 18
    for rule in rules:
        assert all(abs(r.nv-rule.choose(r.features))*UNIT == r.moment for r in rows)


def test_held_out_labels_do_not_select_branch(data):
    for rows in (data["Xa"], data["L21"]):
        changed = [replace(r, moment=90000) if r.elements[0] == "V" else r for r in rows]
        base, altered = [fold(p, 0, "V") for p in (rows, changed)]
        assert base["rule"] == altered["rule"]
        assert base["ties"] == altered["ties"]
        assert base["switched"] == altered["switched"]


def test_replay_and_falsification():
    result = run()
    path = Path(__file__).resolve().parents[1] / "experiments/magnetics/branches.json"
    assert render(result) == path.read_text("utf-8")
    assert result["refutation"]["scope"] == "sampled"
    assert result["refutation"]["status"] == "REFUTED"
    assert result["refutation"]["witness"]["formula"] == "V2CrIn"
    assert [v["hits"] for v in result["transfer"]["L21"]["folds"]] == [146, 146, 151]
    xa = result["transfer"]["Xa"]["folds"][0]
    assert (xa["low"], xa["hits"], xa["high"]) == (48, 54, 54)
    assert all(v["baseline"] == v["hits"] for v in result["xie"].values())
    html = explorer(result)
    assert "__DATA__" not in html
    payload = json.JSONDecoder().raw_decode(html.split("const data = ", 1)[1])[0]
    assert len(payload["edges"]) == 13 and payload["best"] == [18, 26]
