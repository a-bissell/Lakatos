"""Replay the weighted proof directly on local patterns, without solving."""
from itertools import combinations

from .clique_checker import NEW, OLD, VERTICES, require
from .known import check_derivation


def degrees(vertices, edges):
    return [sum(v in e for e in edges) for v in vertices]


def verify(j, proof):
    require(type(j) is int and j in range(4), 'invalid triple statistic')
    clique = proof['clique']
    check_derivation(clique)
    require(clique['rank'] == 2 and clique['min_k'] <= 3, 'triangle specialization')
    require(len(OLD) == len(NEW), 'edge count changed')
    require(degrees(VERTICES, OLD) == degrees(VERTICES, NEW), 'degree change')

    weights = proof['weights']
    identities = ('TriplePartition', 'EdgeIncidence', 'WedgeIncidence')
    invariants = ('OrderPreserved', 'EdgeCountPreserved', 'DegreesPreserved')
    require(set(weights) <= set(identities + invariants + ('TriangleExtrema',)),
            'unknown premise')
    require(all(type(v) is int and v for v in weights.values()), 'invalid weight')
    # Auxiliary totals must disappear. Each is fixed because it equals
    # choose(N,3), (N-2)|E| or sum_v choose(deg(v),2), respectively.
    for identity, invariant in zip(identities, invariants):
        require(weights.get(identity, 0) == weights.get(invariant, 0), 'unpaid incidence')
    scale = weights.get('TriangleExtrema', 0)
    require(scale != 0, 'missing signed bound')
    pairs = list(combinations(range(3), 2))
    for mask in range(8):
        edges = [e for i, e in enumerate(pairs) if mask & (1 << i)]
        counts = (1, len(edges), degrees(range(3), edges).count(2))
        value = sum(weights.get(key, 0)*n for key, n in zip(identities, counts))
        value += scale * (len(edges) == 3)
        require(value == int(len(edges) == j), 'local identity failed')
    require(proof['multiplier'] == abs(scale)*clique['radius']
            and proof['offset'] == clique['support'], 'incorrect sharp bound')
    for sign in (-1, 1):
        contact = proof['contacts'][sign]
        require(type(contact) is int and 0 <= contact < 1 << len(VERTICES)
                and clique['local'][contact] * scale == sign * proof['multiplier'],
                'wrong signed construction')
