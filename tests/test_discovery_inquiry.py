"""Exercise the learner directly on development data only."""
from copy import deepcopy

import pytest

from lakatos.discovery.inquiry import _description, inquire
from lakatos.discovery.language import LimitError
from lakatos.discovery.measurements import enumerate_measurements
from tools.action_universes import development
from tools.inquire import PRESETS


LIMITS = dict(PRESETS['smoke']['limits'], cost=7)


def test_guard_lengths_are_independent_of_measurement_ids():
    assert len(_description(None)) == 1
    assert all(len(_description(m)) == m.cost for m in enumerate_measurements())


def _questions(events, kind):
    return [e for e in events if e['event'] == 'question' and e['question']['kind'] == kind]


def test_witness_drives_followup_and_sampled_repair():
    rows = development('synthetic', 11)
    events = inquire(rows, LIMITS, 'agenda', 11)
    promotions = {e['parent'] for e in events if e['event'] == 'promotion'}
    repair, = _questions(events, 'conditional_repair')
    assert repair['status'] == 'supported' and repair['id'] in promotions
    assert repair['positives'] == repair['exclusions'] == 32
    assert all(e.get('scope', 'sampled') == 'sampled' for e in events)
    history = repair['repair']['history']
    assert all(step['scope'] == 'sampled' for step in history)
    parent = next(e for e in _questions(events, 'conservation') if e['id'] == repair['parent'])
    assert parent['status'] == 'refuted' and parent['id'] not in promotions
    witness = parent['witness']
    assert witness == history[0]['witness']
    assert witness['transition'] == rows[witness['index']]
    child, = [e for e in _questions(events, 'sensitivity') if e['parent'] == parent['id']]
    assert child['question']['target'] == parent['question']['target'] == repair['question']['target']
    assert witness['index'] in child['changes'] and child['id'] in promotions
    assert all(i < 48 for step in history for i in step['choices'])
    assert all(e['duplicate'] and e['status'] == 'abstained'
               for e in _questions(events, 'periodicity'))
    assert any(e.get('reason') == 'insufficient coverage' for e in events)


def test_tail_can_kill_but_cannot_refit_a_repair():
    rows = development('synthetic', 11)
    original, = _questions(inquire(rows, LIMITS, 'agenda', 11), 'conditional_repair')
    row = deepcopy(next(r for r in rows if all(a != b for a, b in r['before']['relation'])))
    a, b = row['before']['relation'][0]
    row['action'] = [[a, b], [b, a]]
    row['after']['relation'] = [p for p in row['before']['relation'] if p not in row['action']]
    rows[-1] = row
    events = inquire(rows, LIMITS, 'agenda', 11)
    failed, = _questions(events, 'conditional_repair')
    assert failed['question'] == original['question'] and failed['repair'] == original['repair']
    assert failed['status'] == 'refuted' and failed['witness']['index'] == len(rows)-1
    assert not any(e['event'] == 'promotion' and e['parent'] == failed['id'] for e in events)


def test_affine_question_predicts_new_states_then_meets_refuter():
    items = list('abcdef')
    rows = []
    for i in list(range(3))*4:
        marks = [[x, x] for x in items[:i]]
        delta = [[a, b] for a, b in zip(items, items[1:i+2])]
        delta += [[b, a] for a, b in delta]
        rows.append(dict(before=dict(items=items, relation=marks), action=delta,
                         after=dict(items=items, relation=marks+delta)))
    def supported():
        return [e for e in _questions(inquire(rows, LIMITS, 'cost', 2), 'dependence')
                if e['status'] == 'supported']

    claim, = supported()
    assert claim['model'] == dict(slope='1', intercept='1')
    assert claim['cases'] == len(rows) and claim['scope'] == 'sampled'
    rows[-1] = dict(before=rows[-1]['before'], action=[], after=rows[-1]['before'])
    assert not supported()


def test_null_abstains_and_invalid_capabilities_are_rejected():
    rows = development('null', 11)
    events = inquire(rows, LIMITS, 'random', 5)
    assert events[-1]['stats']['promotions'] == events[-1]['stats']['questions'] == 0
    for key in ('candidates', 'queries', 'steps'):
        with pytest.raises(LimitError):
            inquire(rows, dict(LIMITS, **{key: 1}), 'random', 5)
    for invalid in [dict(rows[0], label='hint'), dict(rows[0], action=[['tu', 'tu']])]:
        with pytest.raises(ValueError):
            inquire([invalid, *rows[1:]], LIMITS, 'random', 5)
