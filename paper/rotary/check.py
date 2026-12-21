"""Bottom-up audit of every marking on 3 through 9 slots (Python 3.9+).

Run from the checkout with python paper/rotary/check.py. Pass --reference-only
to reproduce the counts without a copy of the Lakatos code.
"""

import argparse
import sys
from collections import Counter
from itertools import combinations
from math import inf
from pathlib import Path


def reference(n):
    """Yield each layout with (D(0), ..., D(n), R), including impossible R."""
    subsets = [frozenset(s) for k in range(n + 1) for s in combinations(range(n), k)]
    index = {s: i for i, s in enumerate(subsets)}

    def move(s, d):
        return index[frozenset((x + d) % n for x in s)]

    shifts = [(move(s, -1), move(s, 0), move(s, 1)) for s in subsets]
    # A family is a Boolean vector indexed by subsets. The last entry is
    # the full ring. With exact position visible, q remaining moves suffice
    # precisely for subsets inside the radius-q ball around home.
    balls = [tuple(all(min(x, n - x) <= q for x in s) for s in subsets)
             for q in range(n // 2 + 1)]

    for marks in subsets:
        reports = [(index[s - marks], index[s & marks]) for s in subsets]

        def step(family):
            # The move may depend on the report but must work for its
            # entire class. The empty class always wins.
            can = [family[a] or family[b] or family[c] for a, b, c in shifts]
            return tuple(can[blank] and can[marked] for blank, marked in reports)

        # Never disclose. The hold move makes this an increasing sequence
        # of families. A fixed point rules out every longer horizon too.
        family, t, never = balls[0], 0, inf
        while True:
            if family[-1] and never == inf:
                never = t
            larger = step(family)
            if larger == family:
                break
            family, t = larger, t + 1

        # Finishing before disclosure costs R. Otherwise apply the report
        # operator r times to the family with q fully observed moves left.
        # There is no need for q beyond the diameter.
        curve = [never] * (n + 1)
        for q, family in enumerate(balls):
            for r in range(n + 1):
                if family[-1]:
                    curve[r] = min(curve[r], r + q)
                if r < n:
                    family = step(family)
        yield tuple(sorted(marks)), (*curve, never)


def singleton(n, marked):
    """Closed form under test. This is not called by the reference algorithm."""
    d = min(marked, n - marked)
    never = n - 2 + max(d, 1)

    def delayed(r):
        # ceil((n + d + 2*r - 2)/3) is the integer quotient below.
        return min(never, n // 2 + r, max(n - d - 1, (n + d + 2*r) // 3))

    return (*(delayed(r) for r in range(n + 1)), never)


def audit(compare=None):
    count = entries = 0
    for n in range(3, 10):
        table = dict(reference(n))
        if len(table) != 2**n:
            raise ValueError(("incomplete enumeration", n))
        delays = (*range(n + 1), None)
        for marks, row in table.items():
            periodic = any(all((i + k) % n in marks for i in marks) for k in range(1, n))
            if (row[-1] == inf) != periodic:
                raise ValueError(("periodicity", n, marks, row))
            if row[0] != n // 2 or any(b - a not in (0, 1)
                                      for a, b in zip(row, row[1:-1])):
                raise ValueError(("disclosure increments", n, marks, row))
            if len(marks) == 1 and row != singleton(n, marks[0]):
                raise ValueError(("single mark", n, marks, row))
            if compare is not None:
                for r, value in zip(delays, row):
                    other = compare(n, marks, delay=r)
                    if other != value:
                        raise ValueError(("horizon mismatch", n, marks, r, value, other))
            count += 1
            entries += len(row)
        hist = Counter(row[-1] for row in table.values())
        print(f"n={n}  layouts={len(table)}  R counts={dict(sorted(hist.items()))}")
        if n == 8:
            triple = {m: row[-1] for m, row in table.items() if len(m) == 3}
            best = sorted(m for m, t in triple.items() if t == 4)
            if best != [(1, 3, 4), (4, 5, 7)] or len(triple) != 56:
                raise ValueError(("three-mark layouts", best, len(triple)))
            print("Three-mark R counts", dict(sorted(Counter(triple.values()).items())))
            print("Three-mark layouts attaining four ticks", best)
    action = "Compared" if compare else "Computed"
    print(f"{action} {entries} horizons for {count} layouts.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-only", action="store_true")
    if parser.parse_args().reference_only:
        audit()
    else:
        sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
        from domains.rotary import horizon

        audit(horizon)
