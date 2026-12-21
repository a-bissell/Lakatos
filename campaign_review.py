"""Independent Phase 5 checks, run only after the two frozen ledgers exist."""
import json
from itertools import combinations, permutations
from math import comb
from pathlib import Path

from domains.graphs.known import View, classify as graph_classify
from lakatos.oracle import SuppressedLog
from novelty_oracle import Candidate, classify as card_classify

ROOT = Path(__file__).parent / 'experiments'


def rows(name):
    data = json.loads((ROOT / f'campaign-{name}.json').read_text(encoding='utf8'))
    return {r['field']: r for r in data['rows']}


def card_review():
    data = rows('cards')
    log = SuppressedLog()
    for m in (2, 3, 4, 5):
        n = 3**m
        def count(ps):
            return sum((ps[0]//3**i) % 3 == (ps[1]//3**i) % 3 for i in range(m))
        for field, fn in [('agreement', count), ('agreement_parity', lambda ps: count(ps) % 2)]:
            view = Candidate(field, n, 'invariant', quantity=fn, arity=2, radix=3,
                             sample_scope='exhaustive')
            assert card_classify(view, log)['family'] == 'LibraryInvariant'
    print('Card controls', log.summary())
    peaks = {p['n']: p['peak'] for p in data['circular_gap']['points']}
    # Independent position arithmetic, including piles of non-power lengths.
    cases = 0
    for size in sorted(set(range(1, 31)) | {81}):
        n = 3*size
        maximum = 0
        for order in permutations(range(3)):
            dest = [(order.index(i % 3)+1)*size-1-i//3 for i in range(n)]
            for x, y in combinations(range(n), 2):
                old = min(y-x, n-y+x)
                gap = (dest[x]-dest[y]) % n
                maximum = max(maximum, abs(min(gap, n-gap)-old))
                cases += 1
        assert maximum == (0 if size == 1 else size)
        if n in peaks:
            assert peaks[n] == maximum
    print('Circular gap arithmetic checks', cases, 'pile lengths 1..30 and 81')


def graph_review():
    data = rows('graphs')
    log = SuppressedLog()
    for field in ('edges', 'wedges'):
        assert graph_classify(View(field, field, 'switch'), log)['family'] == 'DegreePreservation'
    print('Graph controls', log.summary())
    fields = ('triangles', 'independent_triples', 'cliques4', 'independent4')
    witnesses = {}
    for n in range(4, 8):
        edges = list(combinations(range(n), 2))
        # Use all masks in ordinary numeric order; test the required edge bits.
        def mask(es):
            return sum(1 << edges.index(e) for e in es)
        remove = mask([(0,1), (2,3)])
        insert = mask([(0,2), (1,3)])
        motifs = {k: [mask(combinations(vs, 2)) for vs in combinations(range(n), k)]
                  for k in (3, 4)}
        def measure(g):
            return tuple(sum((sub & g) == (sub if full else 0) for sub in motifs[k])
                         for k in (3, 4) for full in (True, False))
        incident = [mask(e for e in edges if i in e) for i in range(n)]
        first = {}
        maxima = [0]*4
        tested = 0
        for g in range(1 << len(edges)):
            if g & remove != remove or g & insert:
                continue
            h = g ^ remove ^ insert
            tested += 1
            delta = [abs(x-y) for x, y in zip(measure(g), measure(h))]
            degrees = tuple(bin(g & v).count('1') for v in incident)
            earlier, previous = first.setdefault(degrees, (g, delta))
            for i, name in enumerate(fields):
                maxima[i] = max(maxima[i], delta[i])
                if name not in witnesses and previous[i] != delta[i]:
                    witnesses[name] = dict(n=n, degrees=degrees, starts=(earlier,g),
                                           changes=(previous[i],delta[i]))
        assert tested == 2**(comb(n, 2)-4)
        assert maxima == [n-4, n-4, comb(n-4,2), comb(n-4,2)]
        assert maxima == [data[name]['points'][n-4]['peak'] for name in fields]
        print('Graph independent motif recount', n, tested, maxima)
    print('Degree-signature witnesses', witnesses)


def signature_limits():
    # These hypothetical transitions preserve the old signatures, but are
    # not legal single moves. They test what the signatures alone imply.
    def signature(x, y):
        return tuple(i for i in range(3) if x//3**i % 3 == y//3**i % 3)
    assert signature(8, 9) == signature(0, 13) == ()
    assert 13-1 > 27//3
    edges = list(combinations(range(12), 2))
    a = {(x,y) for x,y in edges if x//6 == y//6}
    b = {(x,y) for x,y in edges if x//6 != y//6 and y-x != 6}
    for graph in (a, b):
        assert all(sum(i in e for e in graph) == 5 for i in range(12))
    for k in (3, 4):
        def cliques(graph):
            return sum(set(combinations(v, 2)) <= graph for v in combinations(range(12), k))
        assert cliques(a)-cliques(b) > comb(8, k-2)
        print('Equal-degree non-switch control', k, cliques(a), cliques(b), 'bound', comb(8,k-2))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    card_review()
    graph_review()
    signature_limits()
    print('CAMPAIGN REVIEW PASS')
