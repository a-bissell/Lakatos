"""Phase 6 wiring checks use public inputs, with no study results or private fixtures."""
from copy import deepcopy

import pytest

from tools import transfer, transfer_evaluate as evaluator
from tools.discover import digest, encode
from tools.transfer_protocol import BUDGET, inputs, load, save


@pytest.fixture(scope='module')
def example(tmp_path_factory):
    path = tmp_path_factory.mktemp('inputs') / 'public'
    plan = {'test': 'unscored protocol'}
    transfer.public(plan, path)
    return plan, load(path / 'training.json'), load(path / 'answers.json')


def test_key_commitment_and_full_design(example):
    plan, data, answers = example
    assert len(inputs(data, digest(encode(plan)))) == 15
    evaluator.validate_study(data, answers)
    changed = deepcopy(answers)
    changed['keys'][0]['family'] = 'new'
    with pytest.raises(ValueError, match='changed evaluator key'):
        evaluator.validate_study(data, changed)
    with pytest.raises(ValueError, match='changed evaluator key'):
        evaluator.validate_study(dict(data, cases=data['cases'][::-1]), answers)
    with pytest.raises(ValueError, match='mismatched study inputs'):
        inputs(data, 'other')
    with pytest.raises(ValueError, match='mismatched study inputs'):
        inputs(dict(data, seed=19), data['plan_sha256'])


def test_repetitions_do_not_enlarge_sample(example):
    _, data, answers = example
    cases = deepcopy(data['cases'])
    cases[2] = cases[0][::-1]
    with pytest.raises(ValueError, match='duplicate training batch'):
        inputs(dict(data, cases=cases), data['plan_sha256'])
    repeated = deepcopy(answers)
    repeated['keys'][1] = repeated['keys'][0]
    with pytest.raises(ValueError, match='duplicate tables'):
        evaluator.validate_study(dict(data, key_sha256=digest(encode(repeated))), repeated)


def test_cannot_mark_public_cases_as_withheld(example):
    _, data, answers = example
    wrong = dict(answers, withheld=[answers['keys'][0]['family']])
    with pytest.raises(ValueError, match='withheld'):
        evaluator.validate_study(dict(data, key_sha256=digest(encode(wrong))), wrong)


def test_swapped_plants_fail_even_with_a_matching_commitment(example):
    _, data, answers = example
    wrong = deepcopy(answers)
    keys = wrong['keys']
    keys[0], keys[5] = keys[5], keys[0]
    with pytest.raises(ValueError, match='invariant on training batch'):
        evaluator.validate_study(dict(data, key_sha256=digest(encode(wrong))), wrong)


def test_reject_bad_plant_without_changing_denominator(example):
    _, data, answers = example
    wrong = deepcopy(answers)
    wrong['keys'][3]['target']['values'][0][0] = -1
    with pytest.raises(ValueError, match='infeasible case 3'):
        evaluator.validate_study(dict(data, key_sha256=digest(encode(wrong))), wrong)


def test_no_key_access_before_freeze(example, tmp_path, monkeypatch):
    plan, data, _ = example
    key = tmp_path / 'missing-private-key'
    real = evaluator.load

    def refuse(path):
        assert path != key
        return real(path)

    monkeypatch.setattr(evaluator, 'load', refuse)
    input_id = save(tmp_path / 'training.json', data)
    with pytest.raises(FileNotFoundError, match='seal.json'):
        evaluator.evaluate(plan, tmp_path, key, tmp_path / 'report')
    n = len(transfer.JOBS)
    host = [dict(exit=0, stopped=None)] * n
    host_id = save(tmp_path / 'host.json', host)
    seal_id = save(tmp_path / 'seal.json', dict(input_sha256=input_id, jobs=[{}] * n))
    save(tmp_path / 'receipt.json', dict(seal_sha256=seal_id, host_sha256=host_id, jobs=n))
    first = tmp_path / '00-agenda'
    first.mkdir()
    save(first / 'events.jsonl', {})
    save(first / 'frozen.json', {})
    with pytest.raises(ValueError, match='changed trial'):
        evaluator.evaluate(plan, tmp_path, key, tmp_path / 'report')
    host[0]['seconds'] = 3
    (tmp_path / 'host.json').write_bytes(encode(host))
    with pytest.raises(ValueError, match='changed host'):
        evaluator.evaluate(plan, tmp_path, key, tmp_path / 'report')
    assert not (tmp_path / 'report').exists()


def test_empty_duplicate_and_oversized_json(tmp_path):
    path = tmp_path / 'test.json'
    for corrupt in (b'', b'{"a":2,"a":1}'):
        path.write_bytes(corrupt)
        with pytest.raises(ValueError):
            load(path)
    with pytest.raises(ValueError, match='oversize'):
        load(path, limit=3)


def test_isolated_job_replays_without_answers(example, tmp_path):
    from tools import discover, inquire
    from tools.campaign_tasks import _registry

    _, data, _ = example
    case = data['cases'][0]
    prior = [dict(source=0, measurement=dict(
        arity=0, width=1, predicate=['rel', ['var', 0], ['var', 0]]))]
    plan = dict(prior=prior, registry=_registry(inquire, '--inquiry'), budget=BUDGET,
                source_sha256=discover.sources(transfer.SOURCES))
    first, second = (transfer._job(plan, case, 'agenda', tmp_path / name)[0]
                     for name in ('first', 'second'))
    assert first == second
    frozen = load(tmp_path / 'first' / 'frozen.json')
    assert frozen['stats']['measurements'] == 64
    assert frozen['measurements'][0] == prior[0]['measurement']
    assert frozen['stats']['queries'] == 64
    assert all(event['scope'] == 'sampled' for event in frozen['events'])
    plan['source_sha256'] = {}
    with pytest.raises(ValueError, match='source drift'):
        transfer._job(plan, case, 'agenda', tmp_path / 'drift')
    assert load(tmp_path / 'drift' / 'status.json')['state'] == 'incomplete'


def test_registration_requires_clean_source(tmp_path, monkeypatch):
    monkeypatch.setattr(transfer.discover, 'revision', lambda _: dict(dirty=True))
    with pytest.raises(ValueError, match='clean checkout'):
        transfer.register(tmp_path / 'plan')
    assert not (tmp_path / 'plan').exists()
