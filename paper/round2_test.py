"""Exhaust all labelled graphs through order seven via deletion recurrences."""
from itertools import combinations


def D(n):
    return (n - 1)**2 // 4


def verify(n):
    incident = [0]*n
    for j, (u, v) in enumerate(combinations(range(n), 2)):
        incident[u] |= 1 << j
        incident[v] |= 1 << j
    size = 1 << (n*(n-1)//2)
    f, tau = bytearray(size), bytearray(size)
    # Mark exactly the graphs contained in some complete bipartite graph.
    bip = bytearray(size)
    bip[0] = 1
    for side in range(1 << max(0, n-1)):
        cut = 0
        for u in range(n):
            if side >> u & 1:
                cut ^= incident[u]
        g = cut
        while g:
            bip[g] = 1
            g = (g-1) & cut
    best = eligible = 0
    for g in range(size):
        if not bip[g]:
            h, cost = g, n*n
            while h:
                bit = h & -h
                cost = min(cost, f[g ^ bit])
                h ^= bit
            f[g] = cost + 1
            tau[g] = 1 + min(tau[g & ~mask] for mask in incident if g & mask)
        i = sum((g & mask) == 0 for mask in incident)
        assert f[g] <= D(n-i) - D(n-i-tau[g]), (n, g)
        if i >= tau[g]:
            eligible += 1
            best = max(best, f[g])
    assert best == ((n-1)**2 + 6)//12
    print(n, size, eligible, best)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('ledgers require assertions enabled')
    for n in range(8):
        verify(n)
