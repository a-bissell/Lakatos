"""Campaign definition reuse and pre-outcome selection on development rows."""
from copy import deepcopy

import pytest

from lakatos.discovery.inquiry import _plan, inquire
from lakatos.discovery.measurements import enumerate_measurements, parse_measurement
from tools.action_universes import development
from tools.inquire import PRESETS


LIMITS = dict(PRESETS['smoke']['limits'], measurement_limit=32)


def _events(rows, knowledge=None, **changes):
    return inquire(rows, dict(LIMITS, **changes), 'agenda', 11, knowledge=knowledge)


def _measurements(events):
    return [e for e in events if e['event'] == 'measurement']


def _questions(events):
    return {e['id']: e for e in events if e['event'] == 'question'}


def test_imported_programs_use_the_same_slots_and_are_asked_again():
    rows = development('synthetic', 11)
    events = _events(rows)
    repair = next(e for e in events if e.get('observation'))
    prior = _measurements(events)[repair['question']['target']]['measurement']
    new = development('synthetic', 23)
    cold = _events(new)
    warm = _events(new, [prior])
    assert cold[-1]['stats']['measurements'] == warm[-1]['stats']['measurements'] == 32
    assert warm[-1]['stats']['queries'] == cold[-1]['stats']['queries'] == len(new)
    measurements = _measurements(warm)
    assert measurements[0]['measurement'] == prior
    assert [m['reused'] for m in measurements] == [True] + [False]*31
    assert len({parse_measurement(m['measurement']) for m in measurements}) == 32
    assert any(e['question']['target'] == 0 for e in _questions(warm).values())
    assert warm == _events(new, [prior])


def test_old_results_cannot_be_smuggled_in_with_a_definition():
    rows = development('synthetic', 11)
    prior = list(enumerate_measurements())[-1].data()
    for knowledge in ([dict(prior, status='supported')], [prior, prior], [prior]*33, prior):
        with pytest.raises(ValueError):
            _events(rows, knowledge)
    with pytest.raises(ValueError):
        _events(rows, [prior], cost=7)
    with pytest.raises(ValueError):
        inquire(rows, PRESETS['smoke']['limits'], 'agenda', 11, knowledge=[prior])


def test_minimax_selection_can_skip_the_first_eligible_probe():
    plan = _plan([8, 9], {'r1': frozenset([8, 9]), 'r2': frozenset([8])})
    assert plan['choice'] == 9
    assert plan['worst_remaining'] == 2
    assert plan['predictions'] == dict(guard=True, always_change=False, r1=True, r2=False)


def test_intervention_can_kill_the_guard_but_cannot_affect_probe_selection():
    rows = development('synthetic', 11)
    questions = _questions(_events(rows))
    repair = next(e for e in questions.values() if e.get('observation'))
    parent, child = questions[repair['parent']], questions[repair['follow_up']]
    assert parent['question']['kind'] == 'conservation' and parent['status'] == 'refuted'
    assert child['question']['kind'] == 'sensitivity' and child['parent'] == parent['id']
    assert parent['witness'] == child['witness']
    assert child['cases'] == 48 and max(child['changes']) < 48
    assert repair['status'] == 'supported' and repair['scope'] == 'sampled'
    obs = repair['observation']
    i = obs['index']
    assert i >= 48 and rows[i] == obs['transition']
    assert obs['conserved'] and set(obs['predictions'].values()) == {False, True}

    altered = deepcopy(rows)
    row = altered[i]
    a, b = row['before']['relation'][0]
    row['action'] = [[a, b], [b, a]]
    row['after']['relation'] = [p for p in row['before']['relation'] if p not in row['action']]
    later = _questions(_events(altered))
    assert later[parent['id']] == parent
    assert later[child['id']] == child
    failed = later[repair['id']]
    assert failed['repair'] == repair['repair']
    assert failed['observation']['index'] == failed['witness']['index'] == i
    assert failed['observation']['predictions'] == obs['predictions']
    assert not failed['observation']['conserved'] and failed['status'] == 'refuted'
