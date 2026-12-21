"""Small development traces for the question language and scheduling controls."""
from dataclasses import FrozenInstanceError
from fractions import Fraction
import json

import pytest

from lakatos.discovery.agenda import Agenda, EXPLORATION_INTERVAL, Question, WEIGHTS, assess


ARITIES = {0: 0, 1: 1, 2: 0, 3: 1, 4: 2}
ROWS = [(i,) for i in range(12)]
STABLE = Question('conservation', 0)
CONDITIONAL = Question('conditional_repair', 1, predicate=dict(left=2, op='ne', right=None))


def test_schema_roundtrip_and_immutability():
    p = dict(left=0, op='lt', right=2)
    rule = Question('conditional_repair', 0, predicate=p)
    p['left'] = 99
    rule.data()['predicate']['right'] = 99
    assert rule.predicate == dict(left=0, op='lt', right=2)
    with pytest.raises(FrozenInstanceError):
        rule.target = 2
    with pytest.raises(TypeError):
        rule.predicate['op'] = 'eq'
    for question in (rule, CONDITIONAL, STABLE, Question('sensitivity', 1),
                     Question('periodicity', 0, period=2), Question('dependence', 3, other=1)):
        data = json.loads(json.dumps(question.data()))
        assert Question(**data).validate(ARITIES) in {question}


@pytest.mark.parametrize('data', [
    dict(kind='callback', target=0),
    dict(kind='conservation', target=True),
    dict(kind='conservation', target=-1),
    dict(kind='conservation', target=99),
    dict(kind='sensitivity', target=4),
    dict(kind='conservation', target=0, other=2),
    dict(kind='dependence', target=0),
    dict(kind='dependence', target=0, other=1),
    dict(kind='periodicity', target=0, period=1),
    dict(kind='periodicity', target=0, period=2.0),
    dict(kind='conditional_repair', target=0),
    *(dict(kind='conditional_repair', target=0, predicate=p) for p in (
        lambda x: x, dict(left=0, op='eq'), dict(left=1, op='eq', right=None),
        dict(left=0, op='gt', right=2), dict(left=0, op='ne', right=1),
        dict(left=0, op='lt', right=True), dict(left=0, op='ne', right=None, ids=[1]),
    )),
])
def test_reject_ill_typed_or_open_questions(data):
    with pytest.raises(ValueError):
        Question(**data).validate(ARITIES)


def test_score_replay_compression_and_prediction_split():
    row = assess(STABLE, ROWS, ROWS, 2, 10, .25)
    assert set(row['components']) == set(WEIGHTS) == {
        'compression', 'prediction', 'surprise', 'coverage', 'reuse', 'nontriviality', 'cost'}
    assert all(0 <= value <= 1 for value in row['components'].values())
    assert row['score'] == pytest.approx(
        sum(w * row['components'][k] for k, w in WEIGHTS.items()) - sum(row['penalties'].values()))
    assert row['components']['compression'] == 1 - 4/9
    assert row['held_out'] == row['held_out_hits'] == 3
    assert row['components']['prediction'] == 1
    changed = ROWS[:9] + [(99,)] * 3
    failed = assess(STABLE, ROWS, changed, 2, 10, .25)
    assert failed['components'] == dict(row['components'], prediction=0)
    assert failed['score'] < row['score']
    assert assess(STABLE, ROWS, ROWS, 3, 10, .25)['score'] < row['score']
    assert assess(STABLE, ROWS, ROWS, 2, 10, .5)['score'] > row['score']


def test_predictions_use_whole_vectors_and_aligned_endpoints():
    x = [(i, i) for i in range(12)]
    y = [(i, i + 1) for i in range(12)]
    changed = assess(Question('sensitivity', 1), x, y, 1, 10, 0)
    assert changed['hits'] == 12 and changed['components']['surprise'] == 1
    cycle = assess(Question('periodicity', 1, period=3), x, x, 1, 10, 0)
    assert cycle['support'] == cycle['hits'] == 12
    mean = [(Fraction(i, 2),) for i in range(12)]
    fitted = assess(Question('dependence', 0, other=2), mean, ROWS, 1, 10, 0)
    assert fitted['hits'] == 1
    assert json.loads(json.dumps(fitted, allow_nan=False)) == fitted


def test_penalties_and_mask_do_not_repartition_the_prediction_sample():
    base = assess(STABLE, ROWS, ROWS, 1, 10, 0)
    identity = Question('dependence', 0, other=0)
    flat = [(0,)] * 12
    cases = dict(
        constant=assess(STABLE, flat, flat, 1, 10, 0),
        identity=assess(identity, ROWS, ROWS, 1, 10, 0),
        duplicate=assess(STABLE, ROWS, ROWS, 1, 10, 0, duplicate=True),
        empty=assess(CONDITIONAL, ROWS, ROWS, 1, 10, 0, mask=[False]*12),
        tiny=assess(CONDITIONAL, ROWS, ROWS, 1, 10, 0, mask=[True]*11 + [False]))
    for name, row in cases.items():
        assert row['penalties'][name] > 0 and row['score'] < base['score']
    assert cases['empty']['score'] == 0
    assert assess(STABLE, [()], [()], 1, 10, 1)['score'] == 0
    masked = assess(CONDITIONAL, ROWS, ROWS, 1, 10, 0, mask=[True]*9 + [False]*3)
    assert masked['components']['coverage'] == .75
    assert masked['held_out'] == masked['components']['prediction'] == 0
    assert assess(STABLE, ROWS, [(9,)] + ROWS[1:], 1, 10, 0)['penalties']['tiny'] > 0


def test_invalid_observations_do_not_silently_truncate_or_count():
    for x, y, mask in ((ROWS, ROWS[1:], None), (ROWS, ROWS, [True]), ([(1,)], [(1, 2)], None),
                       ([(True,)], [(1,)], None), ([(1,)], [(1,)], [1])):
        with pytest.raises(ValueError):
            assess(STABLE, x, y, 1, 10, 0, mask=mask)
    with pytest.raises(ValueError):
        assess(CONDITIONAL, ROWS, ROWS, 1, 10, 0)
    with pytest.raises(ValueError):
        assess(STABLE, ROWS, ROWS, 1, 10, float('nan'))


def test_fixed_exploration_and_equal_option_controls():
    options = [dict(score=.9, cost=5), dict(score=.8, cost=3), dict(score=.9, cost=3)]

    def history(policy):
        queue = Agenda(policy, 18)
        return [queue.choose(options) for _ in range(3*EXPLORATION_INTERVAL)]

    agenda = history('agenda')
    assert agenda == history('agenda')
    assert [i for i, (_, explore) in enumerate(agenda, 1) if explore] == [5, 10, 15]
    assert all(index == 0 for index, explore in agenda if not explore)
    assert history('cost') == [(1, False)] * len(agenda)
    random = history('random')
    assert random == history('random') and all(explore for _, explore in random)
    assert {index for index, _ in random} == set(range(len(options)))
    with pytest.raises(ValueError):
        Agenda('unknown', 18)
    with pytest.raises(ValueError):
        Agenda('agenda', 18).choose([])
