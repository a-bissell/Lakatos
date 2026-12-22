"""Conservative comparisons for six independently relaxed Mn2TiSn cells.

These exploratory tolerances define a screen. A reversal warrants branch
tracking between endpoints. Agreement of three scalar observables cannot
establish identical atomic structures or spin patterns.
"""
from math import isfinite, sqrt

from .strain_kit import IDS

PERIODS = (4.21, 4.29)
SEEDS = tuple(uid[:8] for uid in IDS)
SHORT_MAX, LONG_MIN = 1.05, 1.08  # Parent c/(sqrt(2) p) ~ 1.00 vs 1.13 and 1.16.
C_TOL, M_TOL, E_TOL = 0.01, 0.05, 0.5  # angstrom, muB/f.u., meV/atom
MIN_CONTRAST = 1.0
DEADBAND = 1.0  # meV/atom


def _state(row):
    c, m, energy = (row.get(k) for k in ("c", "moment", "energy"))
    if any(type(x) not in (int, float) or not isfinite(x) for x in (c, m, energy)) or c <= 0:
        raise ValueError("expected finite c, moment and energy with positive c")
    eta = c / (sqrt(2) * row["period"])
    family = "short" if eta <= SHORT_MAX else "elongated" if eta >= LONG_MIN else "unclear"
    return dict(seed=row["seed"], c=c, abs_moment=abs(m), energy=energy, eta=eta, family=family)


def _endpoint(period, states):
    def result(status, gap=None, contrast=None):
        return dict(period=period, status=status, gap_meV_atom=gap,
                    min_contrast_muB_fu=contrast, states=states)

    def spread(key):
        values = [s[key] for s in states]
        return max(values) - min(values)

    if spread("c") <= C_TOL and spread("abs_moment") <= M_TOL and spread("energy") <= E_TOL:
        return result("indistinguishable_observables")

    short = [s for s in states if s["family"] == "short"]
    long = [s for s in states if s["family"] == "elongated"]
    if len(short) + len(long) < len(states):
        return result("unresolved_shape")
    if not short or not long:
        return result("single_family")

    # Every elongated solution must exceed every short one in |M|.
    contrast = min(s["abs_moment"] for s in long) - max(s["abs_moment"] for s in short)
    if contrast < MIN_CONTRAST:
        return result("weak_or_reversed_contrast", contrast=contrast)
    gap = min(s["energy"] for s in long) - min(s["energy"] for s in short)
    if abs(gap) <= DEADBAND:
        return result("energy_unresolved", gap, contrast)
    return result("short_lower" if gap > 0 else "elongated_lower", gap, contrast)


def analyze(rows):
    """Raise ValueError unless exactly six comparable, converged cells are provided.

    Caller verifies the constrained cell and relaxation before setting converged.
    Each row supplies period and c in angstrom, signed moment in muB/f.u.,
    energy in meV/atom, seed UUID prefix and a shared settings fingerprint.
    """
    cells = {}
    settings = None
    for row in rows:
        if not isinstance(row, dict) or row.get("converged") is not True:
            raise ValueError("each calculation must have converged")
        key = row.get("period"), row.get("seed")
        if key[0] not in PERIODS or key[1] not in SEEDS or key in cells:
            raise ValueError("unknown or duplicate period and seed")
        fingerprint = row.get("settings")
        if not isinstance(fingerprint, str) or not fingerprint.strip():
            raise ValueError("expected a settings fingerprint")
        if settings is not None and settings != fingerprint:
            raise ValueError("mixed settings")
        settings = fingerprint
        cells[key] = _state(row)
    if len(cells) != len(SEEDS) * len(PERIODS):
        raise ValueError("need all six calculations")
    endpoints = [_endpoint(p, [cells[p, seed] for seed in SEEDS]) for p in PERIODS]
    a, b = (ep["status"] for ep in endpoints)
    status = "unresolved"
    if (a, b) == ("elongated_lower", "short_lower"):
        status = "predicted_reversal"
    elif (a, b) == ("short_lower", "elongated_lower"):
        status = "opposite_reversal"
    elif a == b and a in ("elongated_lower", "short_lower"):
        status = "same_preference"
    elif a == b == "indistinguishable_observables":
        status = a
    return dict(status=status, settings=settings, endpoints=endpoints)


def compare(baseline_rows, tight_rows):
    """Check two settings for consistent ordering, gaps and per-seed observables.

    The caller controls which settings are tighter. A distinct fingerprint
    guards against accidentally comparing a run with itself.
    """
    baseline, tight = analyze(baseline_rows), analyze(tight_rows)
    if baseline["settings"] == tight["settings"]:
        raise ValueError("need distinct settings for the sensitivity check")
    checks = []
    for a, b in zip(baseline["endpoints"], tight["endpoints"]):
        pairs = list(zip(a["states"], b["states"]))
        gap_a, gap_b = a["gap_meV_atom"], b["gap_meV_atom"]
        drift = None if None in (gap_a, gap_b) else abs(gap_b - gap_a)
        dc = max(abs(x["c"] - y["c"]) for x, y in pairs)
        dm = max(abs(x["abs_moment"] - y["abs_moment"]) for x, y in pairs)
        match = (a["status"] == b["status"] and dc <= C_TOL and dm <= M_TOL
                 and all(x["family"] == y["family"] for x, y in pairs)
                 and (drift is None or drift <= E_TOL))
        checks.append(dict(period=a["period"], gap_drift_meV_atom=drift,
                           max_c_drift_A=dc, max_moment_drift_muB_fu=dm, consistent=match))
    if "unresolved" in (baseline["status"], tight["status"]):
        status = "unresolved"
    else:
        status = baseline["status"] if all(c["consistent"] for c in checks) else "inconsistent"
    return dict(status=status, baseline=baseline, tight=tight, checks=checks)
