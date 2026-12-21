"""Learn and replay definitions only on tiny development fixtures."""
import json

import pytest

from lakatos.discovery.language import LimitError, Relation, evaluate
from lakatos.discovery.macros import execute_program, expand_program, promote, verify_promotion
from lakatos.discovery.search import Limits, discover


RAW = [{'items': [], 'relation': []}, {'items': ['k'], 'relation': [['k', 'k']]},
       {'items': ['a', 'b', 'c'], 'relation': [['a', 'b'], ['a', 'c'], ['c', 'a']]}]
STATES = [Relation.from_data(raw) for raw in RAW]


@pytest.fixture(scope='module')
def concepts():
    return [e for e in discover(RAW, Limits()) if e['event'] == 'concept']


def test_reuse_and_expansion(concepts):
    record = promote(concepts, 10, 6)
    assert record == promote(concepts[::-1], 10, 6)
    assert record['provenance']['dependencies'] == []
    assert record['provenance']['scope'] == 'training observations only'
    source, consumer = record['provenance']['parents']
    assert source == record['source_id'] and source != consumer
    programs = record['programs']
    assert len(programs) == 2 and programs[0]['program'] != programs[1]['program']
    assert record['definition_cost'] == next(r['cost'] for r in concepts if r['id'] == source)
    assert record['total_cost'] == record['definition_cost'] + sum(p['cost'] for p in programs)
    assert record['expanded_total_cost'] == sum(p['expanded_cost'] for p in programs)
    for index, row in enumerate(programs):
        expr = expand_program(record, index, 10, 6)
        assert expr.data() == row['expanded'] and expr.cost == row['expanded_cost']
        for state in STATES:
            assert execute_program(record, index, state) == evaluate(expr, state)
    # Frozen public records omit nonscalar observation vectors.
    frozen = [{k: v for k, v in row.items() if k != 'values'} for row in concepts]
    assert verify_promotion(json.loads(json.dumps(record)), frozen, STATES, 10, 6, 100000) == 6


def test_no_spurious_promotion(concepts):
    assert promote([], 10, 6) is None
    assert promote([r for r in concepts if r['arity']], 10, 6) is None
    assert promote([dict(r, values=[0, 0]) for r in concepts], 10, 6) is None


def test_factor_a_measurement_inside_a_boolean_filter():
    body = ['count', ['filter', ['items'], ['rel', ['var', 0], ['var', 1]]]]
    consumer = ['count', ['filter', ['items'], ['eq', body, ['count', ['items']]]]]
    rows = [dict(id=0, arity=1, ast=body, values=[1, 1, 1, 0]),
            dict(id=1, arity=0, ast=consumer)]
    record = promote(rows, 16, 10)
    assert [p['type'] for p in record['programs']] == ['bag[atom]', 'int']
    assert verify_promotion(record, rows, STATES, 16, 10, 100_000) == 6
    assert execute_program(record, 0, STATES[1]) == ('k',)
    assert execute_program(record, 1, STATES[1]) == 1


def test_cost_depth_and_fuel_apply_after_inlining(concepts):
    record = promote(concepts, 10, 6)
    with pytest.raises(ValueError):
        expand_program(record, 1, 5, 6)
    with pytest.raises(ValueError):
        expand_program(record, 1, 10, 2)
    with pytest.raises(LimitError):
        execute_program(record, 1, STATES[-1], max_steps=1)
    with pytest.raises(ValueError):
        verify_promotion(record, concepts, [], 10, 6, 100000)


@pytest.mark.parametrize('corruption', ['cycle', 'body', 'ref', 'cost', 'expansion', 'parent'])
def test_fail_closed(concepts, corruption):
    record = json.loads(json.dumps(promote(concepts, 10, 6)))
    if corruption == 'cycle':
        record['provenance']['dependencies'].append(record['source_id'])
    elif corruption == 'body':
        record['definition'] = ['call', record['source_id'], ['var', 0]]
    elif corruption == 'ref':
        record['programs'][0]['program'] = ['call', record['source_id'], ['var', 1]]
    elif corruption == 'cost':
        record['definition_cost'] = 0
    elif corruption == 'expansion':
        record['programs'][1]['expanded'] = ['count', ['items']]
    else:
        concepts = [row for row in concepts if row['id'] != record['source_id']]
    with pytest.raises(ValueError):
        verify_promotion(record, concepts, STATES, 10, 6, 100000)
