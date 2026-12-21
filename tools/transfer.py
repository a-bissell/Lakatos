"""Register, train and replay the Phase 6 study. This command never opens a scoring key."""
import argparse
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import discover, inquire
from tools.campaign_tasks import _library, _registry
from tools.discover import digest, encode
from tools.transfer_protocol import (ARMS, BUDGET, CONTRACT, DESIGN, METRICS, N, PRIOR_LIMIT,
                                     SEED, VERSION, inputs, load, payload, save)


SOURCES = tuple(sorted(set(inquire.SOURCES + (
    'tools/campaign_tasks.py', 'tools/transfer.py', 'tools/transfer_protocol.py',
    'tools/transfer_public.py', 'tools/transfer_scoring.py', 'tools/transfer_metrics.py',
    'tools/transfer_evaluate.py'))))
JOBS = [(index, arm) for index in range(N) for arm in ARMS]
ATTRIBUTION = dict(grammar='programmer', schemas='programmer', weights='programmer',
                   representation='supplied raw symmetric relation and toggle',
                   prior='supported development targets, charged in registration',
                   question='runtime search', construction='runtime search',
                   parameters='runtime search', refuter='existing library',
                   repair='existing library', evidence='separate evaluator', proof=None)


def _plan(snapshot, registry, origin, files):
    library = _library(dict(frozen=origin), PRIOR_LIMIT)
    if not library:
        raise ValueError('no reusable development definitions')
    return dict(version=VERSION, **snapshot, registry=registry, contract=CONTRACT,
                design=DESIGN, metrics=METRICS, seed=SEED, budget=BUDGET, arms=ARMS,
                jobs=JOBS, attribution=ATTRIBUTION, origin_files=files,
                origin=dict(batch='synthetic', seed=11, width=478, stats=origin['stats']),
                prior=[dict(source=i, measurement=m) for i, m in library.items()],
                reuse='first distinct supported development targets, up to 16 in question order, '
                      'charged inside the 64 slots in all arms except no_reuse')


def register(directory):
    """Freeze the development prior before acquiring study cases or any evaluator key."""
    snapshot = discover.revision(SOURCES)
    if snapshot['dirty']:
        raise ValueError('use a clean checkout for registration')
    directory.mkdir(parents=True)
    budget = dict(BUDGET, limits=dict(BUDGET['limits'], measurement_limit=478))
    prior = inquire.Run(directory / 'origin', 'synthetic', 11, 'agenda', budget, snapshot)
    prior.source_names = SOURCES
    with redirect_stdout(io.StringIO()):
        prior.train(knowledge=[])
    prior.elapsed = prior.used_seconds()
    prior.status('complete')
    plan = _plan(snapshot, prior.config['registry'], load(prior.path / 'frozen.json'), prior.files)
    return dict(plan_sha256=save(directory / 'plan.json', plan), revision=plan['revision'],
                definitions=len(plan['prior']), prior_candidates=plan['origin']['stats']['candidates'])


def _files(path, names):
    result = {}
    for name in names:
        file = path / name
        if file.stat().st_size > BUDGET['stored_bytes']:
            raise ValueError('oversize frozen artifact')
        result[name] = digest(file.read_bytes())
    return result


def registration(directory):
    plan = load(directory / 'plan.json')
    if plan['dirty'] is not False or plan['source_sha256'] != discover.sources(SOURCES):
        raise ValueError('unfrozen or changed source')
    prior = directory / 'origin'
    files = _files(prior, ('training.json', 'manifest.json', 'events.jsonl', 'frozen.json', 'freeze.json'))
    manifest = load(prior / 'manifest.json')
    snapshot = {k: manifest[k] for k in ('revision', 'dirty', 'source_sha256')}
    expected = _plan(snapshot, manifest['configuration']['registry'], load(prior / 'frozen.json'), files)
    if encode(expected) != encode(plan):
        raise ValueError('changed registration or prior')
    return plan


def public(plan, directory):
    """Generate an openly designed rehearsal, with answers in a separate artifact."""
    from tools.transfer_public import SEED as public_seed, generate
    cases, keys = zip(*generate())
    directory.mkdir(parents=True)
    plan_id = digest(encode(plan))
    key = dict(plan_sha256=plan_id, cases_sha256=digest(encode(cases)), keys=keys,
               kind='public-development', withheld=[])
    key_id = save(directory / 'answers.json', key)
    training = dict(plan_sha256=plan_id, key_sha256=key_id, cases=cases)
    return dict(input_sha256=save(directory / 'training.json', training),
                key_sha256=key_id, public_seed=public_seed)


