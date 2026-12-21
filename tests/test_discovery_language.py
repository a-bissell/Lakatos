"""Exercise the expression contract without any domain code."""
from dataclasses import FrozenInstanceError
import json

import pytest

from lakatos.discovery.language import (
    Expr, LimitError, PRIMITIVES, Relation, evaluate, parse, prepare, substitute, validate,
)


EMPTY = Relation.from_data({'items': [], 'relation': []})
RAW = Relation.from_data({'items': ['x', 'y', 'z'],
                          'relation': [['x', 'y'], ['z', 'z']]})


def test_opaque_relation_and_pair_orientation():
    assert RAW.relation == frozenset({('x', 'y'), ('z', 'z')})
    assert evaluate(Expr('pairs'), RAW) == (('x', 'y'), ('x', 'z'), ('y', 'z'))
    test = prepare(parse('["rel",["var",0],["var",1]]', 2), 2)
    assert test(RAW, ('x', 'y')) is True
    assert test(RAW, ('y', 'x')) is False
    assert test(RAW, ('z', 'z')) is True
    for args in (('x',), ('x', 'unknown'), ('x', 42)):
        with pytest.raises(ValueError):
            test(RAW, args)
    with pytest.raises(FrozenInstanceError):
        RAW.items = ()


@pytest.mark.parametrize('data', [
    {}, {'items': [], 'relation': [], 'hint': 0},
    {'items': [1], 'relation': []}, {'items': ['x', 'x'], 'relation': []},
    {'items': ['x'], 'relation': [['x', 'y']]},
    {'items': ['x', 'y'], 'relation': [['x', 'y'], ['x', 'y']]},
    {'items': ['x'], 'relation': ['xx']},
    {'items': [str(i) for i in range(129)], 'relation': []},
])
def test_reject_bad_relation(data):
    with pytest.raises(ValueError):
        Relation.from_data(data)


def test_canonical_immutable_typed_ast():
    text = '["map",["pairs"],["rel",["snd",["var",0]],["fst",["var",0]]]]'
    expr = parse(json.dumps(json.loads(text), indent=2), 0)
    assert expr.dumps() == text
    assert parse(expr.dumps(), 0) == expr
    assert expr.cost == 7 and expr.depth == 4
    assert validate(expr, 0) == 'bag[bool]'
    assert evaluate(expr, RAW) == (False, False, False)
    with pytest.raises(FrozenInstanceError):
        expr.op = 'filter'
    with pytest.raises(ValueError):
        Expr('count', [Expr('items')])
    for primitive in PRIMITIVES.values():
        assert primitive['cost'] == 1
        assert all(primitive[k] for k in ('type', 'semantics', 'example', 'rationale'))


def test_empty_and_duplicate_occurrences():
    repeated = parse('["map",["items"],["count",["items"]]]', 0)
    selected = parse('["filter",["items"],["eq",["var",0],["var",0]]]', 0)
    total = Expr('sum', (repeated,))
    for collection in (repeated, selected, Expr('pairs')):
        assert evaluate(collection, EMPTY) == ()
        assert evaluate(Expr('count', (collection,)), EMPTY) == 0
    assert evaluate(total, EMPTY) == 0
    assert evaluate(repeated, RAW) == (3, 3, 3)
    assert evaluate(total, RAW) == 9
    assert evaluate(selected, RAW) == RAW.items


def test_free_arguments_and_nested_substitution():
    # The inner predicate sees its own element, outer element, then caller slots.
    expr = parse('["map",["items"],["count",["filter",["items"],'
                 '["and",["rel",["var",1],["var",0]],["eq",["var",0],["var",3]]]]]]', 2)
    args = ('y', 'z')
    assert evaluate(expr, RAW, args) == (0, 0, 1)
    swapped = substitute(expr, 1, Expr('var', index=0))
    assert evaluate(swapped, RAW, args) == (1, 0, 0)
    assert evaluate(swapped, RAW, args) == evaluate(expr, RAW, ('y', 'y'))
    assert substitute(expr, 0, Expr('var', index=1)) == expr
    assert validate(swapped, 1) == 'bag[int]'


@pytest.mark.parametrize('text', [
    '', 'null', '{}', '[]', '["items",["items"]]', '["unknown"]', '["var"]',
    '["var",-1]', '["var",true]', '["var",1.0]', '["var",0]', '["sum",["items"]]',
    '["count"]', '["eq",["items"],["items"]]', '["fst",["items"]]',
    '["rel",["pairs"],["items"]]', '["map",["items"],["items"]]',
    '["filter",["items"],["var",0]]', '["map",["items"],["var",1]]',
    '["sum",["map",["items"],["eq",["var",0],["var",0]]]]',
    '["and",["count",["items"]],["count",["items"]]]',
    '["map",["items"],["eq",["var",0],["count",["items"]]]]',
    '["map",["filter",["items"],["eq",["var",1],["var",0]]],["var",0]]',
    '[' * 5000 + ']' * 5000, ' ' * 33000,
])
def test_parse_rejects_malformed_and_ill_typed_programs(text):
    with pytest.raises(ValueError):
        parse(text, 0)


def test_bad_body_rejected_even_when_never_executed():
    expr = Expr('map', (Expr('items'), Expr('var', index=1)))
    with pytest.raises(ValueError, match='unbound'):
        evaluate(expr, EMPTY)


def test_cost_depth_and_dynamic_limits():
    expr = parse('["sum",["map",["items"],["count",["items"]]]]', 0)
    for limits in ({'max_cost': expr.cost - 1}, {'max_depth': expr.depth - 1}):
        with pytest.raises(ValueError):
            prepare(expr, 0, **limits)
        with pytest.raises(ValueError):
            parse(expr.dumps(), 0, **limits)
    # sum + map + items + three two-node bodies + three additions.
    run = prepare(expr, 0, max_steps=12)
    assert run(RAW) == run(RAW) == 9
    for budget in (3, 11):
        with pytest.raises(LimitError):
            evaluate(expr, RAW, max_steps=budget)
