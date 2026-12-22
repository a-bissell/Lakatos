"""Independently re-relax endpoints that fail the post-refresh stress check."""
import json
import re

from .qe_results import FORCE_LIMIT, STRESS_LIMIT


def refine_seed(seed, directory, result, trials):
    """Predict a small height adjustment from the last resolved stress slope.

    Preserve final fractional positions. Start electrons from the original
    spin guesses and a fresh basis. No solution is shared between seeds.
    """
    if (not result["electronic_converged"] or not result["ionic_converged"]
            or result["max_force"] > FORCE_LIMIT
            or abs(result["stress_zz_kbar"]) <= STRESS_LIMIT):
        raise ValueError("expected an otherwise converged job failing refreshed stress")
    height = result["c"]
    final = trials[-1]
    if abs(final["c"] - height) > 1e-6:
        raise ValueError("unmatched final height")
    dz = 0.0
    for prev in reversed(trials[:-1]):
        change = height - prev["c"]
        if abs(change) < .001:
            continue
        slope = (final["stress_zz_kbar"] - prev["stress_zz_kbar"]) / change
        if slope < -20:
            dz = max(-.02, min(.02, -result["stress_zz_kbar"] / slope))
        break
    log = (directory / "pw.out").read_text(errors="replace")
    coords = re.findall(r"Begin final coordinates(.*?)End final coordinates", log, re.S)
    if len(coords) != 1 or "ATOMIC_POSITIONS (crystal)" not in coords[0]:
        raise ValueError("expected final fractional positions")
    atoms = coords[0].split("ATOMIC_POSITIONS (crystal)")[1].strip().splitlines()
    sites = [a.split() for a in atoms if a.strip()]
    if [s[0] for s in sites] != ["Mn"]*4 + ["Ti"]*2 + ["Sn"]*2:
        raise ValueError("unexpected final site labels")
    positions = [[float(x) for x in s[1:4]] for s in sites]
    for xyz, cart in zip(positions, result["positions_angstrom"]):
        for i in range(3):
            x = sum(xyz[j] * result["cell_angstrom"][j][i] for j in range(3))
            if abs(x - cart[i]) > 1e-6:
                raise ValueError("inconsistent final coordinates")
    cell = json.loads(seed["cell"])
    cell[2][2] = round(height + dz, 8)
    return dict(seed, cell=json.dumps(cell), positions=json.dumps(positions))
