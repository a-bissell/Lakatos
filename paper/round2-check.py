"""Exhaustive signed saturation checks, independent of the paper's verifier."""
from itertools import combinations, product
from math import comb


def check(n):
    pairs = list(combinations(range(n), 2))
    full = (1 << len(pairs)) - 1
    stars = [sum(1 << j for j, e in enumerate(pairs) if i in e) for i in range(n)]
    # Minimum removed vertices over partial two-colorings with no uncut edge.
    tau = [n]*(full+1)
    for c in product((-1, 0, 1), repeat=n):
        forbidden = sum(1 << i for i, (a, b) in enumerate(pairs)
                        if c[a] == c[b] != -1)
        tau[full ^ forbidden] = min(tau[full ^ forbidden], c.count(-1))

    # A bit at position n+t records an assignment with every edge scoring +1.
    def score(mask):
        a, b, c, d = [(mask >> i) & 1 for i in range(4)]
        return (a-d)*(c-b)

    rows = {(score(x), *(score(x & y) > 0 for y in range(16))): x for x in range(16)}
    masks = list(rows.values())
    compatible = [[score(x & y) == 1 for y in masks] for x in masks]
    shift = [score(x)+1 for x in masks]
    feasible = [0]*(full+1)
    for ids in product(range(len(masks)), repeat=n):
        support = sum(1 << i for i, (a, b) in enumerate(pairs) if compatible[ids[a]][ids[b]])
        feasible[support] |= 1 << sum(shift[x] for x in ids)
    # Pass witnesses down to every spanning subgraph.
    for i in range(len(pairs)):
        bit = 1 << i
        for g in range(full+1):
            if g & bit:
                tau[g ^ bit] = min(tau[g ^ bit], tau[g])
                feasible[g ^ bit] |= feasible[g]
    for g in range(full+1):
        isolates = sum(not (g & star) for star in stars)
        for t in range(-n, n+1):
            assert bool(feasible[g] & (1 << (n+t))) == (tau[g] <= isolates+t)
    return (full+1)*(2*n+1)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for s in range(1001):
        total = 0
        for p in range(s//2+1):
            h, z = s-p, s-2*p
            if p:
                total += z//2 + (z+1)//2 - h//2
            assert total == (h-1)**2//4 - (z-1)**2//4
            assert total == comb(p, 2) + p*z + z*z//4 - h*h//4
    print('Greedy sum PASS through s=1000')
    print(sum(check(n) for n in range(7)), 'graph/gain pairs: signed saturation PASS')
