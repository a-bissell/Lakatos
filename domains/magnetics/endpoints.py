"""Collect Mn2TiSn endpoint results, or replay the archived six-job pilot."""
import argparse
import json
from itertools import combinations
from math import isclose, remainder
from pathlib import Path
import re
import tempfile
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from .challenge_data import STUDIES
from .endpoint_analysis import analyze, compare
from .qe_inputs import POTENTIALS, PROFILES, deck, digest, jobs
from .qe_refine import refine_seed
from .qe_results import HA_BOHR3_KBAR, HA_MEV, _structure, read_result
from .qe_run import encode, execute, manifest, verify_inputs

XML = "scratch/mn2tisn.save/data-file-schema.xml"
RAW = STUDIES / "mn2tisn-pilot.zip"
REPORT = STUDIES / "endpoints.json"


def check_xml(inputs, row, period, profile):
    """Reject a misplaced XML even if two energies happen to coincide."""
    wfc, rho, width, mesh = PROFILES[profile]
    grid = inputs.find("k_points_IBZ/monkhorst_pack")
    smear = inputs.find("bands/smearing")
    if (grid is None or smear is None or smear.text.strip() != "mv"
            or not isclose(float(smear.get("degauss", "nan")) * 2, width)
            or inputs.findtext("cell_control/cell_do_free", "").strip() != "z"
            or inputs.findtext("dft/functional", "").strip() != "PBE"
            or inputs.findtext("control_variables/restart_mode", "").strip() != "from_scratch"
            or float(inputs.findtext("basis/ecutwfc", "nan")) * 2 != wfc
            or float(inputs.findtext("basis/ecutrho", "nan")) * 2 != rho
            or [int(grid.get(f"nk{i}", 0)) for i in (1, 2, 3)] != list(mesh)
            or any(grid.get(f"k{i}") != "1" for i in (1, 2, 3))):
        raise ValueError("XML protocol mismatch")
    species = inputs.findall("atomic_species/species")
    spins = json.loads(row["local magnetization"])
    if len(species) != 3:
        raise ValueError("unexpected species count")
    for s, m, (el, _, val, name, _) in zip(species, [spins[0], spins[4], spins[6]], POTENTIALS):
        if (s.get("name") != el or s.findtext("pseudo_file", "").strip() != name
                or not isclose(float(s.findtext("starting_magnetization", "nan"))*val,
                               m, abs_tol=1e-9)):
            raise ValueError("XML species or starting spin mismatch")
    cell, pos = _structure(inputs, period)
    if abs(cell[2][2] - json.loads(row["cell"])[2][2]) > 1e-6:
        raise ValueError("XML initial height mismatch")
    for frac, cart in zip(json.loads(row["positions"]), pos):
        for i in range(3):
            expected = sum(frac[j]*cell[j][i] for j in range(3))
            if abs(cart[i]-expected) > 1e-6:
                raise ValueError("XML initial coordinate mismatch")


def trajectory(directory, row, period, profile):
    """Pair trial structures with their own energies. The XML output moves ahead
    of the electronic solution during optimization, so use completed steps only.
    """
    doc = ET.parse(directory / XML).getroot()
    for node in doc.iter():
        node.tag = node.tag.rsplit("}", 1)[-1]
    check_xml(doc.find("input"), row, period, profile)
    log = (directory / "pw.out").read_text(errors="replace")
    blocks = re.split(r"(?m)^\s*!\s+total energy\s*=\s*", log)[1:]
    trials = []
    for i, step in enumerate(doc.findall("step")):
        if i >= len(blocks) or step.findtext("scf_conv/convergence_achieved", "").strip() != "true":
            raise ValueError("missing converged SCF step")
        etot = float(step.findtext("total_energy/etot"))
        if abs(float(blocks[i].split()[0]) - 2*etot) > 1e-7:
            raise ValueError("SCF energies disagree")
        match = re.search(r"total magnetization\s*=\s*([-+0-9.]+)\s+Bohr mag/cell", blocks[i])
        if not match:
            raise ValueError("missing trial moment")
        cell, _ = _structure(step, period)
        zz = float(step.findtext("stress").split()[-1]) * HA_BOHR3_KBAR
        trials.append(dict(c=cell[2][2], energy=etot*HA_MEV/8,
                           moment=float(match[1])/2, stress_zz_kbar=zz,
                           iterations=int(step.findtext("scf_conv/n_scf_steps"))))
    return trials


