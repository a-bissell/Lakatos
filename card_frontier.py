"""Compare fixed-rank depth bounds with all possible rank words."""
from bisect import bisect_right
from math import gcd


def guaranteed(n, b, r):
    p = n % b
    if not p:
        return b**r >= 2*n - gcd(n, b**r)
    if 2*p <= b:
        return n <= p*b**(r-1)
    return 2*n <= b**r + b % 2 * (2*p-b)


def gap_witness(n, b, r):
    """For b>=3 and b^r/2 < n <= b^r return one impossible target, or None."""
    B = b**r
    if not (b >= 3 and r >= 2 and B < 2*n <= 2*B):
        raise ValueError('outside split-gap domain')
    q, p = divmod(n, b)
    digits = [b*((a+1)*q + min(a, p)) + (p if a < p else 0) - n
              for a in range(b)]
    reflected = [(b-1)*n - d for d in digits]

    def block(start, stop):
        values = [0]
        for i in reversed(range(start, stop)):
            row = reflected if (r-1-i) % 2 else digits
            values = [b*x + d for x in values for d in row]
        return sorted(values)

    split = r//2
    low = block(0, split)
    shifts = [b**split*x for x in block(split, r)]
    W = B - n
    span = low[-1]

    def miss(left, right):
        t = left//B + 1
        return t if t*B < right-W else None

    for i, shift in enumerate(shifts):
        prev = shifts[i-1]+span if i else shift
        end = shift+span
        nxt = shifts[i+1] if i+1 < len(shifts) else end
        for u, v in ((prev, shift), (max(shift, prev), shift+low[1]),
                     (shift+low[-2], min(end, nxt))):
            t = miss(u, v)
            if t is not None:
                return t

    residues = sorted(((-s) % B, s) for s in shifts)
    residues += [(x+B, s) for x, s in residues]
    for u, v in zip(low[1:-2], low[2:-1]):
        x, shift = residues[bisect_right(residues, (u % B, shifts[-1]))]
        if x - u % B < v-W-u:
            return (u+shift)//B + 1
    return None


def universal(n, b, r):
    if not (n >= b >= 2 and r >= 1):
        raise ValueError('require N >= b >= 2 and positive depth')
    if guaranteed(n, b, r):
        return True
    if 2*(n % b) <= b or n > b**r:
        return False
    return gap_witness(n, b, r) is None


def extrema(n, b, x):
    # Physical pickup. All unselected piles remain in index order.
    q, p = divmod(n, b)
    j = x % b
    depth = q + (j < p) - 1 - x//b
    others = [q + (i < p) for i in range(b) if i != j]
    yield depth
    for height in others:
        depth += height
        yield depth


def all_words(n, b, r):
    # Images are intervals by monotonicity and unit step of each rank map.
    # Endpoint pairs with identical futures may be merged.
    frontier = {(0, n-1)}
    for _ in range(r):
        frontier = {(a, z) for lo, hi in frontier
                    for a, z in zip(extrema(n, b, hi), extrema(n, b, lo))}
    return {a for a, z in frontier if a == z}


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    cases = [0]*3
    extra = []
    for b in range(2, 17):
        for n in range(b, 257):
            r = 1
            while b**r < n:
                r += 1
            p = n % b
            group = 0 if not p else 1 if 2*p <= b else 2
            cases[group] += 1
            found = all_words(n, b, r)
            assert universal(n, b, r) == (len(found) == n), (n, b, r)
            if b >= 3 and r >= 2 and b**r < 2*n:
                t = gap_witness(n, b, r)
                assert (t is None and len(found) == n) or (t is not None and
                       0 <= t < n and t not in found), (n, b, r, t)
            if guaranteed(n, b, r):
                assert len(found) == n, (n, b, r)
            elif group < 2:
                assert len(found) < n, (n, b, r)
                if p:
                    assert n//b not in found
            elif len(found) == n:
                extra.append((n, b, r))
            assert guaranteed(n, b, r+1)
    print('Equal, small positive, large residue cases', cases)
    print('Successful outside the sufficient region', extra)
    assert (22, 6, 2) in extra
    for m in range(2, 17):
        for p in range(m+1, 2*m):
            n = 2*m*m+p
            assert (len(all_words(n, 2*m, 2)) == n) == (m % 2 == 1 and p % 2 == 0)
    print('120 exact two-round parity cases PASS')
    assert len(all_words(52, 6, 3)) == 52
    print('CARD FRONTIER PASS')


if __name__ == '__main__':
    main()
