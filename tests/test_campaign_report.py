"""Report projections use only committed rows, including failures and stopping points."""
import json
import re

import pytest

from lakatos.discovery.campaign_store import Store
from tools.campaign_report import export


def _policy():
    jobs = [dict(id=name, case='example', stage='train', kind='action', seed=seed,
                 knowledge=prior) for name, seed, prior in
            [('previous', 2, None), ('cold', 4, None), ('warm', 4, 'previous')]]
    jobs.append(dict(id='ordered', case='sample', stage='train', kind='packet', seed=7))
    return dict(revision='example', stored_bytes=1 << 20, plan=jobs + [
        dict(id='score-' + j['id'], stage='score', source=j['id']) for j in jobs])


def _action():
    definition = dict(arity=0, width=1, predicate=['rel', ['var', 0], ['var', 0]])
    events = [
        dict(event='question', id=3, question=dict(kind='conservation', target=0),
             status='refuted', witness=dict(index=4, before=[3], after=[2])),
        dict(event='question', id=4, question=dict(kind='sensitivity', target=0), parent=3),
        dict(event='question', id=5, question=dict(kind='conditional_repair', target=0,
             predicate=dict(left=1, op='eq', right=None)), status='supported', parent=3,
             follow_up=4, observation=dict(index=9, before=[1], after=[1]))]
    return dict(events=events, measurements=[dict(definition, width=2), definition],
                limits=dict(candidates=50, queries=12, measurement_limit=6, rounds=2),
                stats=dict(candidates=13, queries=12))


def _payload(job):
    if job['stage'] == 'score':
        if job['source'] == 'ordered':
            return dict(score=dict(scope='exhaustive', stress=dict(correct=0, positions=5),
                                   metrics=dict(composed=dict(id=0, correct=8, positions=8)),
                                   downstream=dict(periods=[dict(size=8, observed=3, composed=3)])))
        return dict(score=dict(scope='exhaustive', metrics=dict(unique_nontrivial=1),
                    counterexamples=[dict(id=4, reason='no change')], counts=dict(transitions=20),
                    claims=[dict(id=5, positives=10, exclusions=10, failures=0)],
                    matches=dict(conditional_repair=[5])))
    frozen = _action() if job['kind'] == 'action' else dict(
        stats=dict(candidates=5, queries=4), selected=dict(composed=0),
        programs=[dict(id=0, encoder=['tuple', ['x']])])
    deps = [dict(measurement=0, source='previous', origin=0)] if job.get('knowledge') else []
    return dict(training=[job['seed']], dependencies=deps, manifest=dict(attribution={}),
                frozen=frozen, events=[])


def test_reproducible_report_preserves_evidence_and_links(tmp_path):
    policy = _policy()
    with Store.create(tmp_path / "unit's campaign.db", policy) as store:
        for job in policy['plan']:
            store.append(job, _payload(job), dict(seconds=0.01, peak_bytes=1 << 20))
        first = export(store, tmp_path / 'a')
        other = export(store, tmp_path / 'b')
        assert first.read_bytes() == other.read_bytes()
        with pytest.raises(FileExistsError):
            export(store, first.parent)
        report = first.read_text(encoding='utf8')
        for phrase in ('Q3', 'Q4', 'Q5', 'row 9', 'Fresh 1 vs persisted 1',
                       'reused M0', '0 failures', '0/5', '1.0 MiB', store.digest):
            assert phrase in report
        links = re.findall(r'\]\(([^)]+)\)', report)
        assert links and all((first.parent / url).is_file() for url in links)
        trace = json.loads((first.parent / 'trace-3.json').read_bytes())
        assert "unit''s campaign.db" in trace['replay'][0]
        assert trace['replay'][1].endswith("--job 'score-warm'")
        assert trace['score']['counterexamples'][0]['reason'] == 'no change'
        records = (first.parent / 'traces.jsonl').read_bytes().splitlines()
        assert [json.loads(row) for row in records] == [
            dict(job=j, payload=_payload(j)) for j in policy['plan']]


def test_interrupted_report_does_not_claim_validation(tmp_path):
    policy = _policy()
    with Store.create(tmp_path / 'partial.db', policy) as store:
        job = policy['plan'][0]
        data = _payload(job)
        data['frozen']['events'] = []
        store.append(job, data, dict(seconds=1, peak_bytes=None))
        report = export(store, tmp_path / 'out').read_text(encoding='utf8')
        assert 'Interrupted' in report and 'pending' in report and 'unknown' in report
        assert 'score-previous' not in report and 'unique validated' not in report
