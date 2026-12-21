"""Search for a sharp clique-change certificate from a local edge edit.

This generator uses only Python's standard library. It has no access to
the verifier, conjecture, training data or earlier extremal examples.
"""
from itertools import combinations, product


def subsets(mask):
    s = mask
    while True:
        yield s
        if not s:
            break
        s = (s-1) & mask


def count_profile(edges, contact, size):
    # Coefficients of the clique polynomial of the eligible edited vertices.
    counts = [0]*(size+1)
    forbidden = [(1 << i) | (1 << j) for i,j in combinations(range(size), 2)
                 if (i,j) not in edges]
    for s in subsets(contact):
        if not any(s & pair == pair for pair in forbidden):
            counts[bin(s).count('1')] += 1
    return counts


def multilinear(values, size):
    # Boolean lattice inversion; do not assume which monomials survive.
    coeffs = values[:]
    for i in range(size):
        bit = 1 << i
        for mask in range(1 << size):
            if mask & bit:
                coeffs[mask] -= coeffs[mask ^ bit]
    return {m: v for m,v in enumerate(coeffs) if v}


def factors(coeffs, size, degree):
    """Find a disjoint-support product of signed linear forms."""
    vectors = []
    for row in product((0, 1, -1), repeat=size):
        terms = {1 << i: c for i,c in enumerate(row) if c}
        if terms:
            vectors.append((row, terms, sum(terms)))
    for candidate in combinations(vectors, degree):
        used, poly = 0, {0: 1}
        for _, terms, support in candidate:
            if used & support:
                break
            used |= support
            poly = {p | t: a*b for p,a in poly.items() for t,b in terms.items()}
        else:
            if poly == coeffs:
                return [list(row) for row, _, _ in candidate]
    raise ValueError('No signed product in this grammar')


def synthesize(removed, inserted):
    vertices = sorted({x for e in removed | inserted for x in e})
    size = len(vertices)
    if vertices != list(range(size)) or not 2 <= size <= 5:
        raise ValueError('Use contiguous labels on 2..5 edited vertices')
    possible = set(combinations(vertices, 2))
    if removed & inserted or not (removed | inserted) <= possible:
        raise ValueError('Require disjoint, canonical edges')
    free = sorted(possible - removed - inserted)
    branches, ranks, radius = [], set(), 0
    for config in range(1 << len(free)):
        common = {e for i,e in enumerate(free) if config >> i & 1}
        table = []
        for mask in range(1 << size):
            before = count_profile(removed | common, mask, size)
            after = count_profile(inserted | common, mask, size)
            table.append([b-a for a,b in zip(before, after)])
        terms = []
        for rank, values in enumerate(zip(*table)):
            poly = multilinear(list(values), size)
            if not poly:
                continue
            ranks.add(rank)
            radius = max(radius, max(map(abs, values)))
            terms.append((rank, poly, list(values)))
        branches.append((config, terms))
    if len(ranks) != 1 or any(len(terms) != 1 for _, terms in branches):
        raise ValueError('Need one common active rank')
    rank, = ranks
    evidence = []
    for config, terms in branches:
        _, poly, local = terms[0]
        evidence.append(dict(config=config, factors=factors(poly, size, rank), local=local))

    # For each sign search the possible uniform extensions. With one outside
    # vertex the outside subset is complete even for the edgeless template.
    witnesses = {}
    for branch, complete, mask in product(evidence, (False, True), range(1 << size)):
        value = branch['local'][mask]
        scores = [value, value if complete else 0]
        if abs(value) == radius and len(set(scores)) == 1:
            witnesses.setdefault(str(value), dict(config=branch['config'],
                                                  complete=complete, contact=mask))
    if len(witnesses) != 2:
        raise ValueError('No simultaneous sharp constructions')
    return dict(support=size, rank=rank, radius=radius, min_k=rank+1,
                branches=evidence, witnesses=witnesses,
                upper_weights=[radius-v for v in range(-radius, radius+1)],
                lower_weights=[radius+v for v in range(-radius, radius+1)])
