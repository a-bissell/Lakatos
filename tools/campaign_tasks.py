"""Run the existing isolated discovery workers against a frozen campaign plan."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import time

from tools import discover, inquire, represent
from tools.discover import digest, encode


SOURCES = tuple(sorted(set(inquire.SOURCES + represent.SOURCES + (
    'lakatos/discovery/campaign_store.py', 'tools/campaign_tasks.py', 'tools/campaign.py'))))
VERSION = 1
MAX_PENDING = 10


def _action(name, case, seed, width, knowledge=None):
    smoke = inquire.PRESETS['smoke']
    budget = dict(smoke, limits=dict(smoke['limits'], measurement_limit=width))
    return dict(id=name, stage='train', kind='action', case=case, seed=seed, policy='agenda',
                budget=budget, knowledge=knowledge)


def _plan():
    # Prior construction is a separate, charged job. Both comparison arms
    # then pay for the same second batch and the same number of definitions.
    train = [_action('origin', 'synthetic', 11, 478),
             _action('fresh', 'synthetic', 23, 64),
             _action('persisted', 'synthetic', 23, 64, 'origin'),
             _action('switch', 'switch', 11, 478),
             dict(id='packet', stage='train', kind='packet', case='three',
                  seed=represent.SEED, budget=represent.PRESETS['smoke'], knowledge=None)]
    score = [dict(id='score-'+j['id'], stage='score', source=j['id']) for j in train]
    if len(train) + len(score) > MAX_PENDING:
        raise ValueError('campaign queue full')
    return train + score


def _registry(module, flag):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        learner = work / 'learner'
        module.install(learner)
        run = discover.BoundedRun(work / 'inventory',
                                  dict(configuration=dict(budget=module.PRESETS['smoke'])))
        return json.loads(run.worker('inventory', ['start.py', flag, '--inventory'], learner))


def policy(snapshot=None):
    """Commit splits, grammar, scoring rules and dependencies before any experiments."""
    if snapshot is None:
        snapshot = discover.revision(SOURCES)
    registries = dict(action=_registry(inquire, '--inquiry'),
                      packet=_registry(represent, '--represent'))
    return dict(**snapshot, version=VERSION, registries=registries, plan=_plan(),
                max_pending=MAX_PENDING, stored_bytes=16 << 20, prior_limit=16,
                reuse='first distinct targets of supported development questions, in order',
                schedule='FIFO, all training before any independent evaluation')


def verify_policy(frozen):
    if frozen['version'] != VERSION or frozen['source_sha256'] != discover.sources(SOURCES):
        raise ValueError('campaign version or sources changed')
    # A later documentation commit may have the same executable sources.
    snapshot = {key: frozen[key] for key in ('revision', 'dirty', 'source_sha256')}
    if encode(policy(snapshot)) != encode(frozen):
        raise ValueError('campaign policy changed')


def _library(source, cap):
    """Export only executable definitions. No evidence or evaluation crosses this seam."""
    seen = {}
    for event in source['frozen']['events']:
        if event['event'] == 'question' and event['status'] == 'supported':
            i = event['question']['target']
            seen[i] = source['frozen']['measurements'][i]
            if len(seen) == cap:
                break
    return seen


def _training(run, job, frozen, read):
    prior = job['knowledge']
    library = {}
    if job['kind'] == 'action':
        if prior:
            library = _library(read(prior), frozen['prior_limit'])
        run.train(knowledge=list(library.values()))
    else:
        run.train()
    config = run.config
    if config['registry'] != frozen['registries'][job['kind']]:
        raise ValueError('campaign registry changed')
    training = json.loads((run.path / 'training.json').read_bytes())
    events = [json.loads(line) for line in (run.path / 'events.jsonl').read_bytes().splitlines()]
    result = json.loads((run.path / 'frozen.json').read_bytes())
    dependencies = []
    imported = [event for event in events if event.get('reused')]
    if [e['measurement'] for e in imported] != list(library.values()):
        raise ValueError('unbound reuse')
    for e, origin in zip(imported, library):
        dependencies.append(dict(measurement=e['id'], source=prior, origin=origin))
    if prior:
        baseline = read('fresh')
        other = baseline['manifest']['configuration']
        if (training != baseline['training'] or config['budget'] != other['budget'] or
                config['seed'] != other['seed'] or config['policy'] != other['policy']):
            raise ValueError('unmatched comparison arms')
    return dict(training=training, events=events, frozen=result, manifest=run.manifest,
                dependencies=dependencies)


def _scoring(run, job, source, train_resources):
    # Rehydrate the exact immutable output. The scorer cannot update training.
    run.config = source['manifest']['configuration']
    run.elapsed = train_resources['seconds']
    run.write('frozen.json', encode(source['frozen']))
    run.score()
    report = json.loads((run.path / 'score.json').read_bytes())
    if job['kind'] == 'action':
        count = source['frozen']['stats']['queries'] + report['counts']['transitions']
        if count > job['budget']['limits']['queries']:
            raise ValueError('queries')
    return dict(score=report)


def execute(store, frozen, task, deadline=None):
    """Compute one checkpoint. Interruptions discard only this private workspace."""
    if task['stage'] == 'score':
        job = next(j for j in frozen['plan'] if j['id'] == task['source'])
        if store.count < sum(j['stage'] == 'train' for j in frozen['plan']):
            raise ValueError('training cohort is not frozen')
    else:
        job = task
    fn = inquire.Run if job['kind'] == 'action' else represent.Run
    snapshot = {k: frozen[k] for k in ('revision', 'dirty', 'source_sha256')}
    start = time.monotonic()
    with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
        args = (job['seed'], job['policy']) if job['kind'] == 'action' else ()
        run = fn(Path(tmp) / 'attempt', job['case'], *args, job['budget'], snapshot)
        run.source_names = SOURCES
        if deadline is not None:
            run.deadline = deadline
        run.check_freeze()
        if task['stage'] == 'train':
            payload = _training(run, job, frozen, store.read)
        else:
            key = task['source']
            payload = _scoring(run, job, store.read(key), store.resources(key))
        run.check_freeze()
        if run.used_seconds() > job['budget']['seconds']:
            raise ValueError('wall_time')
        peak = max((m['peak_bytes'] or 0 for m in run.metrics.values()), default=0)
        metrics = dict(seconds=time.monotonic()-start, peak_bytes=peak or None, workers=run.metrics)
    return payload, metrics
