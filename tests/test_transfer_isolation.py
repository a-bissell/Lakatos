"""Exercise the real inquiry bootstrap with test-only access probes."""
import json

import pytest

from tools import discover, inquire, transfer_public


def _probe(tmp_path, statement):
    learner = tmp_path / 'isolated'
    inquire.install(learner)
    assert not (learner / 'tools').exists()
    # Replace the entry point in this disposable installation only. The
    # bootstrap calls main after closing the allowlist for source loading.
    with (learner / 'lakatos/discovery/inquiry.py').open('a', encoding='utf8') as f:
        f.write(f'\ndef main():\n    {statement}\n')
    run = discover.BoundedRun(tmp_path / 'run', dict(configuration=dict(
        budget=inquire.PRESETS['smoke'])))
    return run.worker('learn', ['start.py', '--inquiry'], learner)


@pytest.mark.parametrize('name', ['scorer', 'labels', 'seed'])
def test_private_file_canary(tmp_path, name):
    if name == 'scorer':
        path = inquire.ROOT / 'tools/transfer_scoring.py'
    else:
        path = tmp_path / 'evaluator' / name
        path.parent.mkdir()
        path.write_text('evaluator-only marker', encoding='utf8')
    assert path.is_file()
    with pytest.raises(ValueError, match='learn exit'):
        _probe(tmp_path, f'open({str(path)!r}, encoding="utf8").read()')
    error = (tmp_path / 'run/learn.stderr').read_bytes()
    assert b'PermissionError: learner file access denied' in error


def test_private_import_canary(tmp_path):
    with pytest.raises(ValueError, match='learn exit'):
        _probe(tmp_path, 'import tools.transfer_scoring')
    error = (tmp_path / 'run/learn.stderr').read_bytes()
    assert b'ImportError: learner dependency denied' in error


def test_parent_environment_canary(tmp_path, monkeypatch):
    monkeypatch.setenv('LAKATOS_PRIVATE_SEED', 'evaluator-only marker')
    output = _probe(tmp_path, 'print(json.dumps(sys.modules["os"].getenv("LAKATOS_PRIVATE_SEED")))')
    isolation, marker = map(json.loads, output.splitlines())
    assert isolation['event'] == 'isolation'
    assert marker is None


def test_raw_observation_boundary():
    from tools.transfer_protocol import batch

    rows = transfer_public.generate()[0][0]
    expected = batch(rows)
    assert len(expected) == 64
    for owner in (rows[0], rows[0]['before'], rows[0]['after']):
        owner['private_label'] = 'canary'
        with pytest.raises(ValueError):
            batch(rows)
        del owner['private_label']
    with pytest.raises(ValueError):
        batch(rows[:-1])

    # Change opaque spellings and pair enumeration without changing time.
    labels = {x: f'private-marker-{4-i}' for i, x in enumerate(rows[0]['before']['items'])}

    def rename(pairs):
        return [[labels[x], labels[y]] for x, y in reversed(pairs)]

    for row in rows:
        for state in (row['before'], row['after']):
            state['items'] = [labels[x] for x in state['items']]
            state['relation'] = rename(state['relation'])
        row['action'] = rename(row['action'])
    assert batch(rows) == expected
    assert 'private-marker' not in json.dumps(batch(rows))
    assert batch(rows[::-1]) == expected[::-1]


def test_learner_wire_fields_and_reuse_ablation():
    from tools.transfer_protocol import batch, payload

    rows = batch(transfer_public.generate()[0][0])
    prior = [dict(arity=0, width=1, predicate=['rel', ['var', 0], ['var', 0]])]
    full = payload(rows, 'agenda', prior)
    assert set(full) == {'rows', 'limits', 'policy', 'seed', 'knowledge'}
    assert full['rows'] == rows and full['knowledge'] == prior
    assert payload(rows, 'random', prior) == dict(full, policy='random')
    assert payload(rows, 'enumeration', prior) == dict(full, policy='cost')
    assert payload(rows, 'no_reuse', prior) == dict(full, knowledge=[])
    with pytest.raises(ValueError):
        payload(rows, 'agenda', [dict(prior[0], private_label='canary')])
