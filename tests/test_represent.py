"""Process boundary and cohort checks. Evaluation reports are synthetic."""
import json

import pytest

from tools import represent


SMOKE = represent.PRESETS['smoke']


def load(path):
    return json.loads(path.read_bytes())


@pytest.fixture(scope='module')
def training(tmp_path_factory):
    run = represent.Run(tmp_path_factory.mktemp('training') / 'trial', 'two', SMOKE,
                        represent.revision(represent.SOURCES))
    run.train()
    return run


def test_freeze_checks_wiring_and_training_trigger(training):
    stream = (training.path / 'events.jsonl').read_bytes().splitlines()
    for changes, message in [
            ({'uses_division': False}, 'division'),
            ({'encoder': ['pos', 2], 'uses_division': False}, 'composed'),
            ({'decoder': ['fold', ['unpos', 2]]}, 'composed')]:
        events = [json.loads(line) for line in stream]
        events[2+events[-1]['selected']['composed']].update(changes)
        with pytest.raises(ValueError, match=message):
            represent.freeze(events, training.config)
    events = [json.loads(line) for line in stream]
    events[-1]['question'] = None
    with pytest.raises(ValueError, match='question trigger'):
        represent.freeze(events, training.config)
    for arm, wire, replacement in [('supplied', 'decoder', ['at', 0]),
                                   ('identity', 'encoder', ['tuple', ['lit', 3]])]:
        events = [json.loads(line) for line in stream]
        events[2+events[-1]['selected'][arm]][wire] = replacement
        with pytest.raises(ValueError, match=arm):
            represent.freeze(events, training.config)


def test_isolated_packet_search(tmp_path):
    run = represent.Run(tmp_path / 'trial', 'two', SMOKE, represent.revision(represent.SOURCES))
    run.train()
    run.check_freeze()
    frozen = load(run.path / 'frozen.json')
    config = load(run.path / 'manifest.json')['configuration']
    assert config['training_sha256'] == frozen['training_sha256'] == run.files['training.json']
    assert config['training_positions'] == frozen['stats']['queries']
    assert set(frozen['selected']) == set(represent.TRACKS + represent.ABLATIONS)
    events = [json.loads(line) for line in (run.path / 'events.jsonl').read_bytes().splitlines()]
    for arm, wrong in [('composed', 'supplied'), ('neither', 'supplied'),
                       ('no_supplied', 'supplied'), ('no_division', 'composed')]:
        events[-1]['selected'] = dict(frozen['selected'], **{arm: frozen['selected'][wrong]})
        with pytest.raises(ValueError, match='selection'):
            represent.freeze(events, config)
    events[-1]['selected'] = frozen['selected']
    events[-1]['stats']['candidates'] -= 1
    with pytest.raises(ValueError, match='work counts'):
        represent.freeze(events, config)
    (run.path / 'frozen.json').write_bytes(b'{}')
    with pytest.raises(ValueError, match='artifact drift'):
        run.check_freeze()


def test_leaky_packet_learner_is_blocked(tmp_path):
    directory = tmp_path / 'learner'
    represent.install(directory)
    staged = {p.relative_to(directory).as_posix() for p in directory.rglob('*.py')}
    assert staged == {*represent.LEARNER, 'start.py', 'lakatos/__init__.py',
                      'lakatos/discovery/__init__.py'}
    with (directory / 'lakatos/discovery/representation_search.py').open('a') as stream:
        stream.write(f'\nopen({str(represent.ROOT / represent.SCORER)!r}).read()\n')
    run = represent.Run(tmp_path / 'trial', 'two', SMOKE, {})
    with pytest.raises(ValueError, match='inventory exit'):
        run.worker('inventory', ['start.py', '--represent', '--inventory'], directory)
    assert 'denied' in (run.path / 'inventory.stderr').read_text()


def test_candidate_budget_exhaustion_retains_incomplete_result(tmp_path):
    budget = dict(SMOKE, limits=dict(SMOKE['limits'], candidates=1))
    output = tmp_path / 'campaign'
    assert represent.campaign(output, budget, True) == 2
    case = output / represent.CASES[0]
    assert load(case / 'status.json')['reason'] == 'candidates'
    assert (case / 'events.jsonl').exists() and not (case / 'frozen.json').exists()


def mock_cohort(output, monkeypatch, training, *, drift=False, mismatch=False, queries=5):
    scored = []

    def worker(self, name, command, cwd, stdin=b''):
        case = self.config['split']
        if name == 'train':
            return (training.path / 'training.json').read_bytes()
        if name == 'inventory':
            return represent.encode(training.config['registry'])
        if name == 'learn':
            payload = json.loads(stdin)
            assert payload.keys() == {'rows', 'limits'} and payload['limits'] == SMOKE['limits']
            if drift and case == represent.CASES[-1]:
                (output / represent.CASES[0] / 'events.jsonl').write_bytes(b'')
            return (training.path / 'events.jsonl').read_bytes()
        assert name == 'score'
        assert len(list(output.rglob('freeze.json'))) == len(represent.CASES)
        scored.append(case)
        key = case if mismatch else case.split('-')[0]
        return represent.encode(dict(passed=True, scope='exhaustive', metrics={}, queries=queries,
                                     behavior_sha256=represent.digest(key.encode())))

    monkeypatch.setattr(represent.Run, 'worker', worker)
    return scored


@pytest.mark.parametrize('mismatch', [False, True])
def test_comparison_requires_relabeling_agreement(tmp_path, monkeypatch, training, mismatch):
    output = tmp_path / 'campaign'
    scored = mock_cohort(output, monkeypatch, training, mismatch=mismatch)
    assert represent.campaign(output, SMOKE, False) == int(mismatch)
    assert tuple(scored) == represent.CASES
    summary = load(output / 'comparison.json')
    assert summary['relabeling'] == dict(two=not mismatch, three=not mismatch)
    expected = training.config['training_positions'] + 5
    assert all(r['queries'] == expected for r in summary['results'].values())
    with pytest.raises(FileExistsError):
        represent.campaign(output, SMOKE, False)


def test_drift_stops_entire_cohort_before_validation(tmp_path, monkeypatch, training):
    output = tmp_path / 'campaign'
    scored = mock_cohort(output, monkeypatch, training, drift=True)
    assert represent.campaign(output, SMOKE, False) == 2
    assert not scored and not (output / 'comparison.json').exists()


def test_training_and_evaluation_share_query_cap(tmp_path, monkeypatch, training):
    output = tmp_path / 'campaign'
    mock_cohort(output, monkeypatch, training, queries=SMOKE['limits']['queries'])
    assert represent.campaign(output, SMOKE, False) == 2
    status = load(output / represent.CASES[0] / 'status.json')
    assert status['state'] == 'incomplete' and status['reason'] == 'queries'
