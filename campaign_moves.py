"""Predeclared legal move streams for experiments/campaign-plan.md."""
from itertools import combinations
from math import comb, gcd

import invariants as inv

CARDS = ('agreement', 'agreement_parity', 'gap', 'gap_squared', 'circular_gap',
         'minimum', 'maximum', 'sum', 'product', 'sum_squares', 'xor', 'gcd')
GRAPHS = ('edges', 'wedges', 'triangles', 'independent_triples', 'connected',
          'components', 'cycles4', 'cliques4', 'induced_cycles4',
          'independent4', 'paths4', 'diamonds')


def card_scores(n, a, b, agreement):
    gap = b-a
    return (agreement, agreement % 2, gap, gap*gap, min(gap, n-gap),
            a, b, a+b, a*b, a*a+b*b, a ^ b, gcd(a, b))


def cards(n):
    digits = [inv.digits(p, 3, inv.width(n, 3)) for p in range(n)]
    pairs = {}
    for a, b in combinations(range(n), 2):
        signature = tuple(i for i, (x, y) in enumerate(zip(digits[a], digits[b])) if x == y)
        pairs[a, b] = signature, card_scores(n, a, b, len(signature))
    for order in inv.all_orders(3):
        dest = inv.inverse(inv.final_deck(n, 3, [order]))
        for (a, b), (sig, before) in pairs.items():
            x, y = sorted((dest[a], dest[b]))
            yield sig, (a, b, order), before, pairs[x, y][1]


def card_cases(n):
    return 6 * comb(n, 2)


def graph_cases(n):
    return 1 << (comb(n, 2)-4)


def graph_features(n):
    edges = list(combinations(range(n), 2))
    bits = {e: 1 << i for i, e in enumerate(edges)}
    triples = [sum(bits[e] for e in combinations(t, 2)) for t in combinations(range(n), 3)]
    quads = []
    for vertices in combinations(range(n), 4):
        local = list(combinations(vertices, 2))
        table = {}
        for subset in range(64):
            chosen = [e for i, e in enumerate(local) if subset & (1 << i)]
            degrees = sorted(sum(v in e for e in chosen) for v in vertices)
            k = len(chosen)
            cycle = degrees == [2, 2, 2, 2]
            # A diamond contains one spanning cycle and K4 contains three.
            cycles = 3 if k == 6 else int(k == 5 or cycle)
            path = degrees == [1, 1, 2, 2]
            table[sum(bits[e] for e in chosen)] = (cycles, k == 6, cycle, k == 0, path, k == 5)
        quads.append((sum(bits[e] for e in local), table))

    def measure(g):
        adj = [0]*n
        size = 0
        for e, bit in bits.items():
            if g & bit:
                u, v = e
                adj[u] |= 1 << v
                adj[v] |= 1 << u
                size += 1
        degrees = tuple(bin(a).count('1') for a in adj)
        unseen = (1 << n)-1
        components = 0
        while unseen:
            components += 1
            todo = unseen & -unseen
            while todo:
                bit = todo & -todo
                unseen ^= bit
                todo = (todo ^ bit) | (adj[bit.bit_length()-1] & unseen)
        tri = empty = 0
        for mask in triples:
            x = g & mask
            tri += x == mask
            empty += x == 0
        motifs = tuple(map(sum, zip(*(table[g & mask] for mask, table in quads))))
        return degrees, (size, sum(comb(d, 2) for d in degrees), tri, empty,
                         int(components == 1), components, *motifs)
    return bits, measure


def graphs(n):
    bits, measure = graph_features(n)
    remove = bits[0,1] | bits[2,3]
    add = bits[0,2] | bits[1,3]
    free = ((1 << len(bits))-1) ^ (remove | add)
    rest = 0
    while True:
        sig, before = measure(rest | remove)
        _, after = measure(rest | add)
        yield sig, (rest | remove, rest | add), before, after
        if rest == free:
            break
        rest = (rest-free) & free


DOMAINS = dict(cards=(CARDS, (9, 27, 81, 243), cards, card_cases),
               graphs=(GRAPHS, (4, 5, 6, 7), graphs, graph_cases))
