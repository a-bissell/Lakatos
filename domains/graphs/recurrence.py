"""Derive sharp clique changes by telescoping single-edge deletions.

Inputs are the edit alone. No training data, target or prior certificate.
"""
from itertools import combinations, permutations


def deletion_path(edges, free, vertices):
    """Find a path whose common neighborhoods are entirely external.

    Retain every optional terminal edge. Absence of a common neighbor
    in this supergraph implies absence for every optional-edge assignment.
    """
    for order in permutations(sorted(edges)):
        present = free | edges
        for u, v in order:
            def neighbors(i):
                return {j for j in vertices if tuple(sorted((i, j))) in present}

            if neighbors(u) & neighbors(v):
                break
            present.remove((u, v))
        else:
            return order
    raise ValueError('recurrence leaves internal common neighbors')


def partition(removed, inserted):
    removed, inserted = set(removed), set(inserted)
    vertices = sorted({v for e in removed | inserted for v in e})
    size = len(vertices)
    possible = set(combinations(vertices, 2))
    if (not 2 <= size <= 5 or vertices != list(range(size))
            or removed & inserted or not (removed | inserted) <= possible):
        raise ValueError('require disjoint canonical edges on 2..5 contiguous labels')
    return vertices, possible - removed - inserted


def edge_terms(removed, inserted):
    vertices, free = partition(removed, inserted)
    # Both endpoints telescope to the same graph. For each deleted uv,
    # c_k(F) - c_k(F-uv) = c_{k-|uv|}(F[N(u) intersect N(v)]).
    terms = []
    for sign, edges in ((-1, removed), (1, inserted)):
        for edge in deletion_path(edges, free, vertices):
            terms.append((sign, sum(1 << i for i in edge)))
    return terms


def aggregate(terms, size):
    ranks = {mask.bit_count() for _, mask in terms}
    if len(ranks) != 1:
        raise ValueError('need a single surviving rank')
    rank, = ranks
    # For a fixed external clique U, contact records all terminals joined
    # to every vertex in U. A recurrence term counts U iff both bits occur.
    local = [sum(sign for sign, pair in terms if contact & pair == pair)
             for contact in range(1 << size)]
    radius = max(map(abs, local))
    if not radius or min(local) != -radius or max(local) != radius:
        raise ValueError('no two-sided sharp construction')
    # Make the exterior complete, repeating one attachment on each vertex.
    # Nonempty U then always has this contact, regardless of its size.
    witnesses = {str(v): dict(config=0, complete=True, contact=local.index(v))
                 for v in (-radius, radius)}
    expr = ['choose', ['-', 'N', size], ['-', 'k', rank]]
    if radius != 1:
        expr = ['*', radius, expr]
    return dict(terms=terms, local=local, support=size, rank=rank,
                min_k=rank+1, radius=radius, witnesses=witnesses, expression=expr)


def derive(removed, inserted):
    """Return a signed counting proof, or reject unsupported edits."""
    vertices, _ = partition(removed, inserted)
    return aggregate(edge_terms(removed, inserted), len(vertices))


SWITCH = (frozenset({(0, 1), (2, 3)}), frozenset({(0, 2), (1, 3)}))


if __name__ == '__main__':
    print(derive(*SWITCH))
