"""Standalone checks for the manuscript. No imports from the search code."""
from itertools import combinations, product
from math import comb
from fractions import Fraction


def count(edges, n, k):
    return sum(all(e in edges for e in combinations(vertices, 2))
               for vertices in combinations(range(n), k))


def audit():
    # Derive signs from full graphs, including unchanged terminal edges.
    old, new = {(0, 1), (2, 3)}, {(0, 2), (1, 3)}
    labels = ['01', '01', '01', '00', '01', '01', '01', '00',
              '01', '01', '01', '00', '11', '11', '11', '00']
    sign = [0, 0, 0, -1, 0, 1, 0, 0, 0, 0, 1, 0, -1, 0, 0, 0]
    tight = cases = 0
    for x, y, free in product(range(16), range(16), range(8)):
        edges = {(i, v) for v, mask in enumerate((x, y), 4)
                 for i in range(4) if mask >> i & 1}
        edges.update(e for i, e in enumerate([(0, 3), (1, 2), (4, 5)]) if free >> i & 1)
        tri, four = (count(edges | new, 6, k) - count(edges | old, 6, k) for k in (3, 4))
        assert tri == sign[x] + sign[y]
        assert four == sign[x & y] * (free >> 2)
        if free != 4:
            continue
        for a, b in product(range(1+abs(sign[x])), range(1+abs(sign[y]))):
            paid = 2 if a or b else sum(i != j for i, j in zip(labels[x], labels[y]))
            slack = paid + (1-a)*sign[x] + (1-b)*sign[y] - 2*four
            assert slack >= 0
            tight += slack == 0
            cases += 1
    assert cases == 400
    print('2048 six-vertex graphs,', cases, 'ordered inequalities,', tight, 'tight')


def gap():
    # Independent complete multipartite MaxCut evaluation. Twin classes
    # can each be placed intact by best response to all other classes.
    for s in range(101):
        best = 0
        for p in range(s//2+1):
            z = s-2*p
            h = z+p
            bound = comb(p, 2) + p*z + z*z//4 - h*h//4
            assert bound == (Fraction((s-1)**2, 12) - Fraction((3*p-s+1)**2, 12)
                             + Fraction(h % 2 - s % 2, 4))
            for b in range(z//2+1):
                a = z-b
                # Opposite parts, or on the same side (subtract missing ab).
                cut = max(max((a+i)*(b+p-i), i*(h-i)-a*b) for i in range(p+1))
                loss = comb(p, 2)+p*z+a*b-cut
                assert loss <= bound
                if a-b <= 1:
                    assert loss == bound
                best = max(best, loss)
        assert best == round(Fraction((s-1)**2, 12))
    print('All multipartite splits and rounding through s=100')


def bipartization():
    # Enumerate vertex deletions in increasing size. Each coloring of the
    # remainder specifies a set of edges that must be absent for it to work.
    for n in range(7):
        pairs = list(combinations(range(n), 2))
        stars = [sum(1 << k for k, e in enumerate(pairs) if v in e) for v in range(n)]
        tests = []
        for size in range(n+1):
            for deleted in combinations(range(n), size):
                rest = sorted(set(range(n)) - set(deleted))
                for colors in product((7, 13), repeat=len(rest)):
                    labels = dict(zip(rest, colors))
                    forbidden = sum(1 << k for k, (u, v) in enumerate(pairs)
                                    if u in labels and v in labels and labels[u] == labels[v])
                    tests.append((size, forbidden, deleted, labels))
        cuts = {mask for size, mask, _, _ in tests if size == 0}
        maximum = 0
        eligible = 0
        for graph in range(1 << len(pairs)):
            isolates = [v for v, star in enumerate(stars) if not graph & star]
            tau, _, deleted, labels = next(row for row in tests if not graph & row[1])
            if tau > len(isolates):
                continue
            eligible += 1
            maximum = max(maximum, min((graph & mask).bit_count() for mask in cuts))
            assignment = dict(labels)
            assignment.update(dict.fromkeys(deleted, 5))
            assignment.update(dict.fromkeys(isolates[:tau], 3))
            assert sum((x == 5) - (x == 3) for x in assignment.values()) == 0
            assert all(assignment[u] & assignment[v] == 5
                       for k, (u, v) in enumerate(pairs) if graph >> k & 1)
        assert maximum == round(Fraction((n-1)**2, 12))
        print('Order', n, 'eligible graphs', eligible, 'maximum edge cost', maximum)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit()
    gap()
    bipartization()
    print('MANUSCRIPT AUDIT PASS')
