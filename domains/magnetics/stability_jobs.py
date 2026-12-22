"""Generate the Task 6 study from complete jobs, running missing jobs only on request."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from .challenge_data import STUDIES
from .endpoints import XML, continuation, one_job, verify_job
from .fixed_cell import read_fixed
from .qe_inputs import deck, digest, potentials
from .qe_results import FORCE_LIMIT, STRESS_LIMIT
from .qe_run import execute, manifest
from .stability_inputs import PATHS, fixed_jobs, next_seed, origins

ARCHIVE = STUDIES / "mn2tisn-stability.zip"
MEMBERS = ("pw.in", "pw.out", "run.json", XML)


def fixed_job(directory, seed, period, data):
    job = verify_job(directory, data)
    result = read_fixed(directory, data)
    passes = result["max_force"] <= FORCE_LIMIT and abs(result["stress_zz_kbar"]) <= STRESS_LIMIT
    return dict(period=period, seed=seed["UUID"][:8], run=job,
                xml_sha256=digest((directory / XML).read_bytes()),
                residuals_in_band=passes, **result)


def path(direction, obtain):
    i, periods = PATHS[direction]
    rows = [origins()[i]]
    config = manifest("pilot")
    for p in periods:
        seed = next_seed(rows[-1], p)
        key = f"{direction}-{p:.2f}"
        data = deck(seed, p, "pilot")
        first = None
        for group in ("path", "refined"):
            directory = obtain(group, key, data)
            row = one_job(directory, seed, p, "pilot", data, config)
            if first and first["settings"] != row["settings"]:
                raise ValueError("changed solver during stress correction")
            if row["converged"]:
                if first is not None:
                    row["first_pass"] = first
                rows.append(row)
                break
            if group == "path":
                first = row
                seed, data = continuation(directory, row, seed, p, "pilot")
        else:
            raise ValueError(f"{key} still fails after stress correction")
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
        return group, key, result

    fixed = {}
    origins()  # Verify the archived parents before starting worker threads.
    with ThreadPoolExecutor(max_workers=workers) as pool:
        sequences = {d: pool.submit(path, d, obtain) for d in PATHS}
        for group, key, row in pool.map(single, fixed_jobs()):
            fixed.setdefault(group, {})[key] = row
        paths = {d: future.result() for d, future in sequences.items()}
    def build(r):
        return r["version"], r["run"]["exe_sha256"], r["run"]["threads"]

    solvers = {build(r) for group in fixed.values() for r in group.values()}
    solvers.update(build(r) for rows in paths.values() for r in rows[1:])
    if len(solvers) != 1:
        raise ValueError("inconsistent Task 6 solver or thread count")
    return dict(fixed=fixed, paths=paths, same_solver_as_pilot=build(origins()[0]) in solvers)


def members(study=None):
    """With no study, enumerate allowed files including all possible pressure retries."""
    for group, key, *_ in fixed_jobs():
        for name in MEMBERS:
            yield f"{group}/{key}/{name}"
    for d, (_, periods) in PATHS.items():
        for i, p in enumerate(periods, 1):
            for name in MEMBERS:
                yield f"path/{d}-{p:.2f}/{name}"
                if study is None or "first_pass" in study["paths"][d][i]:
                    yield f"refined/{d}-{p:.2f}/{name}"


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
