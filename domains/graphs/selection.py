"""Select a short derivation from executable graph identities, without a target."""
from collections import Counter
from dataclasses import dataclass
from itertools import permutations
from typing import Callable, Optional

from .recurrence import SWITCH, aggregate, edge_terms, partition


def edge_expansion(old, new):
    terms = edge_terms(old, new)
    return terms, len(terms)


def vertex_expansion(old, new):
    """Apply C(F) = C(F-v) + z C(F[N(v)]) until only exterior vertices remain."""
    vertices, free = partition(old, new)

    def expand(edges, order, root=0):
        if not order:
            yield root
            return
        v, *rest = order
        yield from expand(edges, rest, root)
        neighbors = [u for u in rest if tuple(sorted((u, v))) in edges]
        yield from expand(edges, neighbors, root | (1 << v))

    # Stop paired deletions as soon as the residual graphs agree.
    def difference(before, after, order):
        while before != after:
            v, *order = order
            for sign, edges in ((-1, before), (1, after)):
                neighbors = [u for u in order if tuple(sorted((u, v))) in edges]
                for root in expand(edges, neighbors, 1 << v):
                    yield sign, root
            before = {e for e in before if v not in e}
            after = {e for e in after if v not in e}

    common = None
    worst = 0
    for config in range(1 << len(free)):
        fixed = {e for i, e in enumerate(sorted(free)) if config >> i & 1}
        raw = min((list(difference(old | fixed, new | fixed, order))
                   for order in permutations(vertices)), key=len)
        worst = max(worst, len(raw))
        coeffs = Counter()
        for sign, mask in raw:
            coeffs[mask] += sign
        terms = sorted((v, m) for m, v in coeffs.items() if v)
        if common is not None and terms != common:
            raise ValueError('remaining terms depend on optional edges')
        common = terms
    return common, worst


def separate_bounds(old, new):
    """Union bound on changed-edge events. Check equality by contact masks."""
    vertices, free = partition(old, new)
    terms = []
    for sign, edges in ((-1, old), (1, new)):
        for u, v in edges:
            if any({tuple(sorted((u, w))), tuple(sorted((v, w)))} <= edges | free
                   for w in vertices if w not in (u, v)):
                raise ValueError('changed edge can occur with a third terminal')
            terms.append((sign, (1 << u) | (1 << v)))
    cap = max(len(old), len(new))
    if aggregate(terms, len(vertices))['radius'] < cap:
        raise ValueError(f'unsigned bound {cap} has no saturating contact')
    return terms, len(terms)


@dataclass(frozen=True)
class Rule:
    name: str
    statistic: str
    expand: Optional[Callable] = None
    fixed_k: Optional[int] = None


EDGE = Rule('SingleEdgeCliqueRecurrence', 'cliques', edge_expansion)
VERTEX = Rule('VertexCliqueRecurrence', 'cliques', vertex_expansion)
LIBRARY = (
    Rule('TriangleCommonNeighbors', 'cliques', fixed_k=3),
    VERTEX,
    Rule('SeparateGainLossBounds', 'cliques', separate_bounds),
    Rule('IndependentSetDeletion', 'independent sets'),
    EDGE,
)


def select(old, new, library=LIBRARY):
    """Goal: sharp two-sided clique change for variable k. Fail closed on ties."""
    old, new = set(old), set(new)
    vertices, _ = partition(old, new)
    trace, candidates = {}, []
    for rule in library:
        if rule.name in trace:
            raise ValueError('duplicate theorem identifier')
        if rule.statistic != 'cliques' or rule.fixed_k is not None or rule.expand is None:
            trace[rule.name] = f'incompatible scope: {rule.statistic}, k={rule.fixed_k}'
            continue
        try:
            terms, cost = rule.expand(old, new)
            proof = aggregate(sorted(terms), len(vertices))
        except ValueError as error:
            trace[rule.name] = str(error)
            continue
        trace[rule.name] = f'sharp, worst-case raw terms = {cost}'
        candidates.append((cost, rule.name, proof))
    if not candidates:
        return None, None, trace
    best = min(cost for cost, _, _ in candidates)
    winners = [(name, proof) for cost, name, proof in candidates if cost == best]
    if len(winners) != 1 or any(p != winners[0][1] for _, _, p in candidates):
        return None, None, trace
    name, proof = winners[0]
    return name, proof, trace


if __name__ == '__main__':
    print(select(*SWITCH))
