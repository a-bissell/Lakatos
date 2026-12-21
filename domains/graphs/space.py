"""Bounded labeled simple graphs. Bit i denotes edge i in lexicographic order."""
from functools import lru_cache
from itertools import combinations
from math import comb
from typing import NamedTuple

MAX_N = 6


@lru_cache(None)
def edges(n):
    if not 0 <= n <= MAX_N:
        raise ValueError('Graph size outside the exhaustive domain')
    return tuple(combinations(range(n), 2))


def graph_count(n):
    return 1 << len(edges(n))


def graphs(n):
    return range(graph_count(n))


def decode(n, mask):
    return tuple(e for i, e in enumerate(edges(n)) if mask & (1 << i))


class Stats(NamedTuple):
    edges: int
    degrees: tuple
    degree_sum: int
    degree_sequence: tuple
    isolates: int
    wedges: int
    triangles: int
    components: int
    connected: bool


@lru_cache(maxsize=35000)
def stats(n, mask):
    present = decode(n, mask)
    neighbors = [set() for _ in range(n)]
    for u, v in present:
        neighbors[u].add(v)
        neighbors[v].add(u)
    degrees = tuple(map(len, neighbors))
    triangles = sum(w > v for u, v in present for w in neighbors[u] & neighbors[v])
    unseen = set(range(n))
    components = 0
    while unseen:
        components += 1
        todo = [unseen.pop()]
        while todo:
            new = neighbors[todo.pop()] & unseen
            unseen.difference_update(new)
            todo.extend(new)
    return Stats(len(present), degrees, sum(degrees), tuple(sorted(degrees)),
                 degrees.count(0), sum(comb(d, 2) for d in degrees),
                 triangles, components, components == 1)


def swap_count(n):
    # Choose four vertices, one of three matchings to remove, one of two
    # others to insert. The four specified edge bits leave all others free.
    return 0 if n < 4 else 6 * comb(n, 4) * (graph_count(n) >> 4)


def swaps(n):
    """Every directed legal two-edge switch exactly once."""
    bits = {e: 1 << i for i, e in enumerate(edges(n))}
    for a, b, c, d in combinations(range(n), 4):
        pairs = (bits[a,b] | bits[c,d], bits[a,c] | bits[b,d], bits[a,d] | bits[b,c])
        for remove in pairs:
            for insert in pairs:
                if remove == insert:
                    continue
                free = (graph_count(n)-1) ^ (remove | insert)
                rest = free
                while True:
                    yield rest | remove, rest | insert
                    if rest == 0:
                        break
                    rest = (rest-1) & free


class GraphDecider:
    def check(self, claim, domain):
        count = 0
        for count, case in enumerate(domain, 1):
            witness = claim(case)
            if witness is not None:
                return False, witness, count
        return True, None, count


DECIDER = GraphDecider()
