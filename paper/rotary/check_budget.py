"""Independent audit of the sparse-marker dip. Run with Python 3.9+.

Enumerate every layout below each stated budget, without symmetry reduction
or spacing filters. A single witness gives the matching upper bound.
"""

from itertools import combinations
from math import comb


def at_diameter(n, marks):
    """Is a common deadline of floor(n/2) ticks possible from every start?"""
    marked = [False] * n
    for x in marks:
        marked[x] = True

    def possible(group, ticks):
        # The group has already given its current reading. All candidates
        # are within 'ticks' of home, so a known position can finish.
        if len(group) <= 1:
            return True
        # With no disclosure, holding here repeats the same reading.
        # Move that hold to the end of the branch, after reaching home.
        for direction in (-1, 1):
            dark, light = [], []
            for x in group:
                y = (x + direction) % n
                if min(y, n - y) > ticks - 1:
                    break
                (light if marked[y] else dark).append(y)
            else:
                if possible(dark, ticks - 1) and possible(light, ticks - 1):
                    return True
        return False

    blanks = [x for x in range(n) if not marked[x]]
    return possible(blanks, n // 2) and possible(marks, n // 2)


def main():
    witnesses = {
        34: (0, 5, 11, 14, 16),
        36: (0, 5, 11, 15, 17),
        38: (0, 1, 6, 12, 16, 18),
        40: (0, 6, 13, 17, 19),
    }
    for n, witness in witnesses.items():
        if tuple(sorted(set(witness))) != witness or not set(witness) <= set(range(n)):
            raise ValueError(("invalid witness", n, witness))
        if not at_diameter(n, witness):
            raise ValueError(("witness failed", n, witness))
        rejected = []
        for k in range(len(witness)):
            total = 0
            for marks in combinations(range(n), k):
                if at_diameter(n, marks):
                    raise ValueError(("smaller solution", n, marks))
                total += 1
            if total != comb(n, k):
                raise ValueError(("incomplete enumeration", n, k, total))
            rejected.append(total)
        print(f"n={n}  ticks={n // 2}  minimum={len(witness)}  witness={witness}")
        print(f"  Rejected by size 0..{len(witness) - 1}: {rejected}", flush=True)


if __name__ == "__main__":
    main()
