"""Checkpoint and replay a bounded public discovery campaign."""
import argparse
import json
from pathlib import Path
import sys
import time

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lakatos.discovery.campaign_store import Store
from tools.campaign_tasks import execute, policy, verify_policy
from tools.discover import encode


SOAKS = {'ten-minutes': (600, 1 << 30), 'day': (86400, 16 << 30)}


def inspect(store):
    frozen = store.policy
    plan = frozen['plan']
    summaries = []
    for task in plan[:store.count]:
        key = task['id']
        data = store.read(key)
        if task['stage'] == 'train':
            summaries.append(dict(job=key, stats=data['frozen']['stats'],
                                  reused=len(data['dependencies'])))
        else:
            report = data['score']
            summaries.append(dict(job=key, passed=report['passed'], scope=report['scope'],
                                  metrics=report['metrics'].get('composed', report['metrics'])))
    return dict(revision=frozen['revision'], digest=store.digest, completed=store.count,
                pending=[job['id'] for job in plan[store.count:]], results=summaries)


def advance(store, *, stop_after=None, deadline=None):
    frozen = store.policy
    remaining = frozen['plan'][store.count:]
    for task in remaining[:stop_after]:
        if deadline is not None and time.monotonic() >= deadline:
            return
        payload, metrics = execute(store, frozen, task, deadline)
        store.append(task, payload, metrics)


def replay(store, job=None):
    """Regenerate observations and decisions, excluding timing and memory from equality."""
    frozen = store.policy
    tasks = [t for t in frozen['plan'][:store.count] if job is None or t['id'] == job]
    if not tasks:
        raise ValueError('no matching committed jobs')
    for task in tasks:
        result, _ = execute(store, frozen, task)
        if encode(result) != encode(store.read(task['id'])):
            raise ValueError('replay mismatch in ' + task['id'])
    return dict(verified=[t['id'] for t in tasks], digest=store.digest)


def soak(directory, preset):
    """Repeat the frozen plan in independent DBs. Keep a final partial checkpoint."""
    seconds, cap = SOAKS[preset]
    directory.mkdir(parents=True, exist_ok=False)
    frozen = policy()
    start = time.monotonic()
    deadline = start + seconds
    reference = None
    total = completed = peak = 0
    log = directory / 'progress.jsonl'
    while time.monotonic() < deadline:
        if total + frozen['stored_bytes'] > cap:
            raise ValueError('soak stored_bytes')
        db = directory / f'trial-{completed:06d}.db'
        with Store.create(db, frozen) as trial:
            try:
                advance(trial, deadline=deadline)
            except ValueError as exc:
                if str(exc) != 'wall_time' or time.monotonic() < deadline - 0.1:
                    raise
            n = trial.count
        # Exercise the recovery path on every trial, including the last one.
        with Store.open(db) as trial:
            if trial.count != n:
                raise ValueError('checkpoint recovery mismatch')
            for job in frozen['plan'][:n]:
                peak = max(peak, trial.resources(job['id'])['peak_bytes'] or 0)
            if n == len(frozen['plan']):
                reference = reference or trial.digest
                if trial.digest != reference:
                    raise ValueError('soak semantic drift')
                completed += 1
            with log.open('ab') as stream:
                stream.write(encode(dict(db=db.name, jobs=n, digest=trial.digest,
                                         seconds=time.monotonic()-start)) + b'\n')
            total += db.stat().st_size
            if n < len(frozen['plan']):
                break
    if not completed:
        raise ValueError('no completed trials')
    result = dict(preset=preset, complete=completed, digest=reference,
                  partial_jobs=n if n < len(frozen['plan']) else None,
                  peak_bytes=peak, database_bytes=total, seconds=time.monotonic()-start)
    (directory / 'summary.json').write_bytes(encode(result))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ('start', 'resume', 'inspect', 'replay', 'export', 'soak'):
        cmd = sub.add_parser(name)
        cmd.add_argument('path', type=Path, help='database file or a new directory for soak')
        if name in ('start', 'resume'):
            cmd.add_argument('--stop-after', type=int, help='pause after this many new checkpoints')
        elif name == 'export':
            cmd.add_argument('--out', required=True, type=Path)
        elif name == 'replay':
            cmd.add_argument('--job', help='replay just one committed job')
        elif name == 'soak':
            cmd.add_argument('--preset', choices=SOAKS, default='ten-minutes')
    args = parser.parse_args()
    if getattr(args, 'stop_after', None) is not None and args.stop_after < 1:
        parser.error('--stop-after must be positive')
    try:
        if args.command == 'soak':
            result = soak(args.path, args.preset)
        else:
            if args.command == 'start':
                args.path.parent.mkdir(parents=True, exist_ok=True)
                db = Store.create(args.path, policy())
            else:
                db = Store.open(args.path)
            with db:
                if args.command in ('replay', 'resume'):
                    verify_policy(db.policy)
                if args.command == 'replay':
                    result = replay(db, args.job)
                elif args.command == 'export':
                    from tools.campaign_report import export
                    result = dict(report=str(export(db, args.out)))
                else:
                    if args.command != 'inspect':
                        advance(db, stop_after=args.stop_after)
                    result = inspect(db)
        print(json.dumps(result, sort_keys=True))
        return 0
    except KeyboardInterrupt:
        print('Interrupted. Resume from the last committed checkpoint.', file=sys.stderr)
        return 130
    except (ValueError, OSError, RuntimeError, KeyError, TypeError, MemoryError) as exc:
        print('Campaign incomplete:', exc, file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
