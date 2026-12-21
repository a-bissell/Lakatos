"""Sharp switch frontiers. m counts exterior vertices, t is the triangle gain."""
from itertools import combinations
from math import comb


def conditioned(m, t, r):
    """Maximum signed change of K_(r+2), allowing the exterior to vary."""
    if m < 0 or abs(t) > m or r < 2:
        raise ValueError('require m >= |t| and r >= 2')
    z = m - abs(t)
    return comb(m + min(t, 0), r) - comb(z//2, r) - comb(z-z//2, r)


def witness(m, t):
    """One simultaneous maximizer for every r >= 2."""
    if abs(t) > m:
        raise ValueError('infeasible triangle change')
    z = m - abs(t)
    labels = [5 if t >= 0 else 3]*abs(t) + [7]*(z//2) + [13]*(z-z//2)
    return labels, set(combinations(range(max(-t, 0), m), 2))


def budget_cut(m, edges, t):
    """Maximize incident edges plus a cut on the rest. Exponential reference."""
    if not 0 <= t <= m:
        raise ValueError('deletion budget outside 0..m')
    best = -1
    for reserved in combinations(range(m), t):
        rest = sorted(set(range(m)) - set(reserved))
        # Fix the final color to remove color-exchange symmetry.
        for mask in range(1 << max(0, len(rest)-1)):
            labels = [5]*m
            for i, vertex in enumerate(rest):
                labels[vertex] = 7 if mask >> i & 1 else 13
            score = sum(labels[u] != labels[v] or labels[u] == 5 for u, v in edges)
            if score > best:
                best, optimum = score, labels
    return best, optimum


def worst_gap(m, t):
    """Largest possible excess over budget_cut across all m-vertex hosts."""
    if not 0 <= t <= m:
        raise ValueError('require 0 <= t <= m')
    s = m-t
    return max((comb(p, 2) + p*(s-2*p) + (s-2*p)**2//4 - (s-p)**2//4, p)
               for p in range(s//2+1))
