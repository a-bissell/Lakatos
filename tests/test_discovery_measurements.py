"""Exercise finite combination counts on opaque, directed inputs."""
from dataclasses import FrozenInstanceError
from itertools import product
import json

import pytest

from lakatos.discovery.language import Expr, LimitError, Relation
from lakatos.discovery.measurements import (
    COMBINATIONS, Measurement, enumerate_measurements, parse_measurement,
    prepare_measurement,
)


RAW = Relation(('z', 'w', 'a'), frozenset({('z', 'w'), ('z', 'a'), ('w', 'w')}))
EMPTY = Relation((), frozenset())


def _rel(i, j):
    return Expr('rel', (Expr('var', index=i), Expr('var', index=j)))


def test_enumeration_is_bounded_stable_and_round_trips():
    programs = list(enumerate_measurements())
    assert len(set(programs)) == len(programs) == 478
    assert [m.cost for m in programs] == sorted(m.cost for m in programs)
    assert all(m == parse_measurement(json.loads(json.dumps(m.data()))) for m in programs)
    assert set(COMBINATIONS) == {'type', 'cost', 'semantics', 'example', 'rationale'}
    for cost, depth in [(1, 8), (2, 2), (6, 3), (7, 4), (16, 5), (16, 8)]:
        assert list(enumerate_measurements(cost, depth)) == [
            m for m in programs if m.cost <= cost and m.depth <= depth]
    with pytest.raises(FrozenInstanceError):
        programs[0].width = 4


def test_free_atom_can_coincide_with_bound_slot_and_order_is_preserved():
    run = {m: prepare_measurement(m) for m in enumerate_measurements(max_cost=7)}
    assert run[Measurement(0, 1, None)](RAW) == (3,)
    assert run[Measurement(0, 1, _rel(0, 0))](RAW) == (1,)
    assert run[Measurement(0, 2, _rel(0, 1))](RAW) == (2,)
    assert run[Measurement(0, 2, _rel(1, 0))](RAW) == (0,)
    assert run[Measurement(1, 1, _rel(0, 1))](RAW) == (0, 2, 1)
    assert run[Measurement(1, 1, _rel(1, 0))](RAW) == (2, 1, 0)
    for m, apply in run.items():
        assert apply(EMPTY) == (() if m.arity else (0,))


def test_every_slot_and_every_orientation_on_a_full_relation():
    items = ('beta', 'first', 'q', 'last')
    dense = Relation(items, frozenset(product(items, repeat=2)))
    # Number of increasing selections from four elements at each width.
    sizes = (1, 4, 6, 4, 1)
    for m in enumerate_measurements():
        assert prepare_measurement(m)(dense) == (sizes[m.width],) * (4 if m.arity else 1)
        if m.width > len(RAW.items):
            assert prepare_measurement(m)(RAW) == (0,) * (3 if m.arity else 1)


def test_budget_covers_the_whole_vector_and_is_reset_each_call():
    pred = Expr('and', (_rel(0, 1), _rel(2, 1)))
    m = Measurement(1, 2, pred)
    assert m.depth == 5 and m.cost == 11
    budget = 3 * (2 + 3 * (2 + pred.cost))
    run = prepare_measurement(m, max_steps=budget)
    assert run(RAW) == run(RAW) == (2, 1, 0)
    with pytest.raises(LimitError):
        prepare_measurement(m, max_steps=budget - 1)(RAW)
    with pytest.raises(LimitError):
        prepare_measurement(Measurement(0, 1, None), max_steps=1)(EMPTY)
    with pytest.raises(ValueError):
        run({})
    for invalid in (False, 0, -5, 0.1):
        with pytest.raises(ValueError):
            prepare_measurement(m, max_steps=invalid)
    for limits in (dict(max_cost=10), dict(max_depth=4)):
        with pytest.raises(ValueError):
            parse_measurement(m.data(), **limits)


@pytest.mark.parametrize('limits', [(0, 8), (17, 8), (16, 0), (16, 17), (True, 3), (3, 2.0)])
def test_invalid_bounds(limits):
    with pytest.raises(ValueError):
        list(enumerate_measurements(*limits))
    with pytest.raises(ValueError):
        parse_measurement(Measurement(0, 1, None).data(), *limits)


@pytest.mark.parametrize('arity,width,predicate', [
    (False, 1, None), (0, True, None), (-1, 1, None), (2, 1, None),
    (1, 1, None), (0, 2, None), (0, 0, None), (0, 2, _rel(0, 0)),
    (1, 1, _rel(1, 1)), (1, 1, _rel(0, 0)), (0, 2, _rel(0, 2)),
    (0, 1, Expr('items')), (0, 1, Expr('eq', _rel(0, 0).args)),
    (0, 1, Expr('and', (_rel(0, 0), _rel(0, 0)))),
])
def test_invalid_measurements(arity, width, predicate):
    with pytest.raises(ValueError):
        Measurement(arity, width, predicate)
    with pytest.raises(ValueError):
        parse_measurement(dict(arity=arity, width=width,
                               predicate=None if predicate is None else predicate.data()))


def test_malformed_or_excessive_serialized_trees():
    good = Measurement(0, 1, _rel(0, 0)).data()
    cycle = ['and', good['predicate']]
    cycle.append(cycle)
    for raw in ([], 'rel', ['rel'], ['var', False], ['other', [], []], cycle):
        with pytest.raises(ValueError):
            parse_measurement(dict(good, predicate=raw))
    for data in (None, {}, dict(good, cost=0), dict(arity=0, width=1)):
        with pytest.raises(ValueError):
            parse_measurement(data)
