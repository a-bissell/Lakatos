"""Independent scorer controls use only samples from development."""
import json

import pytest

from lakatos.discovery.language import LimitError, Relation
from lakatos.discovery.measurements import parse_measurement, prepare_measurement
from tools.action_scoring import score
from tools.action_universes import development


def _count(arity, width, *tests):
    predicate = None
    for i, j in tests:
        test = ['rel', ['var', i], ['var', j]]
        predicate = ['and', predicate, test] if predicate else test
    return dict(arity=arity, width=width, predicate=predicate)


SIZE, MARKS, EDGES, REVERSED, DEGREE, TRIPLES, PATHS = range(7)
MEASUREMENTS = [
    _count(0, 1), _count(0, 1, (0, 0)), _count(0, 2, (0, 1)),
    _count(0, 2, (1, 0)), _count(1, 1, (0, 1)), _count(0, 3, (0, 1), (0, 2), (1, 2)),
    _count(0, 3, (0, 1), (1, 2)),
]


def _question(i, kind, target, parent=None, **kwargs):
    return dict(event='question', id=i, question=dict(kind=kind, target=target, **kwargs),
                scope='sampled', status='supported', calls=64 * i, duplicate=False, parent=parent)


def _refuted(i, target, rows):
    evaluate = prepare_measurement(parse_measurement(MEASUREMENTS[target]))
    for index, row in enumerate(rows):
        before, after = (evaluate(Relation.from_data(row[k])) for k in ('before', 'after'))
        if before != after:
            witness = dict(index=index, transition=row, before=list(before), after=list(after),
                           argument=next(i for i, (x, y) in enumerate(zip(before, after)) if x != y))
            return dict(_question(i, 'conservation', target), status='refuted', witness=witness)
    raise AssertionError('no refutation in development sample')


def _score(rows, case, *events, **options):
    frozen = dict(measurements=MEASUREMENTS, events=events, **options)
    return json.loads(json.dumps(score(frozen, rows, case)))


@pytest.mark.parametrize('case', ['switch', 'renamed'])
def test_matches_require_more_than_conservation_and_a_replayable_followup(case):
    rows = development(case, 23)
    parent = _refuted(4, TRIPLES, rows)
    events = [_question(1, 'conservation', SIZE), _question(2, 'conservation', EDGES),
              _question(3, 'conservation', DEGREE), parent,
              _question(5, 'sensitivity', TRIPLES, parent=4),
              dict(_question(6, 'conservation', REVERSED), duplicate=True)]
    report = _score(rows, case, *events)
    assert report['matches'] == dict(edge_count=[2, 6], degree=[3], triangle_count=[5])
    assert report['metrics'] == dict(unique_nontrivial=3, calls_to_first=128,
                                     redundant_questions=1, false_claims=0, refuted=1)
    assert report['counts']['endpoint_arguments'] == 64 * 6 * 2
    assert report['scope'] == 'sampled' and not report['passed']
    parent['witness']['after'] = parent['witness']['before']
    assert not _score(rows, case, *events)['matches']['triangle_count']
    assert not _score(rows, case, *events[:3], events[4])['matches']['triangle_count']


def test_accidental_match_on_sources_alone_is_insufficient():
    paths, triples = (prepare_measurement(parse_measurement(MEASUREMENTS[i]))
                      for i in (PATHS, TRIPLES))
    sample = []
    for row in development('switch', 23):
        a, b = (Relation.from_data(row[k]) for k in ('before', 'after'))
        if paths(a) == triples(a) and paths(b) != triples(b):
            sample.append(row)
    report = _score(sample, 'switch', _refuted(1, PATHS, sample),
                    _question(2, 'sensitivity', PATHS, parent=1))
    assert report['claims'][0]['holds'] and report['claims'][0]['linked']
    assert not report['matches']['triangle_count']


def test_independent_predicate_replay_and_vacuity_controls():
    rows = development('synthetic', 23)
    parent = _refuted(1, EDGES, rows)
    repair = _question(2, 'conditional_repair', EDGES, parent=1,
                       predicate=dict(left=MARKS, op='eq', right=None))
    promotion = dict(event='promotion', parent=2, scope='sampled', status='empirical')
    report = _score(rows, 'synthetic', parent, repair, promotion)
    claim, = report['claims']
    assert report['matches']['conditional_repair'] == [2]
    assert claim['positives'] == claim['exclusions'] == claim['excluded_changes'] == 32
    assert claim['coverage'] == .5 and claim['failures'] == 0
    assert claim['positive_variation'] and claim['scope'] == report['training_scope'] == 'sampled'
    assert report['counts']['promotions'] == 1
    by_mark = [[r for r in rows if any(x == y for x, y in r['before']['relation']) == mark]
               for mark in (False, True)]
    positives, exclusions = by_mark
    for sample in (positives, exclusions, positives[:4] + exclusions,
                   [positives[0]] * 32 + exclusions):
        assert not _score(sample, 'synthetic', parent, repair)['matches']['conditional_repair']
    assert not _score(rows, 'synthetic', repair)['matches']['conditional_repair']
    repair['question']['predicate']['op'] = 'ne'
    failed = _score(rows, 'synthetic', parent, repair)
    assert failed['claims'][0]['failures'] == 32
    assert not failed['matches']['conditional_repair']
    example, = failed['counterexamples']
    assert rows[example['index']] == example['transition'] and example['before'] != example['after']


def test_false_affine_periodic_and_existential_claims_have_distinct_evidence():
    rows = development('switch', 17)
    model = dict(slope='1/2', intercept='1/3')
    dependence = dict(_question(1, 'dependence', TRIPLES, other=EDGES), model=model)
    report = _score(rows, 'switch', dependence, _question(2, 'periodicity', TRIPLES, period=2),
                    _question(3, 'periodicity', TRIPLES, period=3),
                    _question(4, 'sensitivity', DEGREE))
    assert report['metrics']['false_claims'] == 3
    assert report['metrics']['unique_nontrivial'] == 0
    assert report['metrics']['calls_to_first'] is None
    assert report['claims'][1]['holds'] and not report['claims'][1]['nontrivial']
    bad_fit, odd, no_change = report['counterexamples']
    assert bad_fit['model'] == model and bad_fit['source']
    assert odd['before'] != odd['after']
    assert no_change['index'] is None and no_change['reason'] == 'no change in validation'


def test_scorer_rejects_bad_bounds_actions_promotions_and_predicates():
    rows = development('null', 4)
    event = _question(1, 'conservation', EDGES)
    promotion = dict(event='promotion', parent=1, scope='sampled', status='empirical')
    with pytest.raises(LimitError):
        _score(rows, 'null', event, limits=dict(steps=1))
    with pytest.raises(ValueError, match='sampled'):
        _score(rows, 'null', dict(event, scope='exhaustive'))
    with pytest.raises(ValueError, match='promotion'):
        _score(rows, 'null', event, dict(promotion, scope='exhaustive'))
    abstention = dict(event, status='abstained')
    with pytest.raises(ValueError, match='promotion'):
        _score(rows, 'null', abstention, promotion)
    assert not _score(rows, 'null', abstention)['claims']
    for predicate in (dict(left=DEGREE, op='eq', right=None),
                      dict(left=MARKS, op='eq', right=None, labels=['tu'])):
        with pytest.raises(ValueError, match='predicate'):
            _score(rows, 'null', _question(1, 'conditional_repair', EDGES, predicate=predicate))
    x = rows[0]['before']['items'][0]
    rows[0]['action'] = [[x, x]]
    with pytest.raises(ValueError, match='replay'):
        _score(rows, 'null', event)
