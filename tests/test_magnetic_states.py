"""Physical conventions, missingness, refutations and strain-model bounds."""
from collections import Counter
import csv
from dataclasses import replace
from hashlib import sha256
from io import StringIO
from itertools import product
from math import sqrt

import pytest

from domains.magnetics.challenge_data import STUDIES
from domains.magnetics.film_model import bisect, elastic, family_test, pair_test
from domains.magnetics.magnetic_states import explorer, render, run
from domains.magnetics.state_data import (CUBIC, SCALE, contrasts, geometry, load,
                                           parse_state, rank)
from domains.magnetics.strain_kit import IDS


@pytest.fixture(scope="module")
def study():
    return run()


def test_replay_and_audit(study):
    report, table = study
    assert render(report) == (STUDIES / "magnetic_states.json").read_text(encoding="utf8")
    assert report["scope"] == "sampled"
    assert report["input"]["rows"] == 106235
    for panel, sizes in [("regular", (13411, 3424, 2208)), ("all", (72858, 237, 8835))]:
        counts = report["input"]["coverage"][panel]
        assert counts["compositions"] == 9072
        assert (counts["rows"], counts["missing_minimum"], counts["comparable"]) == sizes
    assert sha256(table).hexdigest() == report["ledger_sha256"]
    data = list(csv.DictReader(StringIO(table.decode())))
    assert Counter(r["panel"] for r in data) == {"regular": 137, "all": 460}
    for row in data:
        assert row["a_uuid"] != row["b_uuid"]
        assert 0 <= float(row["gap_meV_atom"]) <= 10
        assert abs(float(row["b_abs_muB_fu"]) - float(row["a_abs_muB_fu"])) >= 1
    assert "__DATA__" not in explorer(report)
    assert all(pair["b"]["uid"] in explorer(report) for pair in report["pairs"])


def test_geometry_normalization_and_signed_moment():
    primitive = [[0, 3, 3], [3, 0, 3], [3, 3, 0]]
    eight = [[3, 3, 0], [-3, 3, 0], [0, 0, 6]]
    assert geometry(primitive, 4) == geometry(eight, 8) == pytest.approx((sqrt(18), 13.5))
    with pytest.raises(ValueError, match="square"):
        geometry([[0, 4, 3], *primitive[1:]], 4)
    record = {"number of atoms in the cell": "8", "type": "full", "space group symbol": CUBIC,
              "total magnetization (muB/f.u.)": "-2", "total magnetization (muB/cell)": "-4",
              "cell": str(eight), "local magnetization": "[]", "UUID": "a", "fixmag": "",
              "energy (eV/atom)": "-2", "hull distance (eV/atom)": "0.003",
              "phonon stable (commensurate)": ""}
    a = parse_state(record)
    assert (a.m, a.hull, a.energy) == (2, 3, -2000*SCALE)
    record["total magnetization (muB/f.u.)"] = "2"
    with pytest.raises(ValueError, match="moment units"):
        parse_state(record)


def test_reference_and_cut_boundaries():
    data, _ = load()
    a = data["Mn2TiSn"][0]
    a = replace(a, magnitude=0)
    b = replace(a, uid="alt", energy=a.energy+10*SCALE, magnitude=SCALE, hull=0)
    c = replace(b, uid="missing", energy=a.energy-1, magnitude=None)
    assert list(contrasts(rank([b, a], "all"))) == [(a, b)]
    assert not list(contrasts(rank([a, b, c], "all")))
    assert not list(contrasts([a, replace(b, energy=b.energy+1)]))
    assert not list(contrasts([a, replace(b, magnitude=SCALE-1)]))
    with pytest.raises(ValueError, match="tied"):
        rank([a, replace(b, energy=a.energy)], "regular")


def test_cubic_counterexample(study):
    report, _ = study
    cubic = report["panels"]["regular"]
    assert cubic["formulas"] == 99 and cubic["alternative_phonons"] == 0
    assert cubic["same_size"]["formulas"] == 70 and cubic["by_hull"]["50"]["pairs"] == 0
    vol = report["volume"]
    assert (vol["status"], vol["scope"]) == ("REFUTED", "sampled")
    assert (vol["pairs_agree"], vol["closest_agree"]) == (126, 90)
    w = vol["witness"]
    assert w["formula"] == "Mn2FeAl" and w["penalty"] > 100
    assert w["a"]["v"] > w["b"]["v"] and w["a"]["m"] < w["b"]["m"]


def test_pair_controls(study):
    report, _ = study
    assert report["panels"]["all"]["formulas"] == 318
    assert report["panels"]["all"]["by_hull"]["50"] == dict(formulas=11, pairs=17)
    assert report["leads"] == ["Mn2TiSn"] and report["overlaps"] == 10
    assert Counter(p["formula"] for p in report["pairs"] if p["robust"]) == {
        "Mn2AuGa": 2, "Mn2TiSn": 2}
    close = min(report["pairs"], key=lambda p: p["gap"])
    assert close["formula"] == "Fe2MnGa" and close["overlap"] is None
    control = next(p for p in report["pairs"] if p["formula"] == "Mn2NiSi")
    assert "100" not in control["roots"] and control["roots"]["150"] == 3.7025849


def test_four_parent_bounds_against_independent_corner_sweep(study):
    report, _ = study
    rows = load()[0]["Mn2TiSn"]
    assert len(rows) == 14
    parents = [r for r in rows if r.kind == "full"]
    assert {s.uid for s in parents if s.n == 8} == set(IDS)
    assert [s.sg for s in parents] == [CUBIC, CUBIC, "I4/mmm", "I4/mmm"]
    family = report["Mn2TiSn"]
    assert family["other_floor"] > family["regular_bound"]
    assert family["root_range"] == pytest.approx([4.2209169, 4.2685588])
    assert family["nominal_root"] == pair_test(parents[0], parents[2])["roots"]["150"]
    for row in family["grid"]:
        p = row["period"]
        options = [[(s.energy-rows[0].energy)/SCALE + elastic(s, p, b) + error
                    for b, error in product((100, 200), (-1, 1))] for s in parents]
        gaps = [min(t, u)-min(c, d) for c, d, t, u in product(*options)]
        assert (min(gaps), max(gaps)) == pytest.approx([row["low"], row["high"]], abs=1e-6)
    assert family["grid"][0]["high"] < 0 < family["grid"][-1]["low"]
    with pytest.raises(ValueError, match="monotonicity"):
        family_test([replace(rows[0], p=4.28), *rows[1:]])
    with pytest.raises(ValueError, match="bracket"):
        bisect(lambda x: x*x + 1, -1, 1)
