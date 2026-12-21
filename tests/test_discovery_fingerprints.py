"""Pilot coincidences are recoverable, including multiple shadows per class."""
from itertools import product
import json

import pytest

from lakatos.discovery.fingerprints import Fingerprints, summarize
from lakatos.discovery.language import Relation, parse, prepare


def test_refine_after_two_agreements_keeps_both_shadows():
    groups = Fingerprints({7: 1, 8: 1, 9: 1, 10: 2})
    for value in (4, 6):
        groups.observe({i: [value] for i in (7, 8, 9, 10)})
    pilot = groups.groups()
    assert pilot == [dict(arity=1, representative=7, shadows=[8, 9], scope='sampled'),
                     dict(arity=2, representative=10, shadows=[], scope='sampled')]
    with pytest.raises(ValueError, match='shadows'):
        groups.observe({7: [1], 9: [0], 10: [1]})
    with pytest.raises(ValueError, match='misaligned'):
        groups.observe({7: [1], 8: [1, 0], 9: [0], 10: [1]})
    assert groups.groups() == pilot
    groups.observe({7: [1], 8: [0], 9: [0], 10: [1]})
    assert groups.groups()[1] == dict(arity=1, representative=8, shadows=[9], scope='sampled')
    groups.observe({7: [1], 8: [0], 9: [1], 10: [1]})
    assert [g['representative'] for g in groups.groups()] == [7, 8, 9, 10]
    assert pilot[0]['shadows'] == [8, 9]


def measurement(cid, arity, text, states):
    expr = parse(text, arity)
    evaluate = prepare(expr, arity)
    values = [evaluate(state, args) for state in states
              for args in product(state.items, repeat=arity)]
    return dict(id=cid, arity=arity, ast=expr.data(), values=values)


def test_choose_smallest_distinguishing_state_and_argument():
    states = [Relation(('a',), frozenset({('a', 'a')})),
              Relation(('a', 'b', 'c'), frozenset({('b', 'c')})),
              Relation(('a', 'b'), frozenset({('b', 'a')})),
              Relation(('a',), frozenset())]
    concepts = [measurement(3, 1, '["count",["filter",["items"],["rel",["var",0],["var",1]]]]',
                            states),
                measurement(5, 1, '["count",["filter",["items"],["rel",["var",1],["var",0]]]]',
                            states)]
    summary = summarize(concepts, states)
    assert summary == json.loads(json.dumps(summary))
    assert summary['deferred'] == 1
    assert summary['pilot_groups'][0]['shadows'] == [5]
    plan = summary['split']
    assert plan['status'] == 'PLANNED'
    assert (plan['design'], plan['choice'], plan['cost']) == (2, 0, 4)
    assert [step['design'] for step in plan['audit']] == [3, 2]
    assert plan['predictions'] == [dict(id=3, value=1), dict(id=5, value=0)]
    assert plan['separated'] == [3, 5]
    assert [g['representative'] for g in summary['final_groups']] == [3, 5]
    assert all(g['scope'] == 'sampled' for g in summary['final_groups'])


def test_unresolved_coincidence_with_empty_pilot_and_nonempty_later_case():
    states = [Relation((), frozenset()), Relation(('a', 'b'), frozenset())]
    programs = [measurement(2, 0, '["count",["items"]]', states),
                measurement(4, 0, '["count",["filter",["items"],["eq",["var",0],["var",0]]]]',
                            states)]
    report = summarize(programs, states)
    assert report['split'] is None and report['scope'] == 'sampled'
    assert report['pilot_groups'] == report['final_groups']
    assert report['final_groups'][0]['shadows'] == [4]
    with pytest.raises(ValueError, match='missing pilot'):
        summarize(programs, [])
    with pytest.raises(ValueError, match='number of predictions'):
        summarize(programs, states[:1])
    with pytest.raises(ValueError, match='duplicate'):
        summarize(programs * 2, states)
