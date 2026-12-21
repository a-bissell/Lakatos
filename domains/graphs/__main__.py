"""Replay the graph conformance ledger with python -m domains.graphs."""
import sys
from dataclasses import replace
from itertools import combinations

from lakatos.engine import EngineCandidate, run_engine
from lakatos.oracle import SuppressedLog
from lakatos.protocols import (Decider, check_conjecture_spec, check_parametric,
                               check_plugs, sampled, test_scope)
from .discovery import BASIS, counts, fit, instance, invariants, swap_instance
from .experiments import OPTIONS, discover, distinguish, repair, rewire_test
from .space import DECIDER, MAX_N, Stats, graphs, stats, swap_count, swaps


def independent_checks():
    # Rebuild the labeled edge sets via bit shifts and use transitive
    # closure rather than the discovery module's component traversal.
    for n in range(MAX_N+1):
        pairs = tuple(combinations(range(n), 2))
        all_edges = []
        for mask in graphs(n):
            present = frozenset(e for i, e in enumerate(pairs) if (mask >> i) & 1)
            all_edges.append(present)
            s = stats(n, mask)
            degree = tuple(sum(i in e for e in present) for i in range(n))
            assert s.degrees == degree and s.edges == len(present)
            assert s.degree_sum == sum(degree)
            assert s.degree_sequence == tuple(sorted(degree))
            assert s.isolates == degree.count(0)
            triangles = wedges = 0
            for i, j, k in combinations(range(n), 3):
                size = sum(e in present for e in ((i,j), (j,k), (i,k)))
                triangles += size == 3
                wedges += (0, 0, 1, 3)[size]
            assert (triangles, wedges) == (s.triangles, s.wedges)
            reach = [1 << i for i in range(n)]
            for i, j in present:
                reach[i] |= 1 << j
                reach[j] |= 1 << i
            for i in range(n):
                for j in range(n):
                    if reach[j] & (1 << i):
                        reach[j] |= reach[i]
            assert s.components == len(set(reach))
            assert s.connected == (s.components == 1)
        assert len(set(all_edges)) == 2**len(pairs)
        seen = set()
        for g, h in swaps(n):
            assert (g, h) not in seen
            seen.add((g, h))
            removed = all_edges[g] - all_edges[h]
            added = all_edges[h] - all_edges[g]
            endpoints = set().union(*removed)
            assert len(removed) == len(added) == 2
            assert len(endpoints) == 4 and endpoints == set().union(*added)
        assert len(seen) == swap_count(n) == (0, 0, 0, 0, 24, 1920, 184320)[n]
        assert all((h, g) in seen for g, h in seen)
        print(f'n={n}  graphs={len(all_edges)}  directed switches={len(seen)}')


def oracle_checks(model, survivors):
    from .known import View, classify
    check_plugs(classify, fit, instance)
    law = View('degree_sum', 'degree_sum', 'count', model.coeffs)
    views = [law] + [View(f'switch {f}', f, 'switch') for f in Stats._fields]
    candidates = [EngineCandidate(v.name, 'post-fit audit', oracle_view=lambda v=v: v)
                  for v in views]
    report = run_engine(candidates, classify=classify, verbose=False)
    for row, view in zip(report['rows'], views):
        expected = view == law or view.field in survivors
        assert row['disposition'] == ('SUPPRESSED' if expected else 'ROUTED')
    assert report['drift']['by_family'] == {'Handshaking': 1, 'DegreePreservation': 6}
    log = SuppressedLog()
    assert classify(replace(law, sample_scope='partial'), log)['verdict'] == 'ABSTAIN'
    assert classify(replace(law, coeffs=(0,)*len(BASIS.names)), log)['verdict'] == 'NOT_MATCHED'
    assert log.summary()['needs_review'] == 1
    print('Known-result audit', report['drift']['by_family'], 'partial evidence ABSTAIN')


def main():
    if not __debug__:
        raise RuntimeError('Acceptance checks require assertions')
    assert isinstance(DECIDER, Decider)
    check_parametric(counts('degree_sum').parametric)
    for candidate in invariants():
        check_conjecture_spec(candidate.conjecture_spec)
        assert test_scope(candidate.conjecture_spec['instance']) == 'exhaustive'
    report = discover()
    assert not report['skipped']
    first, repaired, triangles, wedges, *switches = report['rows']
    model = first['model']
    assert model.n_points == 12 and first['repairs'] == 0
    assert {k: v for k, v in zip(BASIS.names, model.coeffs) if v} == {'edges': 2}
    assert repaired['repairs'] == 1 and repaired['model'].coeffs == model.coeffs
    assert all(row['disposition'] == 'UNSTRUCTURED' for row in (triangles, wedges))
    print('Blind fit', BASIS.names, tuple(map(str, model.coeffs)), 'training graphs', model.n_points)
    print('Empty-graph training repaired in one revision. Triangle and wedge fits refused.')
    survivors = {r['name'] for r in switches if r['disposition'] == 'SURVIVOR'}
    assert survivors == {'edges', 'degrees', 'degree_sum', 'degree_sequence', 'isolates', 'wedges'}
    for r in [first, repaired, *switches]:
        if r['disposition'] == 'SURVIVOR':
            assert r['status'] == 'ROBUST_CONJECTURE' and r['scope'] == 'exhaustive'
        else:
            assert r['disposition'] == 'REFUTED'
            test = swap_instance(r['name'])
            assert test(4)[0] and not test(5)[0]
            print(r['name'], r['detail'])
    print('Switch survivors', sorted(survivors))
    print('Discovery engine cases', report['cases'])
    oracle_checks(model, survivors)
    # A real sampled check must not receive the exhaustive verdict.
    probe = next(invariants())

    @sampled
    def one_switch(n):
        g, h = next(swaps(n))
        return stats(n, g).edges == stats(n, h).edges, None, 1

    probe.conjecture_spec['instance'] = one_switch
    assert run_engine([probe], verbose=False)['rows'][0]['status'] == 'ROBUST_SAMPLED'
    decision = distinguish(model)
    assert (decision['design'], decision['edges'], decision['observed']) == (2, ((0,1),), 2)
    assert decision['predictions'] == {'initial': 0, 'trained': 2}
    print('Selector', decision['edges'], 'observed degree sum', decision['observed'])
    stages = repair()
    assert [s['run']['stop'] for s in stages] == ['OUTSIDE_VOCABULARY', 'SURVIVED']
    chosen = stages[-1]['run']['selected']
    assert chosen == [2, 3]
    for n in (5, 6):
        test = rewire_test(n)
        assert [i for i in range(len(OPTIONS)) if test(i)[0]] == chosen
    print('Rewiring repair', [OPTIONS[i] for i in chosen], 'retested through n=6')
    independent_checks()
    assert not {'deck_sim', 'domains.cards', 'novelty_oracle'}.intersection(sys.modules)
    print('GRAPH DOMAIN PASS')


if __name__ == '__main__':
    main()
