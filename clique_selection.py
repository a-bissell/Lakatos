"""Run theorem selection before opening any frozen result."""
import json
from dataclasses import replace
from itertools import permutations
from pathlib import Path

from domains.graphs.selection import EDGE, LIBRARY, SWITCH, VERTEX, select


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    result = select(*SWITCH)
    winner, proof, trace = result
    for name, reason in trace.items():
        print(name, reason)
    print('Selected', winner, proof['expression'], proof['witnesses'])
    assert winner == EDGE.name
    orders = 0
    for order in permutations(LIBRARY):
        assert select(*SWITCH, library=order) == result
        orders += 1
    renamed = [replace(rule, name=str(i)) for i, rule in enumerate(LIBRARY)]
    assert select(*SWITCH, library=renamed)[:2] == (str(LIBRARY.index(EDGE)), proof)
    fallback = [rule for rule in LIBRARY if rule != EDGE]
    unsupported = [rule for rule in fallback if rule != VERTEX]
    tied = LIBRARY + (replace(EDGE, name='EquivalentRule'),)
    assert select(*SWITCH, library=fallback)[:2] == (VERTEX.name, proof)
    for library in (unsupported, tied, ()):
        assert select(*SWITCH, library=library)[:2] == (None, None)
    # For a one-edge relocation the union bound itself becomes sharp.
    relocation = ({(0, 1)}, {(0, 2)})
    assert select(*relocation)[:2] == (None, None)
    other, shift, _ = select(*relocation, library=fallback)
    assert other == 'SeparateGainLossBounds'
    assert shift['expression'] == ['choose', ['-', 'N', 3], ['-', 'k', 2]]
    print('One-edge relocation tied. Without edge recurrence selected', other)
    print(orders, 'orders, renamed rules, fallback, removal and tie controls PASS')

    from domains.graphs.known import CliqueSwitchBound, classify, clique_corollary
    from lakatos.oracle import SuppressedLog

    path = Path(__file__).parent / 'experiments' / 'clique-model.json'
    target, = json.loads(path.read_text(encoding='utf8'))['full']['shortest']
    assert proof['expression'] == target
    claim = CliqueSwitchBound(target, 4, 3)
    log = SuppressedLog()
    hit = classify(claim, log)
    assert hit['verdict'] == 'MATCHED' and hit['family'] == winner
    assert all(name in log.entries[0]['witness'] for name in trace)
    alternative = clique_corollary(claim, fallback)
    assert alternative['confidence'] == 'exact' and alternative['family'] == VERTEX.name
    for library in (unsupported, tied, ()):
        assert clique_corollary(claim, library)['confidence'] == 'abstain'
    print('Frozen comparison and both independent certificate checks PASS')
    print('CLIQUE SELECTION PASS')


if __name__ == '__main__':
    main()
