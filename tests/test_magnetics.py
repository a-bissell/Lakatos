"""Retrospective evidence, isolation and negative controls."""
from dataclasses import replace
from itertools import product
import json
from pathlib import Path
from random import Random

import pytest

from domains.magnetics import pilot
from domains.magnetics.__main__ import explorer, render
from domains.magnetics.records import UNIT, Row, external, paper, parse, ticks
from lakatos.empirical import Affine, consensus


def test_unrelated_noisy_law_and_outlier():
    samples = [((x, y), 100 * (-2*x + 3*y + 9) + (x-y))
               for x, y in product(range(4), repeat=2)]
    samples[3] = (samples[3][0], 10000)
    search = consensus(samples, unit=100, tolerance=3)
    assert search.model == Affine((-2, 3), 9)
    assert search.support == 15
    assert search.tied == 1


def test_refuses_nonidentifiable_or_unsupported_fit():
    assert consensus([((0,), 50)], unit=100, tolerance=0).reason == "no majority"
    tied = consensus([((1,), 100)] * 3, unit=100, tolerance=0)
    assert tied.reason == "ambiguous" and tied.model is None
    with pytest.raises(ValueError):
        consensus([((1,), 1), ((2, 3), 4)], unit=1, tolerance=1)


def test_integer_voting_agrees_with_naive_search():
    rng = Random(131)
    for band in [0, 1, 5, 10, 21]:
        for _ in range(6):
            data = [((rng.randrange(-3, 4),), rng.randrange(-100, 100)) for _ in range(7)]
            actual = consensus(data, unit=10, tolerance=band, max_weight=2, max_offset=4)
            scores = []
            for a, b in product(range(-2, 3), range(-4, 5)):
                errors = [abs((a*x + b)*10 - y) for (x,), y in data]
                scores.append((sum(e <= band for e in errors), -sum(errors)))
            assert actual.candidates == len(scores)
            assert (actual.support, actual.tied) == (max(scores)[0], scores.count(max(scores)))


def test_source_integrity():
    train, challenge = paper()
    assert (len(train), len(challenge)) == (15, 15)
    assert {r.formula for r in train}.isdisjoint(r.formula for r in challenge)
    assert [r.formula for r in train if r.moment < 0] == ["Mn2VAl", "Mn2VGe"]
    panel = external()
    assert len({r.formula for r in panel}) == len(panel) == 340
    assert all(r.magnitude and 0 <= r.polarization <= 10000 for r in panel)
    assert sum(len(set(parse(r.formula))) == 2 for r in panel) == 28
    with pytest.raises(ValueError):
        pilot.fit(panel)
    with pytest.raises(ValueError):
        pilot.evaluate(train, challenge + train[:1], panel)
    with pytest.raises(ValueError):
        pilot.evaluate(train, challenge, panel + panel[:1])


def test_domain_input_rejections(tmp_path):
    with pytest.raises(ValueError):
        parse("CoMnSi")
    with pytest.raises(ValueError):
        parse("Q2MnSi")
    for invalid in ["", "NaN", "Infinity", "0.00015"]:
        with pytest.raises(ValueError):
            ticks(invalid)
    with pytest.raises(ValueError):
        Row("Co2TiAl", -1, "test", True)
    bad = tmp_path / "mismatch.csv"
    bad.write_text("formula,num_electron,moment_muB,polarization_pct\nCo2TiAl,26,1,60\n")
    with pytest.raises(ValueError, match="valence"):
        external(bad)


def test_recovery_and_counterexamples():
    report = pilot.run()
    assert report["search"]["model"] == {"weights": (2, 1, 1), "offset": -24}
    assert report["search"]["support"] == 13
    assert report["search"]["candidates"] == 44247
    assert report["label_shuffle"]["reached_observed"] == 0
    assert report["challenge"]["refuter"]["witness"]["formula"] == "Rh2MnIn"
    for panel in ("challenge", "external_new"):
        verdict = report[panel]["refuter"]
        assert (verdict["scope"], verdict["status"]) == ("sampled", "REFUTED")
    assert len(report["overlap"]) == 27
    assert report["external_new"]["unrestricted"]["in_band"] == 146
    flips = [x["formula"] for x in report["overlap"]
             if x["first_in_band"] != x["second_in_band"]]
    assert "Co2TiAl" in flips and len(flips) == 5
    root = Path(__file__).resolve().parents[1]
    assert render(report) == (root / "experiments/magnetics/results.json").read_text("utf-8")
    html = explorer(report)
    assert "__PILOT__" not in html
    payload = json.JSONDecoder().raw_decode(html.split("const {model, rows, diagnostic} = ", 1)[1])[0]
    assert len(payload["rows"]) == 370


def test_no_evaluation_data_in_fit_or_first_restriction():
    a, b = paper()
    panel = external()
    reference = pilot.evaluate(a, b, panel)
    changed = pilot.evaluate(a, [replace(r, moment=0) for r in b],
                             [replace(r, moment=0, polarization=0) for r in panel])
    for field in ("search", "first_repair", "calibration"):
        assert reference[field] == changed[field]
    assert reference["challenge"] != changed["challenge"]
    panel_only = pilot.evaluate(a, b, [replace(r, moment=0) for r in panel])
    assert reference["revision"] == panel_only["revision"]


def test_polarization_holdout_and_abstention():
    a, b = paper()
    seen = {r.formula for r in a + b}
    data = [r for r in external() if r.formula not in seen]
    m = pilot.fit(a).model
    diag = pilot.diagnostic(data, m)
    assert (diag["total"], diag["selected"], diag["in_band"]) == (313, 56, 55)
    for fold in diag["folds"]:
        others = [r for r in data if parse(r.formula)[0] != fold["x"]]
        def clean(cut):
            selected = [r for r in others if r.polarization >= 100*cut]
            return len(selected) >= 4 and all(
                abs(r.moment - abs(r.electrons - 24)*UNIT) <= pilot.BAND for r in selected)
        assert fold["cutoff_pct"] == next((c for c in range(101) if clean(c)), None)
    assert [f["formula"] for v in diag["folds"] for f in v["failures"]] == ["V2CrAl"]
    assert pilot.polar_cut(data[:3], m) is None
    assert pilot.polar_cut([replace(r, polarization=10000, moment=99*UNIT)
                            for r in data], m) is None
