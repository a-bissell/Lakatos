"""Tiny evaluator-only fixtures with no development generator dependencies."""
from itertools import combinations_with_replacement
import json

import pytest

from tools.transfer_scoring import score, validate_key


def _count(width, a, b):
    return dict(arity=0, width=width, predicate=['rel', ['var', a], ['var', b]])


SIZE, PAIRS, REVERSED, LOOPS = range(4)
PROGRAMS = [dict(arity=0, width=1, predicate=None), _count(2, 0, 1),
            _count(2, 1, 0), _count(1, 0, 0)]


def _row(atoms, pairs):
    first = atoms[0]
    action = {(first, first)}

    def state(edges):
        return dict(items=atoms, relation=[list(e) for e in sorted(edges)])

    return dict(before=state(pairs), after=state(pairs ^ action), action=[[first, first]])


def _key():
    atoms = list('bca')
    bits = tuple(combinations_with_replacement(atoms, 2))
    rows, values = [], []
    for mask in range(64):
        edges = {p for i, p in enumerate(bits) if mask & (1 << i)}
        rows.append(_row(atoms, edges | {(y, x) for x, y in edges}))
        count = sum(x != y for x, y in edges)
        values.append([count, count])
    target = dict(measurement=PROGRAMS[PAIRS], values=values)
    return dict(family='example', rows=rows, target=target)


def _ask(i, target, kind='conservation', **fields):
    return dict(dict(event='question', id=i, scope='sampled', status='supported',
                     question=dict(kind=kind, target=target)), **fields)


def _run(key, *events, reused=()):
    frozen = dict(measurements=PROGRAMS, events=list(events))
    return json.loads(json.dumps(score(frozen, key, reused=reused), allow_nan=False))


def test_coverage_ignores_order_but_rejects_repeated_states():
    key = _key()
    for endpoint in ('before', 'after'):
        key['rows'][1][endpoint]['items'] = list('abc')
        key['rows'][1][endpoint]['relation'].reverse()
    validate_key(key)
    key['rows'][-1] = _row(list('abc'), {('b', 'b')})
    with pytest.raises(ValueError, match='state'):
        validate_key(key)


@pytest.mark.parametrize('change', [
    lambda k: k['rows'].pop(),
    lambda k: k.update(seed=23),
    lambda k: k['rows'][0].update(label='expected'),
    lambda k: k['rows'][0].update(action=[]),
    lambda k: k['rows'].__setitem__(0, _row(list('bad'), set())),
    lambda k: k['rows'].__setitem__(0, _row(list('bca'), {('a', 'b')})),
    lambda k: k['rows'][0].update(action=[], after=k['rows'][0]['before']),
    lambda k: k['target']['values'].pop(),
    lambda k: k['target']['values'][0].__setitem__(0, False),
    lambda k: k['target']['values'][0].__setitem__(1, 1),
    lambda k: k['target'].update(values=[[3, 3]] * 64, measurement=PROGRAMS[SIZE]),
    lambda k: k['target'].update(measurement=dict(PROGRAMS[PAIRS], arity=1, width=1)),
    lambda k: k['target'].update(measurement=dict(PROGRAMS[PAIRS], width=15)),
    lambda k: k['target'].update(measurement=PROGRAMS[LOOPS]),
])
def test_incomplete_domains_and_infeasible_plants_are_rejected(change):
    key = _key()
    change(key)
    with pytest.raises(ValueError):
        validate_key(key)


def test_order_sensitive_plant_cannot_exploit_a_particular_carrier_listing():
    key = _key()
    # Toggle only the last atom's loop. Counting pairs with a loop at the
    # earlier endpoint is then conserved, but it depends on the listing.
    program = dict(PROGRAMS[PAIRS], predicate=['and', PROGRAMS[PAIRS]['predicate'],
                                              PROGRAMS[LOOPS]['predicate']])
    values = []
    for row in key['rows']:
        a, b, c = row['before']['items']
        edges = {tuple(p) for p in row['before']['relation']}
        row['action'] = [[c, c]]
        row['after']['relation'] = [list(e) for e in sorted(edges ^ {(c, c)})]
        count = sum((x, y) in edges and (x, x) in edges for x, y in ((a, b), (a, c), (b, c)))
        values.append([count, count])
    key['target'] = dict(measurement=program, values=values)
    with pytest.raises(ValueError, match='conserved scalar'):
        validate_key(key)


def test_only_questioned_programs_count_and_equivalence_is_behavioral():
    key = _key()
    missing = _run(key, _ask(1, SIZE))
    assert not missing['concept'] and not missing['recovered']
    assert missing['valid'] == missing['gain'] == 0
    assert missing['first'] is None
    abstained = _run(key, _ask(1, REVERSED, status='abstained'))
    assert abstained['concept'] and not abstained['recovered']
    result = _run(key, _ask(1, SIZE), _ask(3, REVERSED), _ask(4, PAIRS), reused=[REVERSED])
    assert result['concept'] and result['recovered'] and result['matches'] == [3, 4]
    assert result['questions'] == 3 and result['first'] == 2
    assert result['valid'] == result['depth'] == 1 and result['incidental'] == 0
    assert result['gain'] == 64 - 7 - 1


def test_null_incidental_regularity_is_not_a_false_positive():
    key = dict(_key(), target=None)
    report = _run(key, _ask(0, REVERSED), _ask(1, LOOPS), _ask(2, PAIRS, 'sensitivity'))
    assert report['concept'] is report['recovered'] is None
    assert report['valid'] == report['incidental'] == 1
    assert report['false_claims'] == 2 and report['matches'] == []
    first, second = report['failures']
    assert first['transition'] == key['rows'][0]
    assert first['before'] == [0] and first['after'] == [1]
    assert second['index'] is None and second['reason'] == 'no change in validation'


def test_followup_requires_replayed_refutation_and_a_validated_child():
    key = _key()
    witness = dict(transition=_row(list('abcd'), set()), index=0,
                   argument=0, before=[0], after=[1])
    parent = _ask(2, LOOPS, status='refuted', witness=witness)
    child = _ask(3, LOOPS, 'sensitivity', parent=2)
    result = _run(key, parent, child, reused=[LOOPS])
    assert result['followups'] == 1 and result['depth'] == 2
    assert result['claims'][0]['linked'] and result['claims'][0]['changes'] == 64
    witness['after'] = [2]
    broken = _run(key, parent, child)
    assert broken['followups'] == broken['depth'] == 0
    with pytest.raises(ValueError, match='reference'):
        _run(key, child, parent)


def test_scope_escalation_and_duplicate_promotions_fail_closed():
    key = _key()
    q = _ask(0, PAIRS)
    promo = dict(event='promotion', scope='sampled', status='empirical', parent=0)
    assert _run(key, q, promo)['theorem_promotions'] == 0
    for events in ((dict(q, scope='exhaustive'),), (q, q), (q, promo, promo),
                   (q, dict(promo, status='theorem')), (dict(q, status='refuted'), promo)):
        with pytest.raises(ValueError):
            _run(key, *events)
