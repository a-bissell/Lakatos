"""Within-period comparisons for the Mn2TiSn strain and sampling study."""
from lakatos.protocols import sampled
from lakatos.refuter import Conjecture, refute

from .endpoint_analysis import C_TOL, DEADBAND, E_TOL, M_TOL
from .endpoints import separation
from .stability_inputs import ORIGINS, origins


def difference(a, b):
    """a minus b. Keep energy signs separate from the absolute spreads."""
    values = separation(a, b)
    match = (values["delta_c_A"] <= C_TOL and values["delta_energy_meV_atom"] <= E_TOL
             and values["delta_abs_moment_muB_fu"] <= M_TOL)
    return dict(**values, match=match, signed_gap_meV_atom=a["energy"]-b["energy"],
                moment_contrast_muB_fu=abs(a["moment"])-abs(b["moment"]))


def track(paths):
    up, down = paths["up"], paths["down"]
    periods = [4.21, 4.23, 4.25, 4.27, 4.29]
    if ([r["period"] for r in up] != periods or [r["period"] for r in down] != periods[::-1]
            or not all(r["converged"] for r in up+down)):
        raise ValueError("require both complete, converged paths")
    pairs = [difference(a, b) for a, b in zip(up, reversed(down))]

    @sampled
    def distinct(index):
        row = pairs[index]
        return not row["match"], row if row["match"] else None, 1

    claim = Conjecture("persistence under strain",
                       "The two pilot paths give distinguishable observables from "
                       "4.21 through 4.27 angstrom at every sampled period",
                       distinct, lambda i: i, [(0,)], beyond=[(1,), (2,), (3,)])
    result = refute(claim, verbose=False)
    return dict(pairs=pairs, first_match_A=next((r["period"] for r in pairs if r["match"]), None),
                claim=claim.claim, scope=result["scope"], status=result["status"],
                witness=result.get("witness"), cases=result["cases"])


def sensitivity(fixed):
    steps = []
    previous = None
    for group in ("reference", "cutoffs", "mesh", "baseline"):
        pair = [fixed[group][k] for k in ("long421", "short421")]
        row = difference(*pair)
        gap = row["signed_gap_meV_atom"]
        row.update(group=group, order=("unresolved" if abs(gap) <= DEADBAND else
                                      "long_A_lower" if gap < 0 else "short_start_lower"))
        if previous:
            shift = gap - steps[-1]["signed_gap_meV_atom"]
            drift = max(abs(abs(a["moment"])-abs(b["moment"])) for a, b in zip(pair, previous))
            row.update(gap_change_meV_atom=shift, max_abs_moment_change_muB_fu=drift,
                       sensitive=abs(shift) > E_TOL or drift > M_TOL)
        previous = pair
        steps.append(row)
    changes = {}
    for name, i in ORIGINS.items():
        src, new = origins()[i], fixed["baseline"][name]
        changes[name] = abs(new["moment"])-abs(src["moment"])
    return dict(steps=steps, baseline_minus_relaxed_pilot_abs_muB_fu=changes,
                matched=difference(fixed["matched"]["high"], fixed["matched"]["low"]))
