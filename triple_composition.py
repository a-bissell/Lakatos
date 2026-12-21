"""Composition experiment, minimality controls and direct graph validation."""
from copy import deepcopy
from itertools import combinations

from domains.graphs.composition import ANCHOR, INCIDENCES, discover, goal, library
from lakatos.composition import compose


def compact_control(target):
    # Pre-combine each counting identity with its conservation law, so the
    # need for composition cannot be an artifact of auxiliary coordinates.
    rows = library()
    compact = {name: rows[name][:4] for name in (*INCIDENCES, ANCHOR)}
    demand = goal(1)[:4]
    solution = compose(demand, compact)
    assert solution == {k: v for k, v in target['weights'].items() if k in compact}
    assert len(solution) == 3
    for pair in combinations(compact, 2):
        assert compose(demand, {k: compact[k] for k in pair}) is None
    renamed = {str(i): row for i, row in enumerate(compact.values())}
    assert compose(demand, renamed) == {
        str(i): solution[k] for i, k in enumerate(compact) if k in solution}
    print('Compact library requires three premises, all six pairs fail')


def ground(proofs):
    from domains.graphs.space import edges, graphs, swaps, swap_count

    total = 0
    for n in range(4, 7):
        masks = [sum(1 << edges(n).index(pair) for pair in combinations(triple, 2))
                 for triple in combinations(range(n), 3)]
        profiles = []
        for graph in graphs(n):
            counts = [0]*4
            for triple in masks:
                counts[(graph & triple).bit_count()] += 1
            profiles.append(counts)
        seen = [set() for _ in proofs]
        count = 0
        for before, after in swaps(n):
            delta = [b-a for a, b in zip(profiles[before], profiles[after])]
            for j, proof in enumerate(proofs):
                assert delta[j] == proof['weights']['TriangleExtrema'] * delta[3]
                seen[j].add(delta[j])
            count += 1
        assert count == swap_count(n)
        for values, proof in zip(seen, proofs):
            bound = proof['multiplier']*(n-proof['offset'])
            assert (min(values), max(values)) == (-bound, bound)
        total += count
    print(total, 'directed switches on 4..6 vertices, signed extrema and identities PASS')


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    proofs = [discover(j) for j in range(4)]
    for j, proof in enumerate(proofs):
        print(j, proof['weights'], proof['multiplier'], '*(N -', proof['offset'], ')')

    from domains.graphs.composition_checker import verify
    from domains.graphs.known import TripleSwitchBound, classify
    from lakatos.oracle import SuppressedLog

    for j, proof in enumerate(proofs):
        verify(j, proof)
    target = proofs[1]
    compact_control(target)
    names = set(library())
    assert len(target['weights']) == 5
    assert discover(1, reversed(sorted(names))) == target
    for name in names:
        assert discover(1, [name]) is None
        reduced = discover(1, names - {name})
        if name in target['weights']:
            assert reduced is None
        else:
            assert reduced == target
    print('Singletons, premise removals and reversed order PASS')
    for mutate in (lambda p: p['weights'].pop('DegreesPreserved'),
                   lambda p: p['weights'].update(WedgeIncidence=1, DegreesPreserved=1),
                   lambda p: p.update(multiplier=4),
                   lambda p: p.update(offset=3),
                   lambda p: p['contacts'].update({1: p['contacts'][-1]}),
                   lambda p: p['clique']['local'].__setitem__(3, 0)):
        bad = deepcopy(target)
        mutate(bad)
        try:
            verify(1, bad)
        except (AssertionError, ValueError):
            continue
        raise AssertionError('accepted a mutated proof')
    print('Rejected six proof mutations')
    log = SuppressedLog()
    assert classify(TripleSwitchBound(1, 3, 4), log)['verdict'] == 'MATCHED'
    assert classify(TripleSwitchBound(1, 2, 4), log)['verdict'] == 'NOT_MATCHED'
    assert classify(TripleSwitchBound(1, 3, 4, 'partial'), log)['verdict'] == 'ABSTAIN'
    assert all(name in log.entries[0]['witness'] for name in target['weights'])
    ground(proofs)
    print('TRIPLE COMPOSITION PASS')


if __name__ == '__main__':
    main()
