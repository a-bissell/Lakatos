"""A quadratic sensitivity model for a common square in-plane (001) repeat.

This is not an ab initio strained energy. The moduli and error windows are
scenario parameters. All energies are in meV/atom and periods in angstrom.
"""
from .state_data import CUBIC, SCALE, rank

CONVERSION = 6.24150907446  # GPa times angstrom cubed to meV
LIMIT = .03


def elastic(row, period, modulus):
    return CONVERSION * modulus * row.v * (period / row.p - 1) ** 2


def common(rows, limit=LIMIT):
    return max(s.p for s in rows) * (1-limit), min(s.p for s in rows) * (1+limit)


def bisect(fn, lo, hi):
    """A sign-changing root. Use only on an interval already bracketed."""
    flo, fhi = fn(lo), fn(hi)
    if not lo < hi or flo*fhi >= 0:
        raise ValueError("need a strict bracket")
    for _ in range(60):
        mid = (lo + hi) / 2
        if fn(mid)*flo > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi)/2


def pair_test(a, b):
    """Sufficient endpoint tests only. Failure does not exclude a crossing."""
    lo, hi = common((a, b))
    if lo >= hi:
        return dict(overlap=None, robust=False, roots={})
    gap = (b.energy - a.energy) / SCALE

    def delta(p, ba, bb):
        return gap + elastic(b, p, bb) - elastic(a, p, ba)

    def bounds(p):
        # Independent B_i in [100, 200] GPa. Pair gap varies by +/-1 meV/atom.
        return delta(p, 200, 100)-1, delta(p, 100, 200)+1

    left, right = bounds(lo), bounds(hi)
    reversal = (left[1] < 0 < right[0]) or (right[1] < 0 < left[0])
    roots = {}
    for modulus in (100, 150, 200):
        def value(p):
            return delta(p, modulus, modulus)
        if value(lo)*value(hi) < 0:
            roots[str(modulus)] = round(bisect(value, lo, hi), 7)
    return dict(overlap=[round(lo, 7), round(hi, 7)], robust=reversal, roots=roots)


def family_test(rows):
    """A stronger, four-state check for Mn2TiSn. Group by relaxed parent shape.

    Over this particular interval every cubic-like parabola is decreasing
    and every tetragonal one increasing. The two lower envelopes therefore
    have exactly one intersection if their order changes at the endpoints.
    """
    rows = rank(rows, "all")
    lo, hi = 4.21, 4.29
    reference = rows[0]

    def gap(r):
        return (r.energy - reference.energy) / SCALE

    cubic = [r for r in rows if r.sg == CUBIC]
    tetra = [r for r in rows if r.sg == "I4/mmm"]
    outside = [r for r in rows if r.kind != "full"]
    if len(cubic) != 2 or len(tetra) != 2 or not outside:
        raise ValueError("expected two parents per regular family and competitors")
    if not (max(s.p for s in tetra) < lo < hi < min(s.p for s in cubic)):
        raise ValueError("monotonicity condition fails")
    low, high = common(cubic + tetra)
    if lo < low or hi > high:
        raise ValueError("outside the local strain window")

    def minimum(batch, p, modulus):
        return min(gap(s) + elastic(s, p, modulus) for s in batch)

    def nominal(p):
        return minimum(tetra, p, 150) - minimum(cubic, p, 150)

    # Here allow +/-1 on EACH state, so the difference can move by two.
    def lower(p):
        return minimum(tetra, p, 100) - minimum(cubic, p, 200) - 2

    def upper(p):
        return minimum(tetra, p, 200) - minimum(cubic, p, 100) + 2

    if not upper(lo) < 0 < lower(hi):
        raise ValueError("no uniform sign reversal")
    # The zero-strain energies of other listed orderings alone exceed a
    # bound on either regular envelope, even allowing independent errors.
    other_floor = min(gap(r) for r in outside) - 1
    regular_bound = max(minimum(cubic, lo, 200), minimum(tetra, hi, 200)) + 1
    if other_floor <= regular_bound:
        raise ValueError("competing ordering unresolved")
    return dict(
        interval=[lo, hi], included=[r.uid for r in cubic+tetra],
        other_floor=round(other_floor, 6), regular_bound=round(regular_bound, 6),
        nominal_root=round(bisect(nominal, lo, hi), 7),
        root_range=[round(bisect(fn, lo, hi), 7) for fn in (upper, lower)],
        grid=[dict(period=p, low=round(lower(p), 6), high=round(upper(p), 6),
                   nominal=round(nominal(p), 6)) for p in (k/100 for k in range(421, 430))])
