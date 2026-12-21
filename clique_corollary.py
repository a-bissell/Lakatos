"""Blind recurrence derivation, frozen comparison and oracle controls."""
import json
from dataclasses import replace
from pathlib import Path

from domains.graphs.recurrence import SWITCH, derive


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    proof = derive(*SWITCH)
    print('Signed edge masks', proof['terms'])
    print('Contact contributions', proof['local'])
    print('Derived', proof['expression'], 'minimum k', proof['min_k'])
    print('Uniform extensions', proof['witnesses'])

    # Only now load the previous conjecture and the verification machinery.
    from domains.graphs.known import FAMILY, CliqueSwitchBound, check_derivation, classify
    from lakatos.oracle import SuppressedLog

    path = Path(__file__).parent / 'experiments' / 'clique-model.json'
    target, = json.loads(path.read_text(encoding='utf8'))['full']['shortest']
    assert target == proof['expression']
    claim = CliqueSwitchBound(target, 4, 3)
    log = SuppressedLog()
    hit = classify(claim, log)
    assert hit['verdict'] == 'MATCHED' and hit['family'] == FAMILY
    assert log.entries[0]['witness'] == hit['witness']
    print(hit['witness'])
    for other in (replace(claim, min_k=2), replace(claim, min_n=3),
                  replace(claim, expression=['*', 2, target]),
                  replace(claim, expression=['choose', target[1], ['-', 'k', 1]])):
        assert classify(other, log)['verdict'] == 'NOT_MATCHED'
    assert classify(replace(claim, sample_scope='partial'), log)['verdict'] == 'ABSTAIN'
    assert len(log.entries) == 2 and len(log.review_queue()) == 1

    # Change the move, keeping the same recurrence and aggregation rules.
    shift = derive({(0, 1)}, {(0, 2)})
    assert shift['expression'] == ['choose', ['-', 'N', 3], ['-', 'k', 2]]
    for edit in (({(0, 1)}, set()), ({(0, 1), (1, 2), (0, 2)}, {(0, 3)})):
        try:
            derive(*edit)
        except ValueError:
            continue
        raise AssertionError('unsupported edit accepted')

    for altered in (dict(proof, terms=proof['terms'][1:]),
                    dict(proof, terms=proof['terms'] + proof['terms'][:1]),
                    dict(proof, local=[0]*len(proof['local'])),
                    dict(proof, witnesses={})):
        try:
            check_derivation(altered)
        except (ValueError, AssertionError):
            continue
        raise AssertionError('corrupted derivation accepted')
    print('Scope, sampling, altered edit and corruption controls PASS')
    print('CLIQUE COROLLARY PASS')


if __name__ == '__main__':
    main()
