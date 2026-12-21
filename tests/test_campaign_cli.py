"""Exercise the campaign through separate processes across a checkpoint."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

from lakatos.discovery.campaign_store import Store


ROOT = Path(__file__).resolve().parents[1]
TRAIN = ['origin', 'fresh', 'persisted', 'switch', 'packet']


def _cli(*args, expected=0):
    result = subprocess.run(
        [sys.executable, '-X', 'utf8', 'tools/campaign.py', *args],
        cwd=ROOT, capture_output=True, encoding='utf8')
    assert result.returncode == expected, result.stdout + result.stderr
    return result.stderr if expected else json.loads(result.stdout)


def test_interrupted_campaign_reuses_only_earlier_development_definitions(tmp_path):
    db = tmp_path / 'interrupted campaign.db'
    paused = _cli('start', db, '--stop-after', '2')
    with Store.open(db) as store:
        assert store.count == 2
        policy = store.policy
        plan = policy['plan']
        assert len(plan) == 10
        assert paused['pending'] == [job['id'] for job in plan[2:]]
        assert [job['id'] for job in plan[:5]] == TRAIN
        assert all(job['stage'] == 'train' for job in plan[:5])
        assert all(job['stage'] == 'score' for job in plan[5:])
        origin, fresh = store.read('origin'), store.read('fresh')
        assert not fresh['dependencies']
        for job in plan[2:]:
            with pytest.raises(ValueError):
                store.read(job['id'])

    resumed = _cli('resume', db)
    assert _cli('inspect', db) == resumed
    with Store.open(db) as store:
        assert store.policy == policy and store.count == len(plan)
        assert store.read('origin') == origin and store.read('fresh') == fresh
        digest = store.digest
        assert resumed['digest'] == digest and not resumed['pending']
        for name in TRAIN:
            training = store.read(name)
            assert 'score' not in training
            assert all(e['event'] != 'evaluation' for e in training['events'])
            assert store.read('score-' + name)['score']['event'] == 'evaluation'
        persisted = store.read('persisted')
        assert persisted['training'] == fresh['training']
        assert (persisted['manifest']['configuration']['budget'] ==
                fresh['manifest']['configuration']['budget'])
        imported = {e['id']: e['measurement'] for e in persisted['events']
                    if e['event'] == 'measurement' and e['reused']}
        assert len(imported) == len(persisted['dependencies']) > 0
        for link in persisted['dependencies']:
            assert link['source'] == 'origin'
            definition = origin['frozen']['measurements'][link['origin']]
            assert imported[link['measurement']] == definition
        assert any(e['event'] == 'question' and e['question']['target'] in imported
                   for e in persisted['events'])

    assert _cli('replay', db, '--job', 'persisted')['verified'] == ['persisted']
    out = tmp_path / 'export'
    _cli('export', db, '--out', out)
    assert (out / 'report.md').read_text(encoding='utf8').strip()
    traces = (out / 'traces.jsonl').read_bytes().splitlines()
    assert [json.loads(line)['job'] for line in traces] == plan
    with Store.open(db) as store:
        assert store.digest == digest

    # A structurally valid database can still describe a different code revision.
    stale = tmp_path / 'stale.db'
    sources = policy['source_sha256']
    sources[next(iter(sources))] = '0' * 64
    with Store.create(stale, policy):
        pass
    assert 'sources changed' in _cli('resume', stale, expected=2)
    with Store.open(stale) as store:
        assert store.count == 0
