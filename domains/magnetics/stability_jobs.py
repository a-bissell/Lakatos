"""Generate the Task 6 study from complete jobs, running missing jobs only on request."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from .challenge_data import STUDIES
from .endpoints import XML, continuation, one_job, verify_job
from .fixed_cell import read_fixed
from .qe_inputs import PROFILES, deck, digest, make_input, potentials
from .qe_results import FORCE_LIMIT, STRESS_LIMIT
from .qe_run import execute, manifest
from .stability_inputs import (ORIGINS, PATHS, crossed_jobs, fixed_jobs, next_seed,
                               origins, release_seed)

ARCHIVE = STUDIES / "mn2tisn-stability.zip"
MEMBERS = ("pw.in", "pw.out", "run.json", XML)


def force_diagnostics(directory):
    """Retain QE warnings even when the final force components pass the screen."""
    log = (directory / "pw.out").read_text(encoding="utf-8", errors="replace")
    final = log.rsplit("!    total energy", 1)[-1]
    m = re.search(r"Total SCF correction\s*=\s*([0-9.Ee+-]+)", final)
    return dict(scf_force_correction_Ry_bohr=float(m[1]) if m else None,
                force_warning="SCF correction compared to forces is large" in final)


def fixed_job(directory, seed, period, data):
    job = verify_job(directory, data)
    result = read_fixed(directory, data)
    passes = result["max_force"] <= FORCE_LIMIT and abs(result["stress_zz_kbar"]) <= STRESS_LIMIT
    return dict(period=period, seed=seed["UUID"][:8], run=job,
                xml_sha256=digest((directory / XML).read_bytes()),
                residuals_in_band=passes, **force_diagnostics(directory), **result)


PASSES = {"pilot": ("path", "refined", "refined2"),
          "baseline": ("release", "repeat", "retry")}


def relax(key, seed, period, profile, obtain):
    data = deck(seed, period, profile)
    history = []
    for group in PASSES[profile]:
        directory = obtain(group, key, data)
        row = one_job(directory, seed, period, profile, data, manifest(profile))
        row.update(force_diagnostics(directory))
        if history and history[-1]["settings"] != row["settings"]:
            raise ValueError("changed solver during stress correction")
        if row["converged"]:
            return dict(row, prior=history)
        history.append(row)
        seed, data = continuation(directory, row, seed, period, profile)
    raise ValueError(f"{key} still fails after stress corrections")


def path(direction, obtain):
    i, periods = PATHS[direction]
    rows = [origins()[i]]
    for p in periods:
        seed = next_seed(rows[-1], p)
        rows.append(relax(f"{direction}-{p:.2f}", seed, p, "pilot", obtain))
    return rows


def collect(root, pw=None, workers=1):
    """Regenerate every input before accepting a result, including every retry."""
    if pw is not None:
        potentials(root / "pseudo")
    if not 1 <= workers <= 6:
        raise ValueError("use 1 to 6 workers")
    if pw is None and workers != 1:
        raise ValueError("parallel execution requires an explicit PWscf executable")

    def obtain(group, key, data):
        directory = root / group / key
        if pw is not None and not directory.exists():
            directory.mkdir(parents=True, exist_ok=False)
            (directory / "pw.in").write_bytes(data)
            execute(root, group, [(key, data)], pw, threads=2, workers=1)
        return directory

    def single(job):
        group, key, seed, p, data = job
        result = fixed_job(obtain(group, key, data), seed, p, data)
        released = None
        if group == "baseline":
            released = relax(key, release_seed(key, result), p, group, obtain)
        return group, key, result, released

    fixed, released = {}, {}
    origins()  # Verify the archived parents before starting worker threads.
    with ThreadPoolExecutor(max_workers=workers) as pool:
        sequences = {d: pool.submit(path, d, obtain) for d in PATHS}
        for group, key, row, relaxed in pool.map(single, fixed_jobs()):
            fixed.setdefault(group, {})[key] = row
            if relaxed:
                released[key] = relaxed
        paths = {d: future.result() for d, future in sequences.items()}
        crossed, midpoint = {}, {}
        for d, rows in paths.items():
            for key, seed, data in crossed_jobs(d, rows[2]):
                directory = obtain("crossed", key, data)
                crossed[key] = fixed_job(directory, seed, 4.25, data)
                if key in ("up-high", "down-low"):
                    data = make_input(seed, 4.25, PROFILES["baseline"], scf=True)
                    directory = obtain("midpoint", key, data)
                    midpoint[key] = fixed_job(directory, seed, 4.25, data)

    def build(r):
        return r["version"], r["run"]["exe_sha256"], r["run"]["threads"]

    solvers = {build(r) for group in fixed.values() for r in group.values()}
    solvers.update(build(r) for rows in paths.values() for r in rows[1:])
    solvers.update(build(r) for r in released.values())
    solvers.update(build(r) for r in crossed.values())
    solvers.update(build(r) for r in midpoint.values())
    if len(solvers) != 1:
        raise ValueError("inconsistent Task 6 solver or thread count")
    return dict(fixed=fixed, paths=paths, released=released, crossed=crossed, midpoint=midpoint,
                same_solver_as_pilot=build(origins()[0]) in solvers)


def members(study=None):
    """With no study, enumerate allowed files including all possible pressure retries."""
    for group, key, *_ in fixed_jobs():
        for name in MEMBERS:
            yield f"{group}/{key}/{name}"

    def files(key, profile, row):
        groups = PASSES[profile]
        if row is not None:
            groups = groups[:1+len(row["prior"])]
        for group in groups:
            for name in MEMBERS:
                yield f"{group}/{key}/{name}"

    for key in ("up-high", "down-low"):
        for name in MEMBERS:
            yield f"midpoint/{key}/{name}"
    for key in ORIGINS:
        yield from files(key, "baseline", study and study["released"][key])
    for d, (_, periods) in PATHS.items():
        for label in ("low", "high"):
            for name in MEMBERS:
                yield f"crossed/{d}-{label}/{name}"
        for i, p in enumerate(periods, 1):
            yield from files(f"{d}-{p:.2f}", "pilot", study and study["paths"][d][i])


def archive(root, study, dest):
    """Store the reproducible evidence, excluding binaries and charge data."""
    with ZipFile(dest, "x") as z:
        for name in members(study):
            z.writestr(ZipInfo(name), (root / name).read_bytes(), compress_type=ZIP_DEFLATED)


def replay(source=ARCHIVE):
    with ZipFile(source) as z, TemporaryDirectory() as work:
        root = Path(work)
        allowed = set(members())
        names = z.namelist()
        if not set(names) <= allowed or len(set(names)) != len(names):
            raise ValueError("unexpected archive members")
        for name in names:
            dest = root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(z.read(name))
        study = collect(root)
        if set(names) != set(members(study)):
            raise ValueError("unexpected stress correction")
        return study
