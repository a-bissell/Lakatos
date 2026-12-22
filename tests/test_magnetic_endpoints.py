"""Replay the PWscf evidence, with negative controls for mismatched sources."""
from copy import deepcopy
import json
from zipfile import ZipFile

import pytest

from domains.magnetics.endpoints import (RAW, REPORT, XML, collect, encode, explorer,
                                         jobs, replay, separation)
from domains.magnetics.qe_refine import refine_seed


@pytest.fixture(scope="module")
def study():
    return replay()


def test_raw_replay(study):
    assert encode(study) == REPORT.read_bytes().replace(b"\r\n", b"\n")
    assert len(study["rows"]) == 6
    assert study["profile"] == "pilot"
    assert "__DATA__" not in explorer(study)
    for row in study["rows"]:
        assert row["run"]["exit_code"] == 0
        assert row["version"] == "7.5"
        assert len(row["trajectory"]) >= 1
        assert abs(row["trajectory"][-1]["c"] - row["c"]) < 1e-6
        if "first_pass" in row:
            first = row["first_pass"]
            assert first["settings"] == row["settings"]
            assert not first["converged"] and abs(first["stress_zz_kbar"]) > .5
            assert abs(row["trajectory"][0]["c"] - first["c"]) <= .020001


def test_observed_pattern_and_thresholds(study):
    assert study["passed"] == 6
    assert sum("first_pass" in r for r in study["rows"]) == 5
    assert study["analysis"]["status"] == "unresolved"
    a, b = study["analysis"]["endpoints"]
    assert a["status"] == "unresolved_shape"
    assert b["status"] == "indistinguishable_observables"
    assert a["gap_meV_atom"] is b["gap_meV_atom"] is None
    short, long_a, long_b = a["states"]
    assert short["eta"] == pytest.approx(1.070839)
    assert short["energy"] - long_b["energy"] == pytest.approx(10.191207)
    assert .98 < long_a["abs_moment"] - short["abs_moment"] < 1
    high = [d for d in study["differences"] if d["period"] == 4.29]
    assert len(high) == 3
    assert max(d["delta_c_A"] for d in high) < .0005
    assert max(d["delta_abs_moment_muB_fu"] for d in high) < .00003
    assert max(d["max_site_difference_muB"] for d in high) < .0003


def test_first_pass_verdict_and_failure_preservation(tmp_path):
    with ZipFile(RAW) as z:
        z.extractall(tmp_path)
    first = collect(tmp_path, "pilot")
    assert first["analysis"] is None
    assert first["passed"] < 6
    assert collect(tmp_path, "pilot", refine=True) == replay()
    key, seed, _, _ = list(jobs("pilot"))[1]
    passed = first["rows"][1]
    assert passed["converged"]
    with pytest.raises(ValueError, match="stress"):
        refine_seed(seed, tmp_path/"pilot"/key, passed, passed["trajectory"])


def test_evidence_checks(tmp_path):
    with ZipFile(RAW) as z:
        z.extractall(tmp_path)
    path = tmp_path / "pilot"
    first, second = [path/key for key, *_ in jobs("pilot")][:2]
    original = (first / XML).read_bytes()
    (first / XML).write_bytes((second / XML).read_bytes())
    with pytest.raises(ValueError):
        collect(tmp_path, "pilot")
    (first / XML).write_bytes(original)
    receipt = json.loads((second/"run.json").read_bytes())
    (second/"run.json").write_bytes(encode(dict(receipt, exit_code=1)))
    with pytest.raises(ValueError, match="failed job"):
        collect(tmp_path, "pilot")
    (second/"run.json").write_bytes(encode(receipt))
    (second/"pw.out").write_bytes(b"JOB DONE.")
    with pytest.raises(ValueError, match="fingerprints"):
        collect(tmp_path, "pilot")


def test_site_correspondence(study):
    a = study["rows"][0]
    b = deepcopy(a)
    b["moment"] *= -1
    b["site_moments_muB"] = [-m for m in a["site_moments_muB"]]
    b["positions_angstrom"][1] = [x+y for x, y in
                                  zip(a["positions_angstrom"][1], a["cell_angstrom"][1])]
    d = separation(a, b)
    assert d["max_fractional_difference"] < 1e-10 and d["max_site_difference_muB"] == 0
    b["site_moments_muB"][0] *= -1
    assert separation(a, b)["max_site_difference_muB"] > 1
    with pytest.raises(ValueError, match="period"):
        separation(a, study["rows"][-1])
