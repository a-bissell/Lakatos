"""Maximize excess over all exteriors without using the manuscript's join lemma."""
from fractions import Fraction
from itertools import combinations, combinations_with_replacement


def payoff(x):
    a, b, c, d = (int(i in x) for i in range(4))
    return a*c + b*d - a*b - c*d


def types():
    masks = [set(c) for k in range(5) for c in combinations(range(4), k)]
    # Only vertex signs and the indicator of positive edge score matter.
    grouped = {}
    for x in masks:
        grouped[payoff(x), tuple(payoff(x & y) > 0 for y in masks)] = x
    return list(grouped.values())


def deficit(labels, t):
    # For fixed assignments, a nonpositive edge can only hurt the excess.
    # A positive edge adds one to the objective and at most one to F.
    # Hence the worst host contains exactly all positive pairs.
    m = len(labels)
    adj = [sum(1 << j for j in range(i) if payoff(x & labels[j]) > 0)
           for i, x in enumerate(labels)]
    inside = [0]*(1 << m)
    best = m*m
    for u in range(1, 1 << m):
        i = u.bit_length()-1
        inside[u] = inside[u ^ (1 << i)] + (adj[i] & u).bit_count()
    for retained in combinations(range(m), m-t):
        u = sum(1 << j for j in retained)
        side = u
        while True:
            best = min(best, inside[side] + inside[u ^ side])
            if not best or not side:
                break
            side = (side-1) & u
        if not best:
            return 0
    return best


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    classes = types()
    count = 0
    for m in range(10):
        peaks = {}
        for labels in combinations_with_replacement(classes, m):
            t = sum(map(payoff, labels))
            peaks[t] = max(peaks.get(t, -1), deficit(labels, abs(t)))
            count += 1
        for t in range(m+1):
            expected = round(Fraction((m-t-1)**2, 12))
            assert peaks[t] == max(peaks[t], peaks[-t]) == expected
        print(m, [peaks[t] for t in range(m+1)])
    print(len(classes), 'classes,', count, 'multisets, ADVERSARIAL PASS')


if __name__ == '__main__':
    main()