def verify_job(directory, data):
    job = json.loads((directory / "run.json").read_bytes())
    if (type(job["exit_code"]) is not int or job["exit_code"] != 0
            or not re.fullmatch("[0-9a-f]{64}", job["exe_sha256"])
            or job["input_sha256"] != digest(data) or (directory / "pw.in").read_bytes() != data
            or job["output_sha256"] != digest((directory / "pw.out").read_bytes())):
        raise ValueError(f"failed job or inconsistent fingerprints for {directory.name}")
    return job


def one_job(directory, seed, period, profile, data, config):
    job = verify_job(directory, data)
    result = read_result(directory, period)
    fingerprint = digest(encode([config, job["exe_sha256"], result["version"], job["threads"]]))
    return dict(period=period, seed=seed["UUID"][:8], settings=fingerprint,
                run=job, xml_sha256=digest((directory / XML).read_bytes()),
                trajectory=trajectory(directory, seed, period, profile), **result)


def continuation(original, row, seed, period, profile):
    current = refine_seed(seed, original, row, row["trajectory"])
    return current, deck(current, period, profile)


def rerun(root, pw, workers, threads):
    """One fresh relaxation for every otherwise successful pilot missing stress."""
    study = collect(root, "pilot")
    tasks = []
    for (key, seed, p, _), row in zip(jobs("pilot"), study["rows"]):
        if not row["converged"]:
            _, data = continuation(root / "pilot" / key, row, seed, p, "pilot")
            tasks.append((key, data))
    if not tasks:
        raise ValueError("all runs already passed")
    folder = root / "refined"
    folder.mkdir(exist_ok=False)
    for key, data in tasks:
        (folder / key).mkdir()
        (folder / key / "pw.in").write_bytes(data)
    execute(root, "refined", tasks, pw, threads, workers)


def separation(a, b):
    """Same ordered site indices, removing homogeneous strain and global spin flip."""
    if a["period"] != b["period"]:
        raise ValueError("only compare sites at a common period")

    def fractional(row):
        cell = row["cell_angstrom"]
        # Orthogonal vectors at 45 degrees and along z.
        return [[sum(x*y for x, y in zip(pos, vec))/sum(y*y for y in vec)
                 for vec in cell] for pos in row["positions_angstrom"]]

    max_df = max(abs(remainder(x-y, 1.0))
                 for u, v in zip(fractional(a), fractional(b)) for x, y in zip(u, v))
    sa, sb = a["site_moments_muB"], b["site_moments_muB"]
    mismatch = None
    if sa and sb:
        mismatch = min(max(abs(x-s*y) for x, y in zip(sa, sb)) for s in (-1, 1))
    return dict(period=a["period"], seeds=[a["seed"], b["seed"]],
                delta_c_A=abs(a["c"]-b["c"]), delta_energy_meV_atom=abs(a["energy"]-b["energy"]),
                delta_abs_moment_muB_fu=abs(abs(a["moment"])-abs(b["moment"])),
                max_fractional_difference=max_df, max_site_difference_muB=mismatch)


def collect(root, profile, refine=False):
    if refine and profile != "pilot":
        raise ValueError("continuations are for this pilot only")
    verify_inputs(root, profile)
    config = manifest(profile)
    rows = []
    for key, seed, period, data in jobs(profile):
        directory = root / profile / key
        row = one_job(directory, seed, period, profile, data, config)
        if refine and not row["converged"]:
            new, data = continuation(directory, row, seed, period, profile)
            final = one_job(root / "refined" / key, new, period, profile, data, config)
            if row["settings"] != final["settings"]:
                raise ValueError("continuation changed numerical settings")
            final["first_pass"] = row
            row = final
        rows.append(row)
    if len({r["settings"] for r in rows}) != 1:
        raise ValueError("mixed campaign settings")
    passed = sum(r["converged"] for r in rows)
    decision = analyze(rows) if passed == 6 else None
    checks = [separation(a, b) for a, b in combinations(rows, 2)
              if a["period"] == b["period"] and a["converged"] and b["converged"]]
    return dict(profile=profile, protocol=config, rows=rows, passed=passed,
                analysis=decision, differences=checks)


