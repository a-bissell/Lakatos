"""Synthetic channel arrays, independent of any evaluation simulator."""
import json
from random import Random

import pytest

from lakatos.discovery.coordinate_model import MODEL_REGISTRY, fit, model_cost, predict


def _projection(anchor='current', offset=0, sign=1, bias=0):
    return dict(anchor=anchor, offset=offset, sign=sign, bias=bias)


def _model(*clauses):
    return dict(clauses=list(clauses))


COPY = _model(_projection())


def _arrays(widths):
    rng = Random(223)
    return [tuple(rng.randrange(-21, 22) for _ in range(width))
            for width in widths for _ in range(12)]


def test_shared_rule_replays_at_new_widths_and_has_no_implicit_wrap():
    def response(xs):
        return tuple(-xs[i-2] - 3 if i >= 2 else xs[-1] + 6 for i in range(len(xs)))

    pairs = [(xs, response(xs)) for xs in _arrays((1, 2, 3, 5))]
    result = fit(pairs)
    assert result == fit(pairs[::-1])
    assert result == json.loads(json.dumps(result))
    assert result['candidates'] == 7 + 48*2
    assert COPY in result['alternatives'] and result['model'] not in result['alternatives']
    assert result['model'] == _model(_projection(offset=-2, sign=-1, bias=-3),
                                     _projection('last', bias=6))
    for xs in _arrays((4, 8, 12)):
        assert predict(result['model'], xs) == response(xs)
    smaller = fit(pairs, max_offset=1)
    assert any(predict(smaller['model'], x) != y for x, y in pairs)


def test_both_anchors_and_positive_offset_have_shared_total_fallbacks():
    for primary in [_projection('first', 2), _projection('last', -2),
                    _projection('current', 1)]:
        truth = _model(primary, _projection('first', sign=-1, bias=15))
        rows = [(xs, predict(truth, xs)) for xs in _arrays((1, 2, 3, 4, 6))]
        result = fit(rows)
        assert result['model'] == truth


def test_singletons_and_noisy_fits_use_one_intercept_without_lookup():
    xs = [(i,) for i in range(20)]
    rows = [(x, (9-x[0],)) for x in xs]
    rows[1] = ((1,), (789,))
    result = fit(rows)
    assert result['model'] == _model(_projection(sign=-1, bias=9))
    assert result['candidates'] == 7 + 4*2  # no guard has support in both arms
    assert predict(result['model'], (1,)) == (8,)
    assert predict(result['model'], (30,)) == (-21,)
    assert fit([(x, x) for x in xs], max_offset=0)['model'] == COPY
    assert fit([((0,), (1,)), ((0,), (-1,))]) == fit([((0,), (-1,)), ((0,), (1,))])


def test_proxy_counts_literals_operations_and_control_flow_separately():
    assert model_cost(COPY) == dict(rule=1, constants=0)
    assert model_cost(_model(_projection(sign=-1))) == dict(rule=2, constants=0)
    example = _model(_projection('current', -2, -1, 4), _projection('last', bias=-1))
    assert model_cost(example) == dict(rule=7, constants=3+4+2)
    assert 'example' in MODEL_REGISTRY and 'rationale' in MODEL_REGISTRY


@pytest.mark.parametrize('model', [
    None, {}, _model(), dict(COPY, lookup={}), _model(_projection(offset=1)),
    _model(_projection(), _projection()), _model(_projection(), _projection(), _projection()),
    _model(_projection(anchor='by_id')), _model(_projection(sign=0)),
    _model(_projection(sign=True)), _model(_projection(bias=1.0)),
    _model(dict(_projection(), labels=[])), _model(_projection(bias=1 << 130)),
    _model(_projection('last', 1), _projection()),
    _model(_projection('first', -1), _projection()),
    _model(_projection('current', 9), _projection()),
])
def test_invalid_descriptions_are_neither_executable_nor_chargeable(model):
    with pytest.raises(ValueError):
        predict(model, (3, 9))
    with pytest.raises(ValueError):
        model_cost(model)


def test_search_and_interpreter_limits():
    for values in [(), (1,)*129, ('x',), (True,), (1 << 128,), [1]]:
        with pytest.raises(ValueError):
            predict(COPY, values)
        with pytest.raises(ValueError):
            fit([(values, values)])
    for offset in (True, -1, 9):
        with pytest.raises(ValueError):
            fit([((1,), (0,))], max_offset=offset)
    for pairs in ([], [((1,), (2, 3))], [((0,),)]):
        with pytest.raises(ValueError):
            fit(pairs)
