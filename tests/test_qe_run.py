"""Offline validation of the Mn2TiSn DFT inputs and run safeguards."""
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from domains.magnetics import qe_run
from domains.magnetics.qe_inputs import PROFILES, digest, jobs, potentials
from domains.magnetics.strain_kit import generate


def test_seed_fidelity_and_one_free_cell_coordinate(tmp_path):
    source = tmp_path / "seeds"
    generate(source)
    for profile, (wfc, rho, width, mesh) in PROFILES.items():
        deck = list(jobs(profile))
        assert len(deck) == 6
        assert len({digest(data) for *_, data in deck}) == 6
        for key, row, period, data in deck:
            parent = source / f"a{period:.2f}" / row["UUID"][:8]
            assert key == parent.parent.name + "-" + parent.name
            poscar = (parent/"POSCAR").read_text().splitlines()
            text = data.decode()
            assert "calculation = 'vc-relax'" in text and "cell_dofree = 'z'" in text
            assert "nspin = 2" in text and "tot_magnetization" not in text
            assert "restart_mode = 'from_scratch'" in text
            assert f"ecutwfc = {wfc}" in text and f"ecutrho = {rho}" in text
            assert f"degauss = {width}" in text
            assert text.endswith(" ".join(map(str, mesh)) + " 1 1 1\n")
            block = text.split("CELL_PARAMETERS angstrom\n")[1].splitlines()
            assert block[:3] == poscar[2:5]
            spins = json.loads(row["local magnetization"])
            for i, val, m in [(1, 15, spins[0]), (2, 12, spins[4]), (3, 14, spins[6])]:
                start = float(text.split(f"starting_magnetization({i}) = ")[1].split()[0])
                assert start*val == pytest.approx(m)
            for line, xyz in zip(block[4:12], poscar[8:], strict=True):
                assert list(map(float, line.split()[1:])) == pytest.approx(list(map(float, xyz.split())))


def test_prepare_without_internet_and_detect_tampering(tmp_path):
    qe_run.prepare(tmp_path, "pilot")
    qe_run.verify_inputs(tmp_path, "pilot")
    with pytest.raises(FileExistsError):
        qe_run.prepare(tmp_path, "pilot")
    key = next(jobs("pilot"))[0]
    (tmp_path / "pilot" / key / "pw.in").write_bytes(b"changed")
    with pytest.raises(ValueError, match="modified input"):
        qe_run.verify_inputs(tmp_path, "pilot")
    name = next(iter(qe_run.manifest("pilot")["pseudopotentials"]))
    (tmp_path / name).write_bytes(b"wrong")
    with pytest.raises(ValueError, match="incorrect pseudopotential"):
        potentials(tmp_path)


def test_runner_isolates_scratch_and_records_process_failure(tmp_path, monkeypatch):
    qe_run.prepare(tmp_path, "pilot")
    key = next(jobs("pilot"))[0]
    monkeypatch.setattr(qe_run, "potentials", lambda p: None)
    monkeypatch.setattr(qe_run.shutil, "which", lambda s: __file__)

    def run(args, cwd, env, stdout, **kw):
        assert Path(cwd).name == key and (cwd/"scratch").is_dir()
        assert env["OMP_NUM_THREADS"] == "2"
        assert args[1:] == ["-in", "pw.in"]
        stdout.write(b"failed")
        return SimpleNamespace(returncode=2)

    monkeypatch.setattr(qe_run.subprocess, "run", run)
    with pytest.raises(ValueError, match="PWscf runs failed"):
        qe_run.launch(tmp_path, "pilot", "pw.x", job=key)
    record = json.loads((tmp_path / "pilot" / key / "run.json").read_bytes())
    assert record["exit_code"] == 2 and record["output_sha256"] == digest(b"failed")
    with pytest.raises(ValueError, match="clean input"):
        qe_run.launch(tmp_path, "pilot", "pw.x", job=key)
