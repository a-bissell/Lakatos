"""Graph experiments using shared candidate, fitting and repair interfaces."""
from itertools import combinations

from lakatos.engine import run_engine
from lakatos.protocols import exhaustive
from lakatos.repair import expand_domain
from lakatos.selection import select_experiment

from .discovery import counts, fit, instance, invariants, query_for
from .space import MAX_N, decode, edges, graphs, stats


def discover():
    candidates = [counts('degree_sum'), counts('degree_sum', (0, 1)),
                  counts('triangles'), counts('wedges'), *invariants()]
    candidates[1].name = 'degree_sum from empty training graphs'
    return run_engine(candidates, fit=fit, make_instance_test=instance, verbose=False)


def distinguish(trained):
    query = query_for('degree_sum')
    initial = fit(query, [(0,), (1,)])
    decision = select_experiment(
        {'initial': initial, 'trained': trained}, range(MAX_N+1), lambda n: n,
        lambda model, n: (model, n), graphs,
        lambda expr, mask: expr[0].predict(dict(vertices=expr[1],
                                                 edges=len(decode(expr[1], mask)))))
    n, mask = decision['design'], decision['choice']
    decision.update(edges=decode(n, mask), observed=query(n, mask)[1])
    return decision


# Fix the removed matching by relabeling. Try any two of the four cross edges.
REMOVED = ((0, 1), (2, 3))
OPTIONS = tuple(combinations([(0, 2), (0, 3), (1, 2), (1, 3)], 2))


def rewire_test(n):
    bits = {e: 1 << i for i, e in enumerate(edges(n))}
    remove = sum(bits[e] for e in REMOVED)

    @exhaustive
    def test(i):
        insert = sum(bits[e] for e in OPTIONS[i])
        cases = 0
        for g in graphs(n):
            if g & remove != remove or g & insert:
                continue
            cases += 1
            h = g ^ remove ^ insert
            if stats(n, g).degrees != stats(n, h).degrees:
                return False, dict(before=decode(n, g), after=decode(n, h)), cases
        return True, None, cases
    return test


def repair():
    universe = frozenset(range(len(OPTIONS)))
    space = {universe: []}
    space.update({frozenset([i]): [i] for i in universe})

    def expand():
        for size in range(2, len(OPTIONS)):
            for ids in combinations(sorted(universe), size):
                yield frozenset(ids), ids

    return expand_domain('rewiring preserves labeled degrees', rewire_test(4), space, expand)
