"""Scorer tests use only development packets and tiny artificial permutations."""
from copy import deepcopy
import json

import pytest

from lakatos.discovery.coordinate_model import fit
from lakatos.discovery.representations import encode
from tools import packet_universes as packets
from tools.represent import PRESETS
from tools.representation_scoring import _destinations, _evaluate, _measure, _return_time, score


LIMITS = PRESETS['smoke']['limits']
COPY = dict(clauses=[dict(anchor='current', offset=0, sign=1, bias=0)])


def _source(case='two'):
    rows = packets.development(case, 17)
    programs = []

    def add(track, encoder, decoder):
        pairs = []
        for row in rows:
            targets = _destinations(row)
            values = [encode(encoder, i, len(targets), LIMITS) for i in range(len(targets))]
            pairs.extend((values[i], values[j]) for i, j in enumerate(targets))
        result = fit(pairs)
        programs.append(dict(id=len(programs), track=track, encoder=encoder, decoder=decoder,
                             status='lossless' if decoder else 'lossy', model=result['model'],
                             alternatives=result['alternatives']))

    add('identity', ['tuple', ['x']], ['at', 0])
    add('supplied', ['pos', 2], ['unpos', 2])
    add('composed', ['repeat', ['quot', ['x'], ['lit', 2]], ['rem', ['x'], ['lit', 2]]],
        ['fold', ['add', ['mul', ['acc'], ['lit', 2]], ['item']]])
    add('supplied', ['pos', 3], ['unpos', 3])
    add('composed', ['tuple', ['rem', ['x'], ['lit', 2]]], None)
    frozen = dict(limits=dict(LIMITS), stats=dict(queries=sum(len(r['before']) for r in rows)),
                  selected=dict(identity=0, supplied=1, composed=2, no_division=1,
                                no_supplied=2, neither=0), programs=programs,
                  question=dict(kind='first_return', parent=2, horizon=LIMITS['max_horizon']))
    # A separate small example, neither public validation nor public stress data.
    before = list('abcde')
    return frozen, rows, [dict(before=before, after=packets.step(case, before))]


def test_finite_replay_ablation_metrics_periods_and_relabeling():
    frozen, rows, extra = _source()
    original = deepcopy(frozen)
    result = _evaluate(frozen, 'two', rows, extra)
    assert result['passed'] and frozen == original
    assert json.loads(json.dumps(result))['passed']
    metrics = result['metrics']
    assert metrics['composed'] == metrics['no_supplied']
    for key in ('identity', 'supplied', 'composed'):
        claim = metrics[key]
        assert claim['reconstructed'] == claim['positions'] == frozen['stats']['queries']
        assert claim['costs']['total'] == sum(
            v for k, v in claim['costs'].items() if k != 'total')
    assert metrics['composed']['accuracy'] == metrics['supplied']['accuracy'] == 1
    assert metrics['composed']['costs']['total'] < metrics['identity']['costs']['total']
    assert metrics['identity']['witness'] and result['negative']['witness']
    assert result['mismatched'][0]['witness'] and result['alternatives']
    assert len(result['lossless']) == 4
    assert all(r['reconstructed'] == r['positions'] for r in result['lossless'])
    assert result['lossy'][0]['objective'] == 'next_tuple'
    assert result['lossy'][0]['reconstructed'] is None
    periods = result['downstream']['periods']
    assert all(q['observed'] == q['composed'] and q['observed'] is not None for q in periods)
    assert result['queries'] == (sum(q['observed']*q['size'] for q in periods)
                                 + len(extra[0]['before']) + len(rows[0]['before']))
    renamed = _evaluate(_source('two-renamed')[0], 'two-renamed',
                         packets.development('two-renamed', 17), extra)
    assert renamed['behavior_sha256'] == result['behavior_sha256']


def test_noncanonical_tuples_and_noninvertible_controls():
    # A decoder can produce an in-range integer even for a noncanonical prediction.
    encoder = ['tuple', ['x'], ['lit', 2]]
    program = dict(id=0, status='lossless', encoder=encoder, decoder=['at', 0])
    model = dict(clauses=[dict(anchor='first', offset=0, sign=1, bias=0)])
    rows = [dict(before=list('abc'), after=list('abc'))]
    report, predictions = _measure(program, model, rows, LIMITS)
    assert predictions[3] == [None, None, 2]
    assert report['witness']['decoded'] is None and report['sizes'][0]['invalid'] == 2
    assert report['costs']['exceptions'] == 2 and report['costs']['residuals'] == 3
    program['decoder'] = ['at', 1]
    report, _ = _measure(program, COPY, rows, LIMITS)
    assert report['reconstruction_failure'] and report['reconstructed'] == 1
    assert _return_time([0, 0], 4) is None
    assert _return_time([1, 0], 1) is None
    with pytest.raises(ValueError, match='permutation'):
        _destinations(dict(before=list('xy'), after=list('xx')))


def test_enforce_frozen_question_and_budget(monkeypatch):
    frozen, rows, extra = _source()
    frozen['question']['parent'] = 0
    with pytest.raises(ValueError, match='follow-up'):
        _evaluate(frozen, 'two', rows, extra)
    frozen['question'] = None
    assert not _evaluate(frozen, 'two', rows, extra)['passed']
    frozen['limits']['queries'] = 2 * frozen['stats']['queries']
    with pytest.raises(ValueError, match='query budget'):
        _evaluate(frozen, 'two', rows, extra)
    monkeypatch.setattr(packets, 'validation', lambda *_: pytest.fail('access before cap check'))
    with pytest.raises(ValueError, match='query budget'):
        score(frozen, 'two', 17)
