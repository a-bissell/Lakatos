"""Inspect the exported VASP starting cells against all three raw seeds."""
import csv
import json
from math import dist

import pytest

from domains.magnetics.strain_kit import IDS, SOURCE, generate, seeds


def test_grid_and_physical_conventions(tmp_path):
    out = tmp_path / "scan"
    assert generate(out) == 27
    with (out / "manifest.csv").open(encoding="ascii", newline="") as stream:
        grid = list(csv.DictReader(stream))
    data = {s["UUID"]: s for s in seeds()}
    assert set(data) == set(IDS)
    assert len(grid) == 27
    assert {(r["source_uuid"], r["period_A"]) for r in grid} == {
        (uid, f"4.{i}") for uid in IDS for i in range(21, 30)}
    assert {p.name for p in out.rglob("*") if p.is_file()} == {
        "POSCAR", "MAGMOM", "manifest.csv", "README.md"}
    origin = (0, 0, 0)
    for r in grid:
        seed = data[r["source_uuid"]]
        assert seed["composition"] == "Mn2TiSn" and seed["type"] == "full"
        assert seed["numbers"] == "[25 25 25 25 22 22 50 50]"
        folder = out / r["directory"]
        lines = (folder / "POSCAR").read_text(encoding="ascii").splitlines()
        assert lines[1] == "1.0" and lines[5:8] == ["Mn Ti Sn", "4 2 2", "Direct"]
        a, b, c = [list(map(float, line.split())) for line in lines[2:5]]
        period = float(r["period_A"])
        assert dist(a, origin) == pytest.approx(period, abs=1e-12)
        assert dist(b, origin) == pytest.approx(period, abs=1e-12)
        assert a[0] == a[1] > 0 and b == [-a[0], a[0], 0.0] and a[2] == 0
        cell = json.loads(seed["cell"])
        assert c == cell[2] == [0, 0, float(r["initial_c_A"])]
        ref = dist(cell[0], origin)
        assert float(r["source_period_A"]) == pytest.approx(ref, abs=1e-9)
        assert float(r["biaxial_strain_pct"]) == pytest.approx(100*(period/ref-1), abs=1e-8)
        assert len(lines[8:]) == 8
        assert [list(map(float, s.split())) for s in lines[8:]] == json.loads(seed["positions"])
        mag = (folder / "MAGMOM").read_text(encoding="ascii").split()
        assert mag[:2] == ["MAGMOM", "="] and len(mag[2:]) == 8
        assert list(map(float, mag[2:])) == json.loads(seed["local magnetization"])


def test_reproducible_and_protected(tmp_path):
    a, b = tmp_path / "first", tmp_path / "second"
    with pytest.raises(ValueError, match="unrecognized revision"):
        generate(a, original=SOURCE)
    assert not a.exists()
    generate(a)
    generate(b)
    first = {f.relative_to(a): f.read_bytes() for f in a.rglob("*") if f.is_file()}
    assert len(first) == 56
    assert first == {f.relative_to(b): f.read_bytes() for f in b.rglob("*") if f.is_file()}
    (a / "README.md").write_text("retain me", encoding="utf-8")
    with pytest.raises(FileExistsError):
        generate(a)
    assert (a / "README.md").read_text(encoding="utf-8") == "retain me"
