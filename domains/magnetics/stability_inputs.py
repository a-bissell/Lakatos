"""Task 6. Electronic and structural checks of the Mn2TiSn pilot branches."""
from functools import lru_cache
import json

from .endpoints import replay
from .qe_inputs import PROFILES, make_input
from .strain_kit import seeds

# First short and first long in dataset order. Both long seeds gave
# nearly the same moment at p=4.21. All three coincided at 4.29.
ORIGINS = {"short421": 0, "long421": 1, "short429": 3}


@lru_cache(maxsize=1)
def origins():
    return replay()["rows"]


def fractional(row):
    cell = row["cell_angstrom"]
    # Orthogonal square cell rotated in plane by 45 degrees.
    return [[round(sum(x*y for x, y in zip(pos, vec))/sum(x*x for x in vec), 10)
             for vec in cell] for pos in row["positions_angstrom"]]


def source_seed(row, c):
    parent = next(s for s in seeds() if s["UUID"].startswith(row["seed"]))
    cell = json.loads(parent["cell"])
    cell[2][2] = round(c, 8)
    return dict(parent, cell=json.dumps(cell), positions=json.dumps(fractional(row)))


FIXED = {
    "reference": PROFILES["pilot"],
    "cutoffs": (70, 700, 0.02, (4, 4, 4)),
    "mesh": (70, 700, 0.02, (8, 8, 6)),
    "baseline": PROFILES["baseline"],
    "matched": PROFILES["baseline"],
}


def fixed_jobs():
    for group, settings in FIXED.items():
        if group == "matched":
            for key, i in (("low", 0), ("high", 1)):
                # Same midpoint cell and fractional sites. Only spin guesses vary.
                row = dict(origins()[i], positions_angstrom=origins()[0]["positions_angstrom"],
                           cell_angstrom=origins()[0]["cell_angstrom"])
                seed = source_seed(row, 6.50)
                yield group, key, seed, 4.25, make_input(seed, 4.25, settings, scf=True)
            continue
        for key, i in ORIGINS.items():
            if key == "short429" and group != "baseline":
                continue
            row = origins()[i]
            seed = source_seed(row, row["c"])
            p = row["period"]
            yield group, key, seed, p, make_input(seed, p, settings, scf=True)


def next_seed(result, period):
    """Predict c only as an initialization. Transfer site polarization per species."""
    shift = period-result["period"]
    current = result["c"] - 2*shift
    row = source_seed(result, current)
    moments = result["site_moments_muB"]
    if not moments or len(moments) != 8:
        raise ValueError("eight site moments required")
    spins = []
    for group in (moments[:4], moments[4:6], moments[6:]):
        spins.extend([round(sum(group)/len(group), 8)]*len(group))
    return dict(row, **{"local magnetization": json.dumps(spins)})


def crossed_jobs(direction, result):
    """Cross two initial spin guesses with each relaxed midpoint geometry."""
    if result["period"] != 4.25 or not result["converged"]:
        raise ValueError("expected a relaxed midpoint")
    for label, i in (("low", 0), ("high", 1)):
        row = dict(result, seed=origins()[i]["seed"])
        seed = source_seed(row, row["c"])
        data = make_input(seed, row["period"], PROFILES["pilot"], scf=True)
        yield f"{direction}-{label}", seed, data


def release_seed(key, result):
    """Guess height using pilot stress slopes, then free height and ions."""
    slopes = {"short421": 250, "long421": 220, "short429": 335}
    delta = max(-.08, min(.08, result["stress_zz_kbar"]/slopes[key]))
    return next_seed(dict(result, c=result["c"]+delta), result["period"])


PATHS = {"up": (1, [4.23, 4.25, 4.27, 4.29]),
         "down": (3, [4.27, 4.25, 4.23, 4.21])}
