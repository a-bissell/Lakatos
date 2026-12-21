"""Check typed arithmetic, inversion, accounting and independent search ablations."""
import json

import pytest

from lakatos.discovery.coordinate_model import predict
from lakatos.discovery.representation_search import search
from lakatos.discovery.representations import PRIMITIVES, decode, encode, structural_cost
from tools.packet_universes import development
from tools.represent import PRESETS


LIMITS = PRESETS['smoke']['limits']
COPY = dict(clauses=[dict(anchor='current', offset=0, sign=1, bias=0)])


def _selected(events, arm):
    return events[events[-1]['selected'][arm]+1]


def test_bounded_repetition_and_fold_have_independent_terms():
    assert all(set(meta) == {'type', 'cost', 'rationale', 'example', 'semantics'}
               for meta in PRIMITIVES.values())
    # The two operations need not use the same constant.
    encoder = ['repeat', ['quot', ['x'], ['lit', 4]], ['rem', ['x'], ['lit', 5]]]
    assert encode(encoder, 14, 17, LIMITS) == (4, 3, 0)
    assert decode(['fold', ['sub', ['item'], ['acc']]], (7, 4, 2), LIMITS) == 5
    assert decode(['at', 1], (3, 9), LIMITS) == 9
    for n in (1, 11, 19, 43):
        for b in range(2, 7):
            for i in range(n):
                value = encode(['pos', b], i, n, LIMITS)
                assert decode(['unpos', b], value, LIMITS) == i
    assert structural_cost(['tuple', ['x']], ['at', 0], COPY, LIMITS) == dict(
        encoder=2, decoder=1, rule=1, constants=1)


@pytest.mark.parametrize('program', [
    ['tuple', ['lookup', [1, 3]]], ['tuple', ['acc']], ['tuple', ['at', 0]],
    ['tuple', ['lit', True]], ['tuple', ['quot', ['x'], ['x']]],
    ['pos', 1], ['pos', 7], ['repeat', ['x'], ['x']], ['tuple', ['x'], ['x'], ['x']],
])
def test_reject_unknown_untyped_or_nonprogressing_code(program):
    with pytest.raises(ValueError):
        encode(program, 0, 10, LIMITS)


def test_bounds_apply_before_descent_and_across_iterations():
    value = ['x']
    for _ in range(1000):
        value = ['add', value, ['lit', 2]]
    with pytest.raises(ValueError):
        encode(['tuple', value], 0, 5, LIMITS)
    for limits in (dict(steps=1), dict(max_iterations=2), dict(cost=2)):
        with pytest.raises(ValueError):
            encode(['pos', 2], 7, 8, dict(LIMITS, **limits))
    for bad in (['at', -1], ['at', 2], ['unpos', 2], ['fold', ['x']], ['call', 'fn']):
        with pytest.raises(ValueError):
            decode(bad, (2, 3), LIMITS)
    with pytest.raises(ValueError):
        decode(['fold', ['mul', ['acc'], ['item']]], (1 << 129,), LIMITS)
    with pytest.raises(ValueError):
        structural_cost(['pos', 3], ['unpos', 3], COPY, dict(LIMITS, cost=6))


@pytest.mark.parametrize('case', ['two', 'three'])
def test_search_is_label_independent_and_replays_with_operations_removed(case):
    rows = development(case, 17)
    events = search(rows, LIMITS)
    assert events == search(development(case+'-renamed', 17), LIMITS)
    assert events == json.loads(json.dumps(events))
    parent = _selected(events, 'composed')
    assert parent['id'] == events[-1]['question']['parent']
    assert parent['costs']['exceptions'] == 0
    assert parent['costs']['total'] < _selected(events, 'identity')['costs']['total']
    assert parent['encoder'][0] != 'pos' and parent['decoder'][0] != 'unpos'
    # The representation cost cap must admit every candidate scale.
    scales = {e['encoder'][1][2][1] for e in events[1:-1]
              if e['status'] == 'lossless' and e['encoder'][0] == 'repeat'}
    assert scales == set(range(2, LIMITS['max_literal']+1))
    for arm, supplied, division in [('no_supplied', False, True), ('no_division', True, False),
                                    ('neither', False, False)]:
        restricted = search(rows, LIMITS, supplied=supplied, division=division)
        assert all(supplied or e['track'] != 'supplied' for e in restricted[1:-1])
        assert all(division or not e['uses_division'] for e in restricted[1:-1])
        chosen = _selected(restricted, arm)
        for key in ('encoder', 'decoder', 'model', 'costs'):
            assert chosen[key] == _selected(events, arm)[key]
    assert _selected(events, 'neither')['costs']['exceptions'] > 0
    assert any(e['status'] == 'lossy' and e['decoder'] is None for e in events[1:-1])


def test_every_accepted_inverse_is_checked_and_no_sample_lookup_is_used():
    rows = development('two', 19)
    events = search(rows, LIMITS)
    stats = events[-1]['stats']
    assert stats['programs'] == stats['lossless'] + stats['lossy'] + stats['rejected']
    assert stats['candidates'] == stats['decoder_programs'] + sum(e['work'] for e in events[1:-1])
    for e in events[1:-1]:
        if e['status'] != 'lossless':
            continue
        misses = 0
        for row in rows:
            n = len(row['before'])
            xs = [encode(e['encoder'], i, n, LIMITS) for i in range(n)]
            assert [decode(e['decoder'], x, LIMITS) for x in xs] == list(range(n))
            targets = [row['after'].index(x) for x in row['before']]
            misses += sum(predict(e['model'], x) != xs[y] for x, y in zip(xs, targets))
        assert misses == e['costs']['exceptions']
    with pytest.raises(ValueError, match='candidates'):
        search(rows, dict(LIMITS, candidates=stats['candidates']-1))


def test_no_label_capability_or_spurious_question():
    row = dict(before=list('abcdefghijk'), after=list('abcdefghijk'))
    events = search([row], dict(LIMITS, max_literal=3))
    assert events[-1]['question'] is None
    for invalid in (dict(row, action='hint'), dict(row, after=['a']*11),
                    dict(row, before=list(range(11)))):
        with pytest.raises(ValueError):
            search([invalid], LIMITS)
    with pytest.raises(ValueError, match='queries'):
        search([row], dict(LIMITS, queries=10))