def _job(plan, case, arm, path):
    message = payload(case, arm, [e['measurement'] for e in plan['prior']])
    run = discover.BoundedRun(path, dict(source_sha256=plan['source_sha256'],
                                        configuration=dict(budget=plan['budget'],
                                                           registry=plan['registry'])))
    run.source_names = SOURCES
    try:
        with tempfile.TemporaryDirectory() as tmp:
            learner = Path(tmp).resolve() / 'learner'
            if discover.ROOT in learner.parents:
                raise ValueError('use a temporary directory outside the checkout')
            inquire.install(learner)
            stream = run.worker('learn', ['start.py', '--inquiry'], learner, encode(message))
        run.write('events.jsonl', stream)
        events = [json.loads(line) for line in stream.splitlines()]
        frozen = inquire.freeze(events, run.config, message['rows'])
        _check_prior(events, frozen, message['knowledge'])
        run.write('frozen.json', encode(frozen))
        run.check_freeze()
        if run.used_seconds() > BUDGET['seconds']:
            raise ValueError('wall_time')
    except (Exception, KeyboardInterrupt) as exc:
        run.elapsed = run.used_seconds()
        run.status('incomplete', str(exc))
        raise
    return run.files, run.metrics['learn']


def _check_prior(events, frozen, prior):
    imported = [e for e in events if e.get('reused')]
    if ([e['measurement'] for e in imported] != prior
            or [e['id'] for e in imported] != list(range(len(prior)))
            or frozen['measurements'][:len(prior)] != prior
            or frozen['stats']['measurements'] != BUDGET['limits']['measurement_limit']):
        raise ValueError('unmatched definition budget or unbound dependency')


def train(plan, data, directory):
    cases = inputs(data, digest(encode(plan)))
    if _registry(inquire, '--inquiry') != plan['registry']:
        raise ValueError('changed learner registry')
    directory.mkdir(parents=True)
    input_id = save(directory / 'training.json', data)
    hashes, resources = [], []
    for index, arm in JOBS:
        files, metrics = _job(plan, cases[index], arm, directory / f'{index:02}-{arm}')
        hashes.append(files)
        resources.append(metrics)
    # Host telemetry stays outside semantic equality. Seal only a complete cohort.
    host_id = save(directory / 'host.json', resources)
    seal = dict(input_sha256=input_id, jobs=hashes)
    seal_id = save(directory / 'seal.json', seal)
    receipt = dict(seal_sha256=seal_id, host_sha256=host_id, jobs=len(hashes))
    save(directory / 'receipt.json', receipt)
    return receipt


def cohort(plan, directory):
    """Check every artifact before allowing an evaluator to read private data."""
    data = load(directory / 'training.json')
    cases = inputs(data, digest(encode(plan)))
    seal = load(directory / 'seal.json')
    host = load(directory / 'host.json')
    if (type(seal) is not dict or seal.keys() != {'input_sha256', 'jobs'}
            or seal['input_sha256'] != digest(encode(data))
            or len(seal['jobs']) != len(JOBS) or len(host) != len(JOBS)):
        raise ValueError('incomplete or mismatched cohort')
    if load(directory / 'receipt.json') != dict(seal_sha256=digest(encode(seal)),
                                                host_sha256=digest(encode(host)), jobs=len(JOBS)):
        raise ValueError('changed host data or cohort receipt')
    for (index, arm), expected, entry in zip(JOBS, seal['jobs'], host):
        path = directory / f'{index:02}-{arm}'
        actual = _files(path, ('events.jsonl', 'frozen.json'))
        if actual != expected or entry['exit'] != 0 or entry['stopped'] is not None:
            raise ValueError('unsealed or changed trial')
        frozen = load(path / 'frozen.json')
        if (frozen['training_sha256'] != digest(encode(cases[index]))
                or frozen['limits'] != BUDGET['limits']):
            raise ValueError('trial split or budget mismatch')
        events = [json.loads(line) for line in (path / 'events.jsonl').read_bytes().splitlines()]
        if encode(inquire.freeze(events, plan, cases[index])) != encode(frozen):
            raise ValueError('events do not match frozen decisions')
        prior = [] if arm == 'no_reuse' else [m['measurement'] for m in plan['prior']]
        _check_prior(events, frozen, prior)
    return data, seal, host


def replay(plan, directory):
    data, seal, _ = cohort(plan, directory)
    with tempfile.TemporaryDirectory() as tmp:
        fresh = train(plan, data, Path(tmp) / 'replay')
        if fresh['seal_sha256'] != digest(encode(seal)):
            raise ValueError('replay mismatch in ordered events or frozen decisions')
    return dict(verified=len(JOBS), seal_sha256=fresh['seal_sha256'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ('register', 'public', 'train', 'replay'):
        command = commands.add_parser(name)
        command.add_argument('registration', type=Path)
        if name == 'train':
            command.add_argument('training', type=Path)
        if name != 'register':
            command.add_argument('directory', type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'register':
            result = register(args.registration)
        else:
            plan = registration(args.registration)
            if args.command == 'train':
                result = train(plan, load(args.training), args.directory)
            elif args.command == 'public':
                result = public(plan, args.directory)
            else:
                result = replay(plan, args.directory)
        print(json.dumps(result, sort_keys=True))
    except (ValueError, RuntimeError, OSError, KeyError, TypeError, IndexError,
            RecursionError, MemoryError) as exc:
        print('Study incomplete:', exc, file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