def members(profile, repeated=()):
    yield f"{profile}/manifest.json"
    for key, *_ in jobs(profile):
        for name in ("pw.in", "pw.out", "run.json", XML):
            yield f"{profile}/{key}/{name}"
            if key in repeated:
                yield f"refined/{key}/{name}"


def repeats(study):
    return [k for (k, *_), r in zip(jobs(study["profile"]), study["rows"]) if "first_pass" in r]


def archive(root, profile, path, refine=False):
    """Preserve inputs, process receipts, text logs and XML for offline replay."""
    study = collect(root, profile, refine)
    with ZipFile(path, "x") as z:
        for name in members(profile, repeats(study)):
            z.writestr(ZipInfo(name), (root / name).read_bytes(), compress_type=ZIP_DEFLATED)


def replay(path=RAW, profile="pilot"):
    with tempfile.TemporaryDirectory() as tmp, ZipFile(path) as z:
        files = z.namelist()
        again = [k for k, *_ in jobs(profile) if f"refined/{k}/pw.in" in files]
        if sorted(files) != sorted(members(profile, again)):
            raise ValueError("unexpected archive members")
        for name in members(profile, again):
            dest = Path(tmp) / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(z.read(name))
        study = collect(Path(tmp), profile, bool(again))
        if repeats(study) != again:
            raise ValueError("unexpected continuation")
        return study


def explorer(study):
    template = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
    payload = json.dumps(study, allow_nan=False).replace("<", "\\u003c")
    return template.replace("__DATA__", payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="directory containing completed profiles")
    parser.add_argument("--profile", choices=PROFILES, default="pilot")
    parser.add_argument("--check", action="store_true", help="verify the published pilot")
    parser.add_argument("--archive", type=Path, help="new zip for this profile")
    parser.add_argument("--json", type=Path)
    parser.add_argument("--html", type=Path)
    parser.add_argument("--compare", action="store_true", help="compare baseline and tight")
    parser.add_argument("--with-refinements", action="store_true",
                        help="include fresh-basis stress corrections when collecting")
    parser.add_argument("--rerun-stress", metavar="PW", help="run corrections using PW executable")
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    if args.rerun_stress:
        if (not args.root or args.profile != "pilot" or args.archive or args.json
                or args.compare or args.check or args.html or args.with_refinements):
            parser.error("use --rerun-stress PW with --root and optional thread/worker counts")
        rerun(args.root, args.rerun_stress, args.workers, args.threads)
        return
    if args.with_refinements and (not args.root or args.compare):
        parser.error("--with-refinements requires --root and one pilot campaign")
    if not args.root and (args.profile != "pilot" or args.archive or args.compare):
        parser.error("this option requires --root")
    if args.compare:
        if args.archive or args.html or args.check or args.profile != "pilot":
            parser.error("use --compare with --root and optional --json only")
        studies = [collect(args.root, p) for p in ("baseline", "tight")]
        result = compare(*(study["rows"] for study in studies))
        print(result["status"])
    else:
        result = collect(args.root, args.profile, args.with_refinements) if args.root else replay()
        if args.check:
            if encode(result) != REPORT.read_bytes().replace(b"\r\n", b"\n"):
                parser.error("archived pilot differs from the published result")
            print("Verified archived pilot")
        if args.archive:
            archive(args.root, args.profile, args.archive, args.with_refinements)
        if args.html:
            if args.profile != "pilot":
                parser.error("the explorer describes the pilot only")
            args.html.write_bytes(explorer(result).encode())
        print(args.profile, result["passed"], "of 6 passed")
        print((result["analysis"] or {}).get("status", "withheld"))
    if args.json:
        args.json.write_bytes(encode(result))


if __name__ == "__main__":
    main()
