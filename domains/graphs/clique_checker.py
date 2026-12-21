"""Independent checker for a signed clique-change certificate.

Trusted combinatorial rules: partition by the outside subset, count r-subsets
by the binomial coefficient, and sum a pointwise inequality. See PROOF_clique.md.
No imports from the proof search, empirical model fitter or graph simulator.
"""
from itertools import combinations, permutations
from math import prod

import sympy as sp

from lakatos.proof_kernel import Ctx, zero

OLD = {(0, 1), (2, 3)}
NEW = {(0, 2), (1, 3)}
VERTICES = sorted(set().union(*(OLD | NEW)))
FREE = sorted(set(combinations(VERTICES, 2)) - OLD - NEW)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def check_labels():
    def relabel(edges, p):
        return frozenset(tuple(sorted((p[a], p[b]))) for a, b in edges)
    matchings = [frozenset((e, f)) for e,f in combinations(combinations(VERTICES, 2), 2)
                 if set(e).isdisjoint(f)]
    orbit = {(relabel(OLD, p), relabel(NEW, p)) for p in permutations(VERTICES)}
    require(orbit == set(permutations(matchings, 2)), 'uncovered switch orientation')


def clique_polynomial(edges, variables, z):
    # A vertex contributes z and the condition that it touches the entire
    # chosen outside subset. This enumerates all terminal intersections.
    result = 0
    for r in range(len(VERTICES)+1):
        for subset in combinations(VERTICES, r):
            if set(combinations(subset, 2)) <= edges:
                result += z**r * prod(variables[i] for i in subset)
    return result


def verify(cert, target):
    if not __debug__:
        raise RuntimeError('The repository proof kernel requires assertions')
    check_labels()
    t, r, radius = cert['support'], cert['rank'], cert['radius']
    require(all(type(v) is int for v in (t, r, radius, cert['min_k'])), 'integer indices')
    require(t == len(VERTICES) and 0 <= r <= t, 'bad partition size')
    require(radius == 1 and r < 3 and cert['min_k'] == 3, 'wrong target domain or factor')
    # The coefficient of z^k in z^r (1+z)^(N-t) is the target bound.
    require(target == ['choose', ['-', 'N', t], ['-', 'k', r]], 'frozen expression mismatch')
    z = sp.Symbol('z')
    x = sp.symbols(f'x0:{t}')
    configs = list(range(1 << len(FREE)))
    require([b['config'] for b in cert['branches']] == configs, 'incomplete branch cover')
    tables = {}
    for branch in cert['branches']:
        index = branch['config']
        common = {e for j,e in enumerate(FREE) if index & (1 << j)}
        delta = (clique_polynomial(NEW | common, x, z)
                 - clique_polynomial(OLD | common, x, z))
        forms = branch['factors']
        require(len(forms) == r and all(len(row) == t for row in forms), 'factor dimensions')
        require(all(type(c) is int and abs(c) <= 1 for row in forms for c in row),
                'invalid linear form')
        factor = prod(sum(c*v for c,v in zip(row, x)) for row in forms)
        zero(delta - z**r * factor, 'local polynomial factorization')
        # Independently regenerate every truth table from the checked algebra.
        values = [int(factor.subs({x[j]: (mask >> j) & 1 for j in VERTICES}))
                  for mask in range(1 << t)]
        require(values == branch['local'], 'corrupted local contribution')
        require(all(-radius <= v <= radius for v in values), 'excess local change')
        tables[index] = values

    # Histogram over ALL outside subsets of size k-r. Noncliques fall into
    # the zero bin. Its total is the count of these subsets, including when
    # the index set is empty. No independence between bins is assumed.
    bins = list(range(-radius, radius+1))
    h = sp.symbols(f'h0:{len(bins)}')
    names = [str(v) for v in h]
    ctx = Ctx(**dict(zip(names, h)))
    capacity = radius*sum(h)
    signed = sum(v*count for v,count in zip(bins, h))
    for sign, name in ((1, 'upper_weights'), (-1, 'lower_weights')):
        weights = cert[name]
        require(len(weights) == len(h) and all(type(v) is int for v in weights), 'bad weights')
        ctx.nonneg(capacity - sign*signed, lam=list(zip(names, weights)), what=name)

    # Every selected outside subset is nonempty for the stated k range.
    # Uniform adjacency gives precisely the certified mask for all of them.
    require(set(cert['witnesses']) == {'-1', '1'}, 'need both signed extrema')
    for sign, witness in cert['witnesses'].items():
        m, i = witness['contact'], witness['config']
        require(type(m) is int and 0 <= m < 1 << t, 'invalid contact mask')
        require(i in tables and witness['complete'] is True, 'invalid uniform construction')
        require(tables[i][m] == int(sign)*radius, 'construction does not saturate')
        # All mass concentrated on one bin must saturate the signed bound.
        mass = sp.Symbol('mass')
        substitution = {v: mass if value == int(sign)*radius else 0 for v,value in zip(h, bins)}
        zero((capacity - int(sign)*signed).subs(substitution), 'attainment')
    return len(tables), sum(map(len, tables.values()))
