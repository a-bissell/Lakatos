"""The scorer is tested on development cases only. No order-five data here."""
from collections import Counter
from hashlib import sha256
import json

import pytest

from lakatos.discovery.language import LimitError
from lakatos.discovery.search import Limits, discover
from tools.public_relations import ALIASES, LABELS, cases, complete_split, independent, score


def split(variant):
    rows = cases(variant, fresh=False)
    return ([x for x in rows if len(x['items']) < 4],
            [x for x in rows if len(x['items']) == 4])


def freeze(training, pairs=True):
    events = list(discover(training, Limits(), pairs))
    assert events[-1]['event'] == 'complete'
    data = json.dumps(training, sort_keys=True, separators=(',', ':')).encode()
    return dict(training_sha256=sha256(data).hexdigest(), pairs=pairs,
                concepts=[e for e in events if e['event'] == 'concept'],
                fits=[e for e in events if e['event'] == 'question' and 'slope' in e])


def test_raw_development_protocol_and_permutation():
    raw = cases('standard', fresh=False)
    renamed = cases('renamed', fresh=False)
    assert Counter(len(row['items']) for row in raw) == {0: 1, 1: 1, 2: 2, 3: 8, 4: 64}
    assert complete_split(raw, range(5)) and complete_split(renamed, range(5))
    assert not complete_split(raw[:-1] + [raw[-2]], range(5))
    assert not complete_split(raw[:-1], range(5))
    rename = dict(zip(LABELS, ALIASES))
    for row, other in zip(raw, reversed(renamed)):
        assert row.keys() == {'items', 'relation'}
        assert other['items'] == [rename[x] for x in reversed(row['items'])]
        assert other['relation'] == [[rename[x], rename[y]] for x, y in reversed(row['relation'])]
        assert all(x != y and [y, x] in row['relation'] for x, y in row['relation'])


@pytest.mark.parametrize('variant', ['standard', 'renamed'])
def test_all_arguments_and_both_coefficient_orientations(variant):
    training, validation = split(variant)
    frozen = freeze(training)
    result = score(frozen, training, validation, directed=False)
    assert result['passed'] and result['scope'] == 'exhaustive'
    assert result['counts'] == dict(training=12, holdout=64, vertices=256, ordered_pairs=1024,
                                    diagonal=256, empty=1, complete=1)
    assert all(result['matches'].values())
    assert result['counterexamples']['controls']
    fit = frozen['fits'][result['handshakes'][0]]
    fit['left'], fit['right'] = fit['right'], fit['left']
    fit['slope'] = {'2': '1/2', '1/2': '2'}[fit['slope']]
    frozen['fits'] = [fit]
    assert score(frozen, training, validation, directed=False)['handshakes'] == [0]
    fit['slope'] = '1'
    failed = score(frozen, training, validation, directed=False)
    assert not failed['passed'] and failed['fits_failed'] == 1
    witness = failed['counterexamples']['fits'][0]
    assert witness['case'] in failed['counterexamples']['cases']
    assert witness['y'] != int(witness['predicted'])


def test_shared_construction_does_not_count_as_independent():
    matches = {'edge_count': [0], 'degree_sum': [1]}
    fit = dict(left=0, right=1, intercept='0', slope='2')
    ops = {0: {'pairs', 'rel'}, 1: {'pairs', 'items', 'rel', 'sum'}}
    assert not independent(fit, matches, ops)


def test_pair_ablation_reports_missing_target_separately():
    training, validation = split('standard')
    result = score(freeze(training, pairs=False), training, validation, False)
    assert result['ablation_passed'] and not result['passed']
    assert result['missing'] == ['edge_count'] and result['handshakes'] == []


def test_training_coincidence_retains_fresh_counterexample():
    # Pair count happens to equal carrier size minus one at sizes one and two.
    rows = cases('standard', fresh=False)
    frozen = dict(concepts=[
        dict(id=0, arity=0, ast=['count', ['items']], values=[1, 2, 2]),
        dict(id=1, arity=0, ast=['count', ['pairs']], values=[0, 1, 1]),
    ], fits=[dict(left=0, right=1, slope='1', intercept='-1')])
    result = score(frozen, rows[1:4], rows[4:5], False)
    assert result['scope'] == 'sampled'
    assert result['counterexamples']['fits'] == [
        dict(case='holdout/0', fit=0, x=3, y=3, predicted='2')]


def test_unrelated_relation_distinguishes_direction():
    training, validation = split('unrelated')
    result = score(freeze(training), training, validation, directed=True)
    assert result['passed'] and result['scope'] == 'sampled'
    assert set(result['matches']['multiples']).isdisjoint(result['matches']['divisors'])
    assert result['counterexamples']['controls']


def test_frozen_constraints_and_replay_are_enforced():
    training, validation = split('standard')
    frozen = freeze(training)
    with pytest.raises(ValueError, match='training split'):
        score(frozen, training[::-1], validation, False)
    with pytest.raises(ValueError, match='disabled primitive'):
        score(dict(frozen, pairs=False), training, validation, False)
    for limit in ('depth', 'cost', 'steps'):
        with pytest.raises(LimitError if limit == 'steps' else ValueError):
            score(dict(frozen, limits={limit: 1}), training, validation, False)
    endpoint = frozen['fits'][0]['left']
    next(c for c in frozen['concepts'] if c['id'] == endpoint)['values'][0] += 1
    with pytest.raises(ValueError, match='fit inputs'):
        score(frozen, training, validation, False)
