"""Direct validation of the induced edge-profile switch frontier, Python 3.10+."""
from itertools import combinations
from itertools import accumulate
from math import comb
from random import Random


def parity(m, d, s):
    return sum(comb(s, j)*comb(m-s, d-j) for j in range(1, d+1, 2))


def moment(m, d, s):
    diagonal = s*comb(m-1, d-1)
    return diagonal + (s*(s-1)*comb(m-2, d-2) if d >= 2 else 0)


def evaluation(m, d, s, z):
    # For z=1/2 use the reversed polynomial represented by z=-2.
    if z == 1:
        return moment(m, d, s)
    if z == 0:
        return comb(m, d)-comb(m-s, d)
    return 2**comb(d, 2)*sum(comb(s, j)*comb(m-s, d-j)
                            * (2**d-2**(d-j))**2 for j in range(d+1))


def frontier(m, d, z=1):
    """Pareto corners of (absolute parity change / 4, absolute evaluation)."""
    corners, best = [], -1
    for s in reversed(range(m+1)):
        b = parity(m, d, s)
        if b > best:
            corners.append((b, evaluation(m, d, s, z)))
            best = b
    return nondominated(corners)


def nondominated(points):
    result, best = [], -1
    for b, f in sorted(set(points), reverse=True):
        if f > best:
            result.append((b, f))
            best = f
    return result[::-1]


def verify_prefixes(m, d, histograms):
    # An induced set gaining/losing one edge contributes +/- z^e (z-1).
    # Divide the remaining signed histogram by (z-1)^2 by two prefix sums.
    length = comb(d+2, 2)-2
    bounds = []
    for s in range(m+1):
        h = [0]*length
        for j in range(1, d+1):
            copies = comb(s, j)*comb(m-s, d-j)
            for i in range(j):
                for l in range(j):
                    h[i+l] += copies
        bounds.append((parity(m, d, s), tuple(accumulate(h))))
    attained = [set(), set()]
    for histogram in histograms:
        *q, a, b = accumulate(accumulate(histogram))
        assert a == b == 0 and len(q) == length
        threshold = abs(sum(q[::2])-sum(q[1::2]))
        cap = next(h for t, h in reversed(bounds) if t >= threshold)
        for orientation, values in enumerate((q, reversed(q))):
            profile = tuple(accumulate(map(abs, values)))
            assert all(x <= y for x, y in zip(profile, cap))
            attained[orientation].add((threshold, profile))
    for witnesses in attained:
        assert set(bounds) <= witnesses


def check(n, rng):
    bits = {e: 1 << i for i, e in enumerate(combinations(range(n), 2))}
    old, new = bits[0, 1] | bits[2, 3], bits[0, 2] | bits[1, 3]
    free = ((1 << len(bits))-1) ^ old ^ new
    m = n-4
    # Count directly from induced edge masks. Skip a set only if its
    # deleted and inserted edge counts agree (its contribution is zero).
    masks = {}
    for d in range(1, m+1):
        masks[d] = []
        for vertices in combinations(range(n), d+2):
            mask = sum(bits[e] for e in combinations(vertices, 2))
            change = (mask & new).bit_count() - (mask & old).bit_count()
            if change:
                assert abs(change) == 1
                masks[d].append((mask & free, change))

    def cases():
        if n <= 7:
            rest = free
            while True:
                yield rest
                if not rest:
                    return
                rest = (rest-1) & free
        for _ in range(100):
            yield rng.getrandbits(len(bits)) & free
        for s in range(m+1):
            base = sum(bits[i, v] for i in (0, 2) for v in range(4, 4+s))
            yield base
            yield free ^ base

    seen = {(d, z): set() for d in masks for z in (0, 1, 2, -2)}
    histograms = {d: set() for d in masks}
    pairs = [comb(i, 2) for i in range(len(bits)+1)]
    for count, base in enumerate(cases(), 1):
        for d, blocks in masks.items():
            odd = weight = linear = quadratic = 0
            independent = high = low = 0
            degree = comb(d+2, 2)
            histogram = [0]*degree
            for mask, sign in blocks:
                e = (base & mask).bit_count()
                histogram[e] += sign
                # Direct differences on adding an edge to e existing edges.
                odd += sign if e % 2 == 0 else -sign
                weight += sign*pairs[e]
                linear += sign
                quadratic += sign*e
                independent += sign * (e == 0)
                high += sign * (1 << e)
                low += sign * (1 << (degree-1-e))
            assert linear == quadratic == odd % 4 == 0
            histograms[d].add(tuple(histogram))
            for z, value in ((0, independent), (1, weight), (2, high), (-2, low)):
                seen[d, z].add((abs(odd)//4, abs(value)))
    for d, values in histograms.items():
        verify_prefixes(m, d, values)
    for (d, z), points in seen.items():
        actual = nondominated(points)
        assert actual == frontier(m, d, z), (n, d, z, actual, frontier(m, d, z))
    if n <= 7:
        assert count == 1 << (len(bits)-4)
    return count


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    rng = Random(20261221)
    print('Exhaustive fixed orientation N=5..7:', [check(n, rng) for n in range(5, 8)])
    print('Sampled plus witnesses N=8..12:', [check(n, rng) for n in range(8, 13)])
    print('N=12, k=4 corners', frontier(8, 2))
    print('PROFILE FRONTIER PASS')


if __name__ == '__main__':
    main()
