"""Only development data and mock evaluation reports reach these tests."""
import json

import pytest

from tools import inquire


SMOKE = inquire.PRESETS['smoke']


def load(path):
    return json.loads(path.read_bytes())


def test_isolated_action_replay(tmp_path):
    budget = dict(SMOKE, limits=dict(SMOKE['limits'], cost=7))
    snapshot = inquire.revision(inquire.SOURCES)
    a, b = [inquire.Run(tmp_path / name, 'synthetic', 11, 'agenda', budget, snapshot)
            for name in ('a', 'b')]
    for run in (a, b):
        run.train()
    assert a.files == b.files
    config = load(a.path / 'manifest.json')['configuration']
    frozen = load(a.path / 'frozen.json')
    assert config['training_sha256'] == frozen['training_sha256'] == a.files['training.json']
    assert config['training_transitions'] == frozen['stats']['queries'] == 64
    assert all(event['scope'] == 'sampled' for event in frozen['events'])
    events = [json.loads(row) for row in (a.path / 'events.jsonl').read_bytes().splitlines()]
    training = load(a.path / 'training.json')
    refuted = next(row for row in events if row['event'] == 'question' and
                   row['status'] == 'refuted' and row['question']['kind'] == 'conservation')
    refuted['witness']['transition'] = {}
    with pytest.raises(ValueError, match='witness outside training'):
        inquire.freeze(events, config, training)
    (a.path / 'training.json').write_text('[]')
    with pytest.raises(ValueError, match='artifact drift'):
        a.check_freeze()


def test_learner_cannot_load_answers(tmp_path):
    work = tmp_path / 'learner'
    inquire.install(work)
    assert not (work / inquire.SCORER).exists()
    assert not (work / inquire.ADAPTER).exists()
    with (work / 'lakatos/discovery/inquiry.py').open('a') as stream:
        stream.write(f'\nopen({str(inquire.ROOT / inquire.SCORER)!r}).read()\n')
    run = inquire.Run(tmp_path / 'trial', 'switch', 11, 'agenda', SMOKE, {})
    with pytest.raises(ValueError, match='inventory exit'):
        run.worker('inventory', ['start.py', '--inquiry', '--inventory'], work)
    assert 'denied' in (run.path / 'inventory.stderr').read_text()


def test_halted_worker_never_scores(tmp_path, monkeypatch):
    def unexpected(self):
        pytest.fail('score called on an incomplete cohort')

    monkeypatch.setattr(inquire.Run, 'score', unexpected)
    output = tmp_path / 'run'
    budget = dict(SMOKE, limits=dict(SMOKE['limits'], candidates=1))
    assert inquire.campaign(output, budget, False) == 2
    directory = output / 'switch' / '11' / 'agenda'
    status = load(directory / 'status.json')
    assert status['state'] == 'incomplete' and status['reason'] == 'candidates'
    assert (directory / 'events.jsonl').exists()
    assert not (directory / 'frozen.json').exists()


def mock_workers(output, monkeypatch, mismatch=False):
    scored = []

    def worker(self, name, command, cwd, stdin=b''):
        config = self.config
        if name == 'train':
            return inquire.encode([dict(raw=int(mismatch and config['policy'] == 'cost'))])
        if name == 'inventory':
            return b'{}'
        if name == 'learn':
            assert json.loads(stdin).keys() == {'rows', 'limits', 'seed', 'policy'}
            modules = ['lakatos', 'lakatos.discovery'] + [
                path[:-3].replace('/', '.') for path in (*inquire.discover.LEARNER, *inquire.EXTRA)]
            return b'\n'.join(map(inquire.encode, [
                dict(event='isolation', modules=sorted(modules)),
                dict(event='registry', registry={}),
                dict(event='complete', stats=dict(candidates=0, queries=1, measurements=0,
                                                  questions=0, rejected=0, promotions=0, rounds=0)),
            ]))
        assert name == 'score'
        assert len(list(output.rglob('freeze.json'))) == len(inquire.PLAN)
        scored.append(self.path)
        return inquire.encode(dict(
            case=config['split'], training_scope='sampled', scope='exhaustive',
            passed=config['policy'] == 'agenda', matches={},
            metrics=dict(unique_nontrivial=0, calls_to_first=None, redundant_questions=0,
                         false_claims=0, refuted=0)))

    monkeypatch.setattr(inquire.Run, 'worker', worker)
    return scored


def test_frozen_cohort_keeps_misses_and_controls_separate(tmp_path, monkeypatch):
    output = tmp_path / 'run'
    scored = mock_workers(output, monkeypatch)
    assert inquire.campaign(output, SMOKE, False) == 0
    summary = load(output / 'comparison.json')
    assert len(scored) == len(summary['results']) == 18
    assert sum(row['passed'] for row in summary['results']) == 8
    assert summary['switch_sums_across_seeds']['agenda']['calls_to_first'] == [None] * 5
    with pytest.raises(FileExistsError):
        inquire.campaign(output, SMOKE, False)


def test_unmatched_policy_inputs_stop_before_scoring(tmp_path, monkeypatch):
    output = tmp_path / 'run'
    scored = mock_workers(output, monkeypatch, mismatch=True)
    assert inquire.campaign(output, SMOKE, False) == 2
    assert load(output / 'status.json')['reason'] == 'unmatched scheduler inputs'
    assert not scored and not (output / 'comparison.json').exists()
