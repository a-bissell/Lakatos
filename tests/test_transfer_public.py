"""Inspect public generator semantics without invoking discovery or scoring."""
from itertools import combinations_with_replacement, product
import json

import pytest

from tools.transfer_public import generate


@pytest.fixture(scope='module')
def cases():
    return generate()


def _state(state):
    assert state.keys() == {'items', 'relation'}
    atoms = state['items']
    pairs = frozenset(map(tuple, state['relation']))
    assert len(state['relation']) == len(pairs)
    assert all(x in atoms and y in atoms and (y, x) in pairs for x, y in pairs)
    return pairs


def _counts(state):
    pairs = state['relation']
    loops = sum([x, x] in pairs for x in state['items'])
    return loops, (len(pairs) - loops) // 2


def test_deterministic_distinct_universes(cases):
    assert cases == generate()
    assert [k['family'] for _, k in cases] == ['exchange']*5 + ['rotation']*5 + ['null']*5
    assert len({json.dumps(batch) for batch, _ in cases}) == 15
    # Reordering the same table does not count as a new universe.
    maps = {frozenset((_state(r['before']), _state(r['after'])) for r in k['rows'])
            for _, k in cases}
    assert len(maps) == 15


def test_raw_batches_and_exhaustive_deterministic_successors(cases):
    training_items = cases[0][0][0]['before']['items']
    validation_items = cases[0][1]['rows'][0]['before']['items']
    assert len(set(training_items)) == 4 and len(set(validation_items)) == 3
    slots = list(combinations_with_replacement(validation_items, 2))
    expected = {frozenset(p for p, occupied in zip(slots, bits) if occupied)
                for bits in product((False, True), repeat=len(slots))}
    for batch, key in cases:
        assert key.keys() == {'family', 'rows', 'target'}
        for rows, items in ((batch, training_items), (key['rows'], validation_items)):
            assert len(rows) == len({_state(r['before']) for r in rows}) == 64
            for row in rows:
                assert row.keys() == {'before', 'action', 'after'}
                assert row['before']['items'] == row['after']['items'] == items
                action = set(map(tuple, row['action']))
                assert action and len(action) == len(row['action'])
                assert _state(row['before']) ^ action == _state(row['after'])
        assert {_state(r['before']).intersection(slots) for r in key['rows']} == expected


def test_planted_reference_and_misleading_pilot(cases):
    for batch, key in cases:
        if key['family'] == 'null':
            assert key['target'] is None
            continue
        index = int(key['family'] == 'rotation')
        target = key['target']
        assert target['measurement'] == dict(arity=0, width=index + 1,
                                              predicate=['rel', ['var', 0], ['var', index]])
        for rows in (batch, key['rows']):
            pairs = [(_counts(r['before']), _counts(r['after'])) for r in rows]
            assert all(x[index] == y[index] for x, y in pairs)
            assert any(x != y for x, y in pairs)
            if rows is batch:
                assert all(x == y for x, y in pairs[:8])
                assert len({x[index] for x, _ in pairs[:6]}) > 1
            else:
                assert {x[index] for x, _ in pairs} == set(range(4))
                assert target['values'] == [[x[index], y[index]] for x, y in pairs]
