"""Recalculate or replay Task 6 on Mn2TiSn strain paths and numerical sensitivity."""
import argparse
import csv
from io import StringIO
import json
from pathlib import Path

from .challenge_data import STUDIES
from .endpoints import RAW
from .qe_inputs import PROFILES, digest, potentials
from .qe_run import encode
from .stability_analysis import difference, sensitivity, track
from .stability_inputs import FIXED
from .stability_jobs import archive, collect, replay

REPORT = STUDIES / "stability.json"


def analyze(study):
    dense = study["released"]
    cross, mid = study["crossed"], study["midpoint"]
    spins = {d: difference(cross[d+"-high"], cross[d+"-low"]) for d in study["paths"]}
    geometry = {s: difference(cross["up-"+s], cross["down-"+s]) for s in ("low", "high")}
    return dict(study, track=track(study["paths"]), sensitivity=sensitivity(study["fixed"]),
                spin_effect=spins, geometry_effect=geometry,
                midpoint_pair=difference(mid["up-high"], mid["down-low"]),
                relaxed_pair=difference(dense["long421"], dense["short421"]),
                task5_archive_sha256=digest(RAW.read_bytes()),
                settings=dict(FIXED, path=PROFILES["pilot"], crossed=PROFILES["pilot"],
                              release=PROFILES["baseline"], midpoint=PROFILES["baseline"]))


def explorer(study):
    template = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
    payload = json.dumps(study, allow_nan=False).replace("<", "\\u003c")
    return template.replace("__DATA__", payload)


def table(study):
    output = StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["mode", "series", "start", "source", "seed", "p_A", "c_A", "M_muB_fu",
                     "E_meV_atom", "sigma_zz_kbar", "max_force_Ry_bohr", "relaxation_pass",
                     "cutoff_Ry", "rho_Ry", "cold_width_Ry", "shifted_mesh", "input_sha256",
                     "scf_force_correction_Ry_bohr", "force_warning"])

    def write(group, label, source, row):
        relax = group in {"path", "release"}
        w, rho, width, mesh = study["settings"][group]
        writer.writerow(["relax" if relax else "fixed", label if group == "path" else group,
                         label if group != "path" else "inherited", source, row["seed"],
                         row["period"], row["c"], row["moment"], row["energy"],
                         row["stress_zz_kbar"], row["max_force"], row.get("converged", ""),
                         w, rho, width, "x".join(map(str, mesh)), row["run"]["input_sha256"],
                         row.get("scf_force_correction_Ry_bohr"), row.get("force_warning")])

    for group, rows in study["fixed"].items():
        for key, row in rows.items():
            write(group, key, "task6", row)
    for mode in ("crossed", "midpoint"):
        for key, row in study[mode].items():
            write(mode, key, "task6", row)
    for direction, rows in study["paths"].items():
        for i, row in enumerate(rows):
            for previous in row.get("prior", []):
                write("path", direction, "task6_before_retry", previous)
            write("path", direction, "task6" if i else "task5_origin", row)
    for key, row in study["released"].items():
        for previous in row["prior"]:
            write("release", key, "task6_before_retry", previous)
        write("release", key, "task6", row)
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="work directory for new calculations")
    parser.add_argument("--pw", help="run missing calculations with this PWscf executable")
    parser.add_argument("--fetch", action="store_true", help="fetch and verify UPFs")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--archive", type=Path, help="save new raw archive from --root")
    parser.add_argument("--check", action="store_true")
    for name in ("json", "html", "csv"):
        parser.add_argument("--" + name, type=Path)
    args = parser.parse_args()
    if not args.root and (args.pw or args.fetch or args.archive or args.workers != 1):
        parser.error("use --root for new calculations or archiving")
    if args.root and args.check:
        parser.error("use --check only on the archived campaign")
    if args.root:
        if args.fetch:
            potentials(args.root / "pseudo", fetch=True)
        study = collect(args.root, args.pw, args.workers)
        if args.archive:
            archive(args.root, study, args.archive)
            if replay(args.archive) != study:
                parser.error("new archive disagrees with collected jobs")
    else:
        study = replay()
    report = analyze(study)
    data = encode(report)
    if args.check and data != REPORT.read_bytes().replace(b"\r\n", b"\n"):
        parser.error("Task 6 differs from the stored report")
    if args.json:
        args.json.write_bytes(data)
    if args.html:
        args.html.write_bytes(explorer(report).encode())
    if args.csv:
        args.csv.write_bytes(table(report).encode())
    if not report["same_solver_as_pilot"]:
        print("Warning: Task 5 origins used a different solver build or thread count.")
    print("First sampled path match (A):", report["track"]["first_match_A"])
    print("Re-relaxed 4.21 A gap (meV/atom):", round(report["relaxed_pair"]["signed_gap_meV_atom"], 4))
    print("Persistence:", report["track"]["status"], "on sampled periods")
    for step in report["sensitivity"]["steps"]:
        print(step["group"], "4.21 A gap (meV/atom)", round(step["signed_gap_meV_atom"], 4))


if __name__ == "__main__":
    main()
