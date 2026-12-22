"""Independent checks of substitution direction, partitioning and study replay."""
import csv
from hashlib import sha256
from io import StringIO
from itertools import combinations

import pytest

from domains.magnetics.branch_data import panels
from domains.magnetics.composition_study import challenges, explorer, render, run
from domains.magnetics.records import DATA, external, ticks
from domains.magnetics.substitutions import Pair, counts, faleev, pairs, study


def test_matched_pairs_against_direct_enumeration():
    for rows in panels().values():
        for site in (0, 2):
            expected = {frozenset([a.formula, b.formula]) for a, b in combinations(rows, 2)
                        if a.features == b.features and
                        [i for i in range(3) if a.elements[i] != b.elements[i]] == [site]}
            result = list(pairs(rows[::-1], site))
            assert {frozenset([p.a, p.b]) for p in result} == expected
            assert len(expected) == len(result)
            if site == 0:
                assert all((p.a[:2], p.b[:2]) in (("Fe", "Ru"), ("Co", "Rh")) for p in result)


def test_strict_width_and_regular_moments():
    edge = [Pair("a", "b", 4000, 4000 + d, 24, 5)
            for d in (-3001, -3000, 3000, 3001)]
    assert counts(edge) == dict(n=4, down=1, up=1, inside=2)
    projection = {p.a: p for p in faleev()}
    assert len(projection) == 28
    assert projection["Co2FeSb"].delta == -21700
    assert projection["Ni2MnSb"].delta == 3000
    assert projection["Ni2CoSb"].delta == 4500


def test_challenges_and_refutations():
    result = study(panels())
    assert result["full_archive"] == dict(n=60, down=31, up=1, inside=28)
    for attack in result["refutations"].values():
        assert attack["status"] == "REFUTED" and attack["scope"] == "sampled"
        assert attack["witness"]["change"] > .30
    assert result["refutations"]["restored"]["witness"]["change"] == 2.1105
    drop = result["drop"]
    assert drop["fitted"] == (24, 8)
    assert drop["series"]["misses"] == ["Fe2VSn"]
    assert drop["Y"]["correct"] == 36
    assert drop["locked"]["faleev"]["correct"] == 14
    assert result["summaries"]["faleev"]["endpoint_overlap_with_313"] == [5, 7, 4]


@pytest.fixture(scope="module")
def replay():
    return run()


def test_study_replay_and_unscored_pairs(replay):
    report, predictions = replay
    assert render(report) == (DATA.parents[2] / "experiments/magnetics/composition.json").read_text()
    assert sha256(predictions.encode()).hexdigest() == report["ledger_sha256"]
    assert "__DATA__" not in explorer(report)
    assert report["limits"]["valence"] == {"ceiling": 254, "signatures": 117}
    assert report["limits"]["radiusX-Z"]["signatures"] == 313
    known = {r.formula for r in external()} | {r.formula for _, rows in challenges() for r in rows}
    known.update(s for p in faleev() for s in (p.a, p.b))
    new = report["unscored_drop_predictions"]
    assert len(new) == 6
    assert all(known.isdisjoint([p["a"], p["b"]]) for p in new)


def test_ledger_and_gains(replay):
    report, predictions = replay
    ledger = list(csv.DictReader(StringIO(predictions)))
    primary = [r for r in ledger if r["split"] == "series"]
    assert len(primary) == len({r["formula"] for r in primary}) == 313
    for name, n in (("baseline", 146), ("valence", 162), ("enriched", 166)):
        assert sum(abs(ticks(r[name]) - ticks(r["observed"])) <= 1500 for r in primary) == n
    summary = report["validation"]["series"]
    assert len(summary["gains"]) == 10 and len(summary["losses"]) == 6
    assert all(ticks(r["observed"]) <= 1500 for r in primary if r["formula"] in summary["gains"])
    for name, test in challenges():
        excluded = {r.features[1:3] for r in test}
        assert report["sources"][name]["training"] == sum(
            r.features[1:3] not in excluded for r in panels()["L21"])
