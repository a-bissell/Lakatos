"""Design and evaluate a binary rotary track. See paper/rotary for proofs.

The exact budget search is combinatorial. The constructive alternative uses
at most one more mark than the lower bound and scales logarithmically.
"""

from itertools import combinations

from .solver import _decide, _layout


def arc_horizon(n, marks, delay=None):
    """Exact restricted or delayed cost of a proper one-arc marking."""
    marked = set(_layout(n, marks, delay))
    if sum((i - 1) % n not in marked for i in marked) != 1:
        raise ValueError("expected a nonempty proper contiguous arc")
    # Swapping the two detector labels changes no decision problem.
    a = len(marked) if 0 in marked else n - len(marked)
    b = n - a
    e = min(min(i, n - i) for i in range(1, n) if (i in marked) != (0 in marked))
    restricted = max(a, b) - 1 + e
    if delay is None:
        return restricted
    plateau = max(a - e, b - 1 + e)
    return min(restricted, n // 2 + delay, max(plateau, (restricted + 2*delay + 2) // 3))


def lower_bound(n):
    """Necessary marks for homing at the full-information deadline."""
    _layout(n, ())
    return (n // 2).bit_length() + n % 2


def _covers(marks, n):
    """Test the necessary all-blank interval inequalities via sorted gaps."""
    m, eps = n // 2, 1 - n % 2
    gaps = sorted(b - a for a, b in zip(marks, marks[1:] + (n + marks[0],)))
    total = 0
    for gap in gaps:
        if total >= m - eps:
            return True
        if gap > total + eps + 1:
            return False
        total += gap
    return True


def minimum_layout(n):
    """Find a smallest zero-penalty layout, or None. Exponential search.

    Reject insufficient budgets and impossible spacings by proof. Test
    the remaining layouts at the diameter with the exact policy recurrence.
    """
    low = lower_bound(n)
    m = n // 2
    # These two positions must start in opposite directions. On even rings
    # each can afford one hold, but no further information comes from it.
    left, right = m - 1 + n % 2, m + 1
    free = tuple(x for x in range(n) if x not in (left, right))
    # Reflection fixes home and interchanges left and right. Complementing
    # the track proves that a minimum uses at most floor(n/2) marks.
    for count in range(low, min(m, low + 1) + 1):
        for extra in combinations(free, count - 1):
            marks = tuple(sorted((left,) + extra))
            if _covers(marks, n) and _decide(n, sum(1 << j for j in marks), None, m) is not None:
                return marks
    if n not in (3, 5, 7, 9):
        raise RuntimeError("no design found within the constructive bound")
    return None


# Finite base of the construction. For odd n add the slot m.
_SMALL = {
    2: (0, 1), 3: (0, 1, 2), 4: (1, 3, 4), 5: (0, 1, 2, 4),
    6: (0, 1, 3, 5), 7: (0, 3, 4, 6), 8: (0, 3, 5, 7),
    9: (0, 1, 3, 6, 8), 10: (0, 1, 4, 7, 9), 11: (0, 1, 4, 8, 10),
    12: (0, 1, 5, 9, 11), 13: (0, 1, 6, 10, 12), 14: (0, 2, 7, 11, 13),
    15: (0, 3, 8, 12, 14), 16: (0, 5, 9, 13, 15), 17: (0, 5, 11, 14, 16),
    18: (0, 5, 11, 15, 17), 19: (0, 1, 6, 12, 16, 18), 20: (0, 6, 13, 17, 19),
}


_OFFSETS = (
    ((-4, 0, 4), (-3, 1, 2), (-2, -1, 3)),
    ((-5, 1, 5), (-4, 2, 3), (-3, 0, 4)),
    ((-5, 2, 5), (-3, 1, 4), (-1, 0, 3)),
)


def _finish(m, prefix):
    existing = {b - a for a, b in zip(prefix, prefix[1:])}
    remaining = m - prefix[-1]
    if m < 64:
        options = combinations(range(1, (m + 1) // 3 + 1), 3)
    else:
        h, residue = divmod(remaining, 3)
        options = (tuple(h + u for u in triple) for triple in _OFFSETS[residue])
    for gaps in options:
        if sum(gaps) != remaining or existing.intersection(gaps):
            continue
        r = prefix.copy()
        for p in gaps:
            if p > r[-1] + 1 or 3*p > m + 1:
                break
            r.append(r[-1] + p)
        else:
            return r
    raise RuntimeError("missing triple")


def sparse_layout(n):
    """Construct a zero-penalty track with at most lower_bound(n)+1 marks."""
    _layout(n, ())
    if n in (3, 5, 7, 9):
        return None
    m = n // 2
    if m <= 20:
        return _SMALL[m] + ((m,) if n % 2 else ())
    prefix = [(1 << i) - 1 for i in range(1 - n % 2, m.bit_length() - 1)]
    return tuple(m - r for r in reversed(_finish(m, prefix)))
