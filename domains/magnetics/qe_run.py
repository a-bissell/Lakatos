"""Prepare or run the six independent Mn2TiSn (001) endpoint calculations."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

from .qe_inputs import POTENTIALS, PROFILES, digest, jobs, potentials


def manifest(profile):
    wfc, rho, width, mesh = PROFILES[profile]
    return dict(profile=profile, wave_cutoff_Ry=wfc, density_cutoff_Ry=rho,
                smearing_Ry=width, shifted_mesh=list(mesh),
                pseudopotentials={name: h for *_, name, h in POTENTIALS},
                jobs={key: dict(uuid=row["UUID"], period=period, input_sha256=digest(data))
                      for key, row, period, data in jobs(profile)})


def encode(obj):
    return (json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def prepare(root, profile):
    """Require a new profile folder to prevent reuse of old calculations."""
    folder = root / profile
    folder.mkdir(parents=True, exist_ok=False)
    for key, _, _, data in jobs(profile):
        dest = folder / key
        dest.mkdir()
        (dest / "pw.in").write_bytes(data)
    (folder / "manifest.json").write_bytes(encode(manifest(profile)))


def verify_inputs(root, profile):
    folder = root / profile
    if (folder / "manifest.json").read_bytes() != encode(manifest(profile)):
        raise ValueError("unexpected campaign manifest")
    for key, _, _, data in jobs(profile):
        if (folder / key / "pw.in").read_bytes() != data:
            raise ValueError(f"modified input for {key}")


def launch(root, profile, solver, threads=2, workers=1, job=None):
    verify_inputs(root, profile)
    selected = [(k, data) for k, _, _, data in jobs(profile) if job is None or k == job]
    execute(root, profile, selected, solver, threads, workers)


def execute(root, folder, selected, solver, threads, workers):
    if not 1 <= workers <= 6 or threads < 1:
        raise ValueError("choose 1 to 6 workers and at least 1 thread")
    exe = shutil.which(str(solver))
    if not exe:
        raise ValueError("PWscf executable unavailable")
    exe = Path(exe).resolve()
    binary = digest(exe.read_bytes())
    potentials(root / "pseudo")
    if not selected:
        raise ValueError("unknown job identifier")
    for k, data in selected:
        dest = root / folder / k
        if {p.name for p in dest.iterdir()} != {"pw.in"} or (dest / "pw.in").read_bytes() != data:
            raise ValueError(f"{k} needs a clean input directory")

    def start(item):
        key, data = item
        dest = root / folder / key
        (dest / "scratch").mkdir()
        print("Starting", key, flush=True)
        t = time.monotonic()
        env = dict(os.environ, OMP_NUM_THREADS=str(threads), MKL_NUM_THREADS=str(threads),
                   OMP_STACKSIZE="128M", OMP_WAIT_POLICY="PASSIVE")
        with (dest / "pw.out").open("xb") as f:
            proc = subprocess.run([str(exe), "-in", "pw.in"], cwd=dest, env=env,
                                  stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                  creationflags=getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0))
        record = dict(exit_code=proc.returncode, elapsed_s=round(time.monotonic()-t, 3),
                      exe_sha256=binary, input_sha256=digest(data), threads=threads,
                      output_sha256=digest((dest / "pw.out").read_bytes()))
        (dest / "run.json").write_bytes(encode(record))
        print("Finished", key, "exit", proc.returncode, flush=True)
        return proc.returncode

    with ThreadPoolExecutor(max_workers=workers) as pool:
        codes = list(pool.map(start, selected))
    if any(codes):
        raise ValueError("one or more PWscf runs failed, see individual logs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "run"))
    parser.add_argument("root", type=Path)
    parser.add_argument("--profile", choices=PROFILES, default="pilot")
    parser.add_argument("--fetch", action="store_true", help="download and hash-check UPFs")
    parser.add_argument("--pw", default="pw.x", help="Quantum ESPRESSO executable")
    parser.add_argument("--threads", type=int, default=2, help="OpenMP threads per calculation")
    parser.add_argument("--workers", type=int, default=1, help="simultaneous calculations")
    parser.add_argument("--job", help="run just one job key from the prepared manifest")
    args = parser.parse_args()
    try:
        if args.fetch:
            potentials(args.root / "pseudo", fetch=True)
        if args.step == "prepare":
            prepare(args.root, args.profile)
            print("Prepared six inputs in", args.root / args.profile)
        else:
            launch(args.root, args.profile, args.pw, args.threads, args.workers, args.job)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
