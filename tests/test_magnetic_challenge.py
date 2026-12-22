"""Audit the prospective predictions separately from controls and other phases."""
import csv
from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
from itertools import product

import pytest

from domains.magnetics import challenge_data as data
from domains.magnetics.challenge import (comparison, crosscheck, explorer, ranked,
                                         render, run)


def test_frozen_manifest_and_threshold(tmp_path):
    pairs, rule = data.freeze()
    assert pairs == [("Co2"+tail, "Rh2"+tail)
                     for tail in ("FeAs", "FeP", "NiAs", "NiIn", "NiP", "NiSb")]
    assert rule == (24, 8)
    changed = tmp_path / "composition.json"
    raw = (data.STUDIES / changed.name).read_bytes()
    changed.write_bytes(raw.replace(b"Co2NiP", b"Co2NiB"))
    with pytest.raises(ValueError, match="revision"):
        data.freeze(changed)
    assert not comparison(Decimal("1.30"), Decimal(1))["hit"]
    assert comparison(Decimal("1.30000001"), Decimal(1))["hit"]


def test_raw_units_minima_and_all_state_ranges():
    with data.DX.open(encoding="ascii", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len({r["uuid"] for r in rows})
    result = run()
    assert sum(p["records"] for p in result["pairs"]) == 112
    assert sum(len(p["co"])+len(p["rh"]) for p in result["pairs"]) == 19
    assert result["selected_hits"] == 6
    assert result["robust_hits"] == 5
    for p in result["pairs"]:
        moments = []
        for side, formula in (("co", p["a"]), ("rh", p["b"])):
            batch = [r for r in rows if r["formula"] == formula]
            cubic = [r for r in batch if r["sg"] == "Fm-3m" and r["type"] == "full"]
            best = min(cubic, key=lambda r: Decimal(r["hull_eV_atom"]))
            assert best["uuid"] == p[side][0]["uid"]
            assert p["selected"][side] == float(4 * Decimal(best["abs_muB_atom"]))
            assert p["free"][side+"_sg"] in ("I4/mmm", "I-4m2")
            assert p["free"][side+"_penalty"] > 0
            moments.append([Decimal(r["abs_muB_atom"]) for r in cubic])
        shifts = [4*(x-y) for x, y in product(*moments)]
        assert (float(min(shifts)), float(max(shifts))) == (p["minimum"], p["maximum"])
        assert p["robust"] == (p["a"] != "Co2NiP")
    assert result["stress"]["status"] == "REFUTED"
    assert result["stress"]["witness"]["drop"] == 0.0438952


def test_rank_is_order_invariant_and_rejects_ties():
    rows = [s for s in data.states() if s.formula == "Co2NiP" and s.regular]
    assert ranked(rows) == ranked(rows[::-1])
    a, b, c = ranked(rows)
    assert a.moment > b.moment > c.moment
    assert ranked([replace(a, hull=c.hull+1), b, c])[0] == b
    with pytest.raises(ValueError, match="tied"):
        ranked([a, replace(b, hull=a.hull)])
    with pytest.raises(ValueError, match="composition"):
        ranked([a, replace(b, formula="Rh2NiP")])


def test_nonregular_and_missing_rows_do_not_become_hits():
    ng = data.source(data.NG)
    assert ng["Co2FeAs"][0] == "xa"
    assert crosscheck(ng, "Co2FeAs", "Rh2FeAs") is None
    assert crosscheck(ng, "Co2NiP", "Rh2NiP") is None
    pairs = run()["pairs"]
    assert [p["other"]["drop"] for p in pairs if p["other"]] == [2.258, 1.114, 2.018]
    assert [p["gillessen"]["drop"] for p in pairs if p["gillessen"]] == [1, 1.78]


def test_controls_exclude_the_six_and_keep_failures():
    report = run()
    assert len(set(data.universe())) == 126
    for row in report["controls"].values():
        assert row["excluded"] + row["n"] == 120
        assert sum(row[x] for x in ("tp", "tn", "fp", "fn")) == row["n"]
    assert report["controls"]["DXMag"]["tp"] == 35
    assert report["controls"]["Nguyen"]["fp"] == 2
    assert report["diagnostics"]["Co2FeSb"]["Nguyen"]["drop"] == -0.483
    assert report["diagnostics"]["Fe2MnAl"]["DXMag"]["drop"] == -0.09646255


def test_original_audit_on_synthetic_input(monkeypatch, tmp_path):
    row = data.states()[0]
    monkeypatch.setattr(data, "states", lambda: [row])
    header = ("UUID,composition,type,space group symbol,number of atoms in the cell,"
              "total magnetization (muB/cell),hull distance (eV/atom)\n")
    file = tmp_path / "input.csv"
    for moment in (-row.moment*2, row.moment*3):
        file.write_bytes((header + f"{row.uid},{row.formula},{row.kind},{row.sg},"
                          f"8,{moment},{row.hull}\n").encode())
        monkeypatch.setattr(data, "ORIGINAL_HASH", sha256(file.read_bytes()).hexdigest())
        if moment < 0:
            data.verify_original(file)
        else:
            with pytest.raises(ValueError, match="mismatch"):
                data.verify_original(file)


def test_record_and_explorer():
    result = run()
    assert render(result) == (data.STUDIES / "challenge.json").read_text(encoding="utf-8")
    html = explorer(result)
    assert "__DATA__" not in html and "Co2NiP" in html
