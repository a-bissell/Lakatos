"""Replay, challenge and ground the signed clique certificate."""
import json
from copy import deepcopy
from itertools import combinations
from math import comb
from pathlib import Path

from domains.graphs.clique_checker import verify

ROOT = Path(__file__).parent / 'experiments'


def tamper(cert, target):
    tests = [
        ('missing branch', lambda c: c['branches'].pop()),
        ('wrong factor', lambda c: c['branches'][0]['factors'][0].__setitem__(0, 1)),
        ('wrong table', lambda c: c['branches'][1]['local'].__setitem__(0, -1)),
        ('wrong rank', lambda c: c.update(rank=1)),
        ('wrong bound', lambda c: c.update(radius=0)),
        ('extend to edges', lambda c: c.update(min_k=2)),
        ('negative multiplier', lambda c: c['lower_weights'].__setitem__(0, -1)),
        ('invalid aggregate', lambda c: c['upper_weights'].__setitem__(0, 1)),
        ('missing sign', lambda c: c['witnesses'].pop('1')),
        ('wrong attachment', lambda c: c['witnesses']['1'].update(contact=0)),
        ('incomplete block', lambda c: c['witnesses']['-1'].update(complete=False)),
        ('wrong target', None),
    ]
    for name, change in tests:
        altered, goal = deepcopy(cert), deepcopy(target)
        if change is None:
            goal[1][-1] += 1
        else:
            change(altered)
        try:
            verify(altered, goal)
        except (ValueError, AssertionError):
            continue
        raise AssertionError(f'accepted bad certificate: {name}')
    print('Rejected', len(tests), 'mutants')


def ground(cert):
    from domains.graphs.space import edges, swaps
    tested = 0
    for sign, graph in cert['witnesses'].items():
        for n in range(4, 15):
            outside = range(4, n)
            base = set(combinations(outside, 2))
            base.update((i,j) for i in range(4) for j in outside if graph['contact'] >> i & 1)
            base.update(e for i,e in enumerate([(0,3), (1,2)]) if graph['config'] >> i & 1)
            g = base | {(0,1), (2,3)}
            h = base | {(0,2), (1,3)}
            if n <= 6:
                def encode(es):
                    return sum(1 << edges(n).index(e) for e in es)
                assert (encode(g), encode(h)) in swaps(n)
            for k in range(3, n+1):
                def count(es):
                    return sum(all(e in es for e in combinations(s, 2))
                               for s in combinations(range(n), k))
                expected = int(sign)*comb(n-cert['support'], k-cert['rank'])
                assert count(h) - count(g) == expected
                tested += 1
    print('Direct signed construction checks', tested, 'N=4..14, k=3..N')


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    cert = json.loads((ROOT / 'clique-certificate.json').read_text(encoding='utf8'))
    target, = json.loads((ROOT / 'clique-model.json').read_text(encoding='utf8'))['full']['shortest']
    branches, cases = verify(cert, target)
    print('Verified against frozen expression', target)
    print('Local polynomial identities', branches, 'contact masks checked', cases)
    print('Both signed aggregate bounds and both uniform extensions verified')
    tamper(cert, target)
    ground(cert)
    # Replay generation only after the saved artifact passes the checker.
    from clique_prover import generate
    from domains.graphs.proof_search import synthesize
    assert generate() == cert
    alternative = synthesize({(0,1)}, {(0,2)})
    assert alternative['support'] == 3 and alternative['rank'] == 2
    try:
        synthesize({(0,1)}, set())
    except ValueError:
        pass
    else:
        raise AssertionError('edge deletion cannot attain a positive change')
    print('Generator replay and edit controls PASS')
    print('CLIQUE CERTIFICATE PASS')


if __name__ == '__main__':
    main()
