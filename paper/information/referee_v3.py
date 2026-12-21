"""Forward, all-target audit of the 78-card results. Python 3.9+, no imports from the paper."""
from collections import Counter, defaultdict
from functools import cache
from itertools import permutations

def solve(q):
    pairs = list(permutations(range(3*q), 2))
    number = {p: i for i, p in enumerate(pairs)}
    all_starts = tuple(range(len(pairs)))
    everything = (1 << len(pairs)) - 1

    # A row stores the successors of one physical start for all six rank maps.
    def successors(x, y):
        return tuple(number[q*p[x % 3] + q-1 - x//3, q*p[y % 3] + q-1 - y//3]
                     for p in permutations(range(3)))

    next_pair = [successors(*p) for p in pairs]
    for column in zip(*next_pair):
        if set(column) != set(all_starts):
            raise ValueError("Non-permutation")

    # Each bit denotes a TARGET. At time zero only the current pair is possible.
    # From a singleton any permutation may be used, with or without disclosure.
    known = [[1 << i for i in all_starts]]
    for t in range(13):
        a = known[-1]
        known.append([a[b] | a[c] | a[d] | a[e] | a[f] | a[g]
                      for b, c, d, e, f, g in next_pair])

    @cache
    def branches(S):
        groups = defaultdict(list)
        for i in S:
            x, y = pairs[i]
            groups[x % 3, y % 3].append(i)
        return tuple(tuple(tuple(sorted(next_pair[i][j] for i in group))
                           for j in range(6)) for group in groups.values())

    @cache
    def targets(S, t, r):
        if len(S) == 1:
            return known[t][S[0]]
        if t == 0:
            return 0
        common = everything
        if r == 0:
            for i in S:
                common &= known[t][i]
        else:
            for options in branches(S):
                possible = 0
                for child in options:
                    possible |= targets(child, t-1, r-1)
                common &= possible
        return common

    def tables():
        out = []
        # Never reveal is computed separately by waiting for the horizon.
        for delay in (0, 1, 2, 3, None):
            masks = [targets(all_starts, t, t if delay is None else delay)
                     for t in range(14)]
            if masks[-1] != everything:
                raise ValueError("Horizon too small")
            out.append([next(t for t, m in enumerate(masks) if m & (1 << i))
                        for i in all_starts])
            targets.cache_clear()
        return dict(zip(pairs, zip(*out)))

    return tables()

if __name__ == "__main__":
    small = solve(8)
    if small[1, 13] != (5, 6, 6, 6, 6):
        raise ValueError("Boundary check failed")
    print("24 cards, (1, 13)", small[1, 13])
    curves = solve(26)
    checks = {(0, 39): (7, 8, 9, 10, 10), (0, 13): (8, 9, 10, 11, 11),
              (0, 22): (8, 9, 9, 10, 10)}
    for p, expected in checks.items():
        if curves[p] != expected:
            raise ValueError((p, curves[p]))
        print(p, curves[p])
    eligible = []
    for (x, y), row in curves.items():
        F, a, b, c, R = row
        if c != R or any(v-u not in (0, 1) for u, v in zip(row, row[1:])):
            raise ValueError(("increments or endpoint", x, y, row))
        residue = 27*(y-x) % 78
        if min(residue, 78-residue) >= 29:
            eligible.append(row)
            if any(v < 7+r for r, v in enumerate(row[:4])):
                raise ValueError(("lower bound", x, y, row))
            if F == 7 and row != checks[0, 39]:
                raise ValueError(("equality", x, y, row))
    if len(eligible) != 1638:
        raise ValueError(len(eligible))
    print("All targets", len(curves), "eligible", len(eligible))
    print("Eligible curves", sorted(Counter(eligible).items()))
    print("Eligible gaps", sorted(Counter(r[-1]-r[0] for r in eligible).items()))
