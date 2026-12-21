"""Development controls. The final public split is reserved for the scorer."""
from collections import Counter
from itertools import combinations
import json
import subprocess
import sys

import pytest

from lakatos.discovery.grammar import enumerate_integers
from lakatos.discovery.language import parse, validate
from lakatos.discovery.search import Limits, _fit, discover
from tools import discover as driver


RAW = [{'items': [], 'relation': []}, {'items': ['x'], 'relation': []},
       {'items': ['x', 'y'], 'relation': [['y', 'x']]},
       {'items': ['p', 'q', 'r'], 'relation': [['q', 'p'], ['q', 'r']]}]


def test_cost_order_scope_and_deterministic_replay():
    grammar = list(enumerate_integers(10, True))
    costs = [e.cost for _, e in grammar]
    assert costs == sorted(costs) and len(grammar) == len(set(grammar))
    for arity, e in grammar:
        assert validate(e, arity) == 'int'
        assert parse(e.dumps(), arity) == e
    events = list(discover(RAW, Limits()))
    assert events == list(discover(RAW, Limits()))
    assert events[-1]['event'] == 'complete'
    stats = events[-1]['stats']
    assert stats['queries'] == len(RAW) and not stats['action_queries']
    assert stats['candidates'] == len(grammar) + stats['questions']
    assert stats['rejected'] + stats['fits'] + stats['concepts'] == stats['candidates']
    scalar = {e['id']: e['values'] for e in events if e['event'] == 'concept' and not e['arity']}
    questions = [e for e in events if e['event'] == 'question']
    assert [(e['left'], e['right']) for e in questions] == list(combinations(scalar, 2))
    assert {'inconsistent', 'constant', 'identical observations'} <= {
        e.get('reason') for e in questions}
    for row in questions:
        if row.get('reason') == 'inconsistent':
            x, y = scalar[row['left']], scalar[row['right']]
            i, j, k = row['witness']
            assert (x[j]-x[i])*(y[k]-y[i]) != (x[k]-x[i])*(y[j]-y[i])


@pytest.mark.parametrize('limits,reason', [
    (Limits(queries=1), 'queries'), (Limits(candidates=2), 'candidates'),
    (Limits(steps=1), 'interpreter step limit'), (Limits(cost=2, candidates=6), 'candidates'),
])
def test_resource_exhaustion_keeps_partial_record(limits, reason):
    records = list(discover(RAW, limits))
    assert records[-1]['event'] == 'incomplete' and records[-1]['reason'] == reason
    stats = records[-1]['stats']
    assert stats['candidates'] <= limits.candidates and stats['queries'] <= limits.queries
    assert not any(row['event'] == 'complete' for row in records)


@pytest.mark.parametrize('args', [dict(cost=True), dict(depth=0), dict(steps=-1), dict(cost=17)])
def test_limits_reject_bad_values(args):
    with pytest.raises(ValueError):
        Limits(**args)


def test_budget_ending_on_last_pair_is_complete():
    records = list(discover(RAW, Limits(cost=2, candidates=7)))
    assert records[-1]['event'] == 'complete'
    assert records[-1]['stats']['questions'] == 1
    assert Counter(row['event'] for row in records)['rejected'] == 4


def test_exact_fractional_affine_fit():
    assert _fit([1, 3, 5], [2, 1, 0]) == dict(slope='-1/2', intercept='5/2')
    assert _fit([1, 3, 5], [2, 1, 1])['reason'] == 'inconsistent'


def test_supervisor_does_not_import_learner():
    subprocess.run([sys.executable, '-S', '-c',
                    "import sys, tools.discover; assert 'lakatos' not in sys.modules"],
                   cwd=driver.ROOT, check=True)


def test_isolated_replay_and_freeze_integrity(tmp_path, monkeypatch):
    monkeypatch.setenv('PYTHONPATH', str(driver.ROOT))
    monkeypatch.setenv('ANSWER_KEY', 'must not be transmitted')
    assert 'ANSWER_KEY' not in driver.ENV and 'PYTHONPATH' not in driver.ENV
    snapshot = driver.revision()
    a, b = [driver.Run(tmp_path / x, 'unrelated', driver.PRESETS['smoke'], snapshot)
            for x in ('a', 'b')]
    for run in (a, b):
        run.train()
        run.check_freeze()
    assert a.files == b.files
    manifest = json.loads((a.path / 'manifest.json').read_bytes())
    assert manifest['configuration_sha256'] == driver.digest(driver.encode(manifest['configuration']))
    assert manifest['version'] == 2 and manifest['attribution']['proof'] is None
    assert not manifest['promotions']
    assert set(json.loads((a.path / 'freeze.json').read_bytes())) == {
        'manifest.json', 'events.jsonl', 'frozen.json', 'training.json'}
    (a.path / 'frozen.json').write_text('{}')
    with pytest.raises(ValueError, match='artifact drift'):
        a.score()


@pytest.mark.parametrize('leak', ['import', 'file'])
@pytest.mark.parametrize('hash_seed', [None, 17])
def test_injected_answer_dependency_fails_in_real_process(tmp_path, leak, hash_seed):
    work = tmp_path / 'learner'
    driver.install(work)
    inventory = {p.relative_to(work).as_posix() for p in work.rglob('*') if p.is_file()}
    assert inventory == {*driver.LEARNER, 'start.py', 'lakatos/__init__.py',
                         'lakatos/discovery/__init__.py'}
    answer = tmp_path / 'answers.py'
    answer.write_text('answer = 42')
    # Even an absolute path accidentally wired into learner code must fail.
    injection = 'import answers' if leak == 'import' else f'open({str(answer)!r}).read()'
    with (work / 'lakatos/discovery/search.py').open('a') as file:
        file.write('\n' + injection + '\n')
    runner = driver.Run(tmp_path / 'trial', 'standard', driver.PRESETS['smoke'],
                        driver.revision(), 'optimized', hash_seed)
    payload = driver.encode(dict(cases=RAW, limits={}, pairs=True, strategy='optimized'))
    with pytest.raises(ValueError, match='learn exit'):
        runner.worker('learn', ['start.py'], work, payload)
    assert 'denied' in (runner.path / 'learn.stderr').read_text()
    assert not (runner.path / 'frozen.json').exists()


def test_incomplete_work_never_reaches_scorer(tmp_path, monkeypatch):
    def unexpected(self):
        pytest.fail('score called on an incomplete search')

    monkeypatch.setattr(driver.Run, 'score', unexpected)
    smoke = driver.PRESETS['smoke']
    budget = dict(smoke, limits=dict(smoke['limits'], candidates=1))
    output = tmp_path / 'campaign'
    assert driver.campaign(output, ['standard'], budget, False) == 2
    directory = output / 'standard'
    status = json.loads((directory / 'status.json').read_bytes())
    assert status['state'] == 'incomplete' and status['reason'] == 'candidates'
    assert (directory / 'events.jsonl').exists()
    assert not (directory / 'frozen.json').exists()
    with pytest.raises(FileExistsError):
        driver.campaign(output, ['standard'], budget, False)
