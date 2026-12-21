"""Synthetic score records. No benchmark generator or evaluator is needed here."""
import json

import pytest

from tools.transfer_metrics import ARMS, markdown, pilot, summarize


def _records():
    for arm in ARMS:
        for i in range(15):
            family = ('a', 'b', 'null')[i // 5]
            hit = i < 6 and arm == 'agenda'
            finding = hit or i in (9, 10)
            failed = i in (10, 11)
            claims = ([dict(holds=True)] if finding else []) + ([dict(holds=False)] if failed else [])
            score = dict(concept=i < 7 if i < 10 else None, recovered=hit if i < 10 else None,
                         questions=5, valid=int(finding), false_claims=int(failed), claims=claims,
                         incidental=int(finding and not hit), theorem_promotions=0,
                         followups=int(i in (9, 10)), depth=2 if i == 9 else 0,
                         gain=12 if hit else 0, first=2 if hit else 4 if finding else None)
            yield dict(index=i, family=family, arm=arm, score=score, seconds=.5,
                       first_seconds=.125 if hit else .25 if finding else None,
                       candidates=21, queries=64, peak_bytes=1000+i if i < 14 else None)


def test_matched_micro_counts_and_wilson_intervals():
    rows = list(_records())
    summary = summarize(rows)
    assert json.loads(json.dumps(summary, allow_nan=False)) == summary == summarize(rows[::-1])
    a = summary['overall']['agenda']
    assert a['positives'] == 10 and a['nulls'] == 5
    assert a['concept'] == 7 and a['recovered'] == 6
    assert a['recovery_ci95'] == pytest.approx([.312674, .831820], abs=1e-6)
    assert a['null_false_claims'] == a['false_claims'] == 2
    assert a['null_supported'] == 3 and a['null_fdr'] == 2/3
    assert a['incidental'] == 2 and a['null_incidental'] == 1
    assert a['efficiency'] == 8/75 and a['findings'] == a['timed_findings'] == 8
    assert a['first'] == 2.5 and a['first_seconds'] == .15625
    assert a['seconds'] == 7.5 and a['peak_bytes'] == 1013
    assert a['gain'] == 72 and a['depth'] == 2
    assert a['queries'] == 15*64 and a['candidates'] == 15*21
    assert summary['families']['b']['agenda']['recovered'] == 1
    assert summary['families']['null']['agenda']['recovery_ci95'] is None
    assert summary['families']['a']['agenda']['recovery_ci95'][1] == pytest.approx(1)
    assert summary['overall']['random']['recovery_ci95'][0] == pytest.approx(0)
    report = markdown(summary)
    assert '6/10 (31.3%–83.2%)' in report and '2/3 (66.7%)' in report
    assert '[records.json](records.json)' in report


def test_zero_denominators_are_not_reported_as_success():
    rows = list(_records())
    for row in rows:
        if row['index'] < 10:
            continue
        row.update(first_seconds=None, peak_bytes=None, family='a|b')
        row['score'].update(valid=0, incidental=0, questions=0, first=None,
                            false_claims=0, followups=0, claims=[])
    summary = summarize(rows)
    group = summary['families']['a|b']['agenda']
    for key in ('first_seconds', 'first', 'efficiency', 'null_fdr', 'peak_bytes'):
        assert group[key] is None
    assert '0/0 (—)' in markdown(summary) and 'a&#124;b' in markdown(summary)


def test_pilot_checks_agenda_positives_and_all_agenda_promotions():
    rows = list(_records())
    assert pilot(rows)['indicators'] == dict(recovery=True, withheld=None,
                                             followup=True, no_theorems=True)
    result = pilot(rows, withheld=['b'])
    assert result['followups'] == 1 and result['withheld_recovered'] == 1
    assert all(result['indicators'].values())
    agenda = {r['index']: r['score'] for r in rows if r['arm'] == 'agenda'}
    agenda[5].update(recovered=False, incidental=1)
    agenda[9]['followups'] = 0
    agenda[14]['theorem_promotions'] = 1
    assert not any(pilot(rows, ['b'])['indicators'].values())
    with pytest.raises(ValueError):
        pilot(rows, ['unknown'])


@pytest.mark.parametrize('fault', ['missing', 'duplicate', 'arm', 'case', 'null', 'concept',
                                   'family', 'one family', 'counts', 'first', 'time'])
def test_invalid_design_cannot_receive_indicators(fault):
    rows = list(_records())
    if fault == 'missing':
        rows.pop()
    elif fault == 'duplicate':
        rows[-1] = rows[0]
    elif fault == 'arm':
        rows[-1]['arm'] = 'other'
    elif fault == 'case':
        rows[0]['index'] = True
    elif fault == 'null':
        rows[0]['score'].update(concept=None, recovered=None)
    elif fault == 'concept':
        rows[0]['score']['concept'] = False
    elif fault == 'family':
        rows[0]['family'] = 'other'
    elif fault == 'one family':
        for r in rows:
            r['family'] = 'only'
    elif fault == 'counts':
        rows[0]['score']['false_claims'] = 1
    elif fault == 'first':
        rows[0]['score']['first'] = 0
    elif fault == 'time':
        rows[0]['seconds'] = float('nan')
    for fn in (summarize, pilot):
        with pytest.raises(ValueError):
            fn(rows)
