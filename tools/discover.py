"""Freeze structural searches, then run the separate public evaluation."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
if __name__ == '__main__':
    sys.path.insert(0, str(ROOT))

from tools.discovery_process import run_limited
from tools.discovery_comparison import compare


PYTHON = [getattr(sys, '_base_executable', sys.executable), '-I', '-S', '-B', '-X', 'utf8']
ENV = {'SystemRoot': os.environ['SystemRoot']} if os.name == 'nt' else {}
ADAPTER = 'tools/public_relations.py'
BOOT = 'tools/isolated_learner.py'
LEARNER = ('lakatos/fitter.py', 'lakatos/selection.py', 'lakatos/discovery/grammar.py',
           'lakatos/discovery/language.py', 'lakatos/discovery/search.py',
           'lakatos/discovery/normal.py', 'lakatos/discovery/fingerprints.py',
           'lakatos/discovery/macros.py')
SOURCES = (*LEARNER, BOOT, ADAPTER, 'tools/discover.py', 'tools/discovery_process.py',
           'tools/discovery_comparison.py', 'lakatos/__init__.py', 'lakatos/discovery/__init__.py')
PRESETS = {
    'smoke': dict(limits=dict(cost=10, depth=6, candidates=10_000, queries=20_000, steps=100_000),
                  seconds=60, memory_mib=512, stored_bytes=16 << 20),
    'research': dict(limits=dict(cost=11, depth=7, candidates=50_000, queries=100_000, steps=100_000),
                     seconds=300, memory_mib=1024, stored_bytes=64 << 20),
}
# (public split, allow generic pair construction)
CASES = {'standard': ('standard', True), 'renamed': ('renamed', True),
         'unrelated': ('unrelated', True), 'no-pairs': ('standard', False)}


def encode(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sources(names=SOURCES) -> dict:
    return {name: digest((ROOT / name).read_bytes()) for name in names}


def revision(names=SOURCES) -> dict:
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=ROOT).decode().strip()

    return dict(revision=git('rev-parse', 'HEAD'), dirty=bool(git('status', '--porcelain')),
                source_sha256=sources(names))


def install(directory: Path):
    """Only the fixed file list, no editable install, checkout or package startup code."""
    (directory / 'lakatos/discovery').mkdir(parents=True)
    for package in ('lakatos', 'lakatos/discovery'):
        (directory / package / '__init__.py').touch()
    for name in LEARNER:
        shutil.copyfile(ROOT / name, directory / name)
    shutil.copyfile(ROOT / BOOT, directory / 'start.py')


def freeze(events: list, config: dict, training_hash: str) -> dict:
    """A projection of the retained event stream, with full fit inputs by ID."""
    expected = sorted(['lakatos', 'lakatos.discovery'] +
                      [name[:-3].replace('/', '.') for name in LEARNER])
    if not events or events[0] != dict(event='isolation', modules=expected):
        raise ValueError('unexpected learner imports')
    if (len(events) < 3 or events[1]['event'] != 'registry' or
            events[1]['primitives'] != config['primitives'] or
            events[1]['pairs'] != config['pairs'] or events[1]['strategy'] != config['strategy']):
        raise ValueError('registry drift')
    if events[-1]['event'] != 'complete':
        raise ValueError(events[-1].get('reason', 'missing completion'))
    concepts, fits = [], []
    for event in events[2:-1]:
        row = event.copy()
        kind = row.pop('event')
        if kind == 'concept':
            if row['arity']:
                del row['values']  # preserved in the event stream
            concepts.append(row)
        elif kind == 'question':
            if 'reason' not in row:
                fits.append(row)
        elif kind != 'rejected':
            raise ValueError('unexpected event')
    stats = events[-1]['stats']
    limits = config['budget']['limits']
    promotions = events[-1].get('promotions', [])
    fingerprints = events[-1].get('fingerprints')
    if (config['strategy'] == 'optimized') != (fingerprints is not None):
        raise ValueError('strategy evidence mismatch')
    if (len(promotions) > 1 or (promotions and not fingerprints)
            or sum(len(p['programs']) for p in promotions) != stats['macro_programs']):
        raise ValueError('inconsistent promotion record')
    trees_and_questions = stats['candidates'] - stats['macro_programs']
    if (stats['candidates'] > limits['candidates'] or stats['queries'] > limits['queries'] or
            stats['queries'] != config['training_states'] or stats['action_queries'] != 0 or
            len(concepts) != stats['concepts'] or len(fits) != stats['fits'] or
            len(events) - 3 != trees_and_questions or
            stats['explored'] + stats['questions'] != trees_and_questions or
            stats['evaluated'] + stats['merged'] != len(concepts) or
            stats['pruned'] + len(concepts) != stats['explored'] or
            len(concepts) + len(fits) + stats['rejected'] != trees_and_questions):
        raise ValueError('inconsistent work counts')
    return dict(version=2, training_sha256=training_hash, limits=limits,
                promotions=promotions, fingerprints=fingerprints, strategy=config['strategy'],
                pairs=config['pairs'], concepts=concepts, fits=fits, stats=stats)


class BoundedRun:
    """One directory per attempt. All children share one work and storage envelope."""

    source_names = SOURCES

    def __init__(self, path: Path, manifest: dict):
        self.path = path.resolve()
        self.path.mkdir(parents=True)
        self.manifest = manifest
        self.config = manifest['configuration']
        budget = self.config['budget']
        self.metrics = {}
        self.files = {}
        self.remaining = budget['stored_bytes'] - 4096  # reserve for status and host metadata
        self.elapsed = 0.0
        self.started = time.monotonic()
        self.deadline = None

    def used_seconds(self):
        return self.elapsed + (time.monotonic() - self.started)

    def write(self, name: str, data: bytes):
        if len(data) > self.remaining:
            raise ValueError('stored_bytes')
        with (self.path / name).open('xb') as stream:
            stream.write(data)
        self.remaining -= len(data)
        self.files[name] = digest(data)

    def worker(self, name: str, command: list, cwd: Path, stdin: bytes = b'') -> bytes:
        budget = self.config['budget']
        seconds = budget['seconds'] - self.used_seconds()
        if self.deadline is not None:
            seconds = min(seconds, self.deadline - time.monotonic())
        if seconds <= 0:
            raise ValueError('wall_time')
        python, env = PYTHON, ENV
        seed = self.config.get('hash_seed')
        if seed is not None and name in ('inventory', 'learn'):
            # -I ignores PYTHONHASHSEED. Keep -S, disable user site, scrub
            # the environment, and remove the script directory at bootstrap.
            python = [PYTHON[0], '-s', *PYTHON[2:]]
            env = dict(ENV, PYTHONHASHSEED=str(seed))
        result = run_limited(python + command, cwd=cwd, env=env, stdin=stdin,
                             seconds=seconds, memory_mib=budget['memory_mib'],
                             output_bytes=self.remaining)
        self.metrics[name] = dict(seconds=result.elapsed, peak_bytes=result.peak_bytes,
                                  exit=result.returncode, stopped=result.stopped)
        if result.stopped or result.returncode:
            if result.stderr:
                self.write(name + '.stderr', result.stderr[:4096])
            if name == 'learn' and result.stdout:
                self.write('partial.jsonl', result.stdout[:self.remaining])
            raise ValueError(result.stopped or f'{name} exit {result.returncode}')
        if seed is not None and name in ('inventory', 'learn'):
            self.metrics[name]['hash_probe'] = int(result.stderr)
        return result.stdout.replace(b'\r\n', b'\n')

    def check_freeze(self):
        if sources(self.source_names) != self.manifest['source_sha256']:
            raise ValueError('source drift since freeze')
        for name, expected in self.files.items():
            if digest((self.path / name).read_bytes()) != expected:
                raise ValueError('artifact drift: ' + name)

    def status(self, state: str, reason: str = ''):
        info = dict(state=state, reason=reason[:512], seconds=self.elapsed,
                    platform=sys.platform, python=platform.python_version(), workers=self.metrics)
        (self.path / 'status.json').write_bytes(encode(info))


class Run(BoundedRun):
    def __init__(self, path: Path, case: str, budget: dict, snapshot: dict,
                 strategy: str = 'baseline', hash_seed=None):
        variant, pairs = CASES[case]
        config = dict(budget=budget, pairs=pairs, seed=0, randomness='none',
                      strategy=strategy, hash_seed=hash_seed,
                      split=variant, training=variant + '/development-v1',
                      evaluation=variant + '/public-v1', order='cost, arity, grammar order',
                      schema='exact affine over every unordered scalar pair',
                      scoring='exact behavioral equality', weights=None)
        attribution = dict(question_schema='programmer', question='runtime search',
                           representation='programmer', grammar='programmer',
                           construction='runtime search', parameters='runtime search',
                           fitter='existing library', observations='raw adapter',
                           evidence='public evaluator', proof=None,
                           macro_policy='programmer', macro_body='learned concept')
        super().__init__(path, dict(version=2, **snapshot, configuration=config,
                                    attribution=attribution, promotions=[], promotion_record='frozen.json'))

    def train(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary).resolve() / 'learner'
            if ROOT == directory or ROOT in directory.parents:
                raise ValueError('use temporary storage outside the checkout')
            raw = self.worker('train', [str(ROOT / ADAPTER), 'train', self.config['split']],
                              directory.parent)
            cases = json.loads(raw)
            self.write('training.json', encode(cases))
            install(directory)
            inventory = self.worker('inventory', ['start.py', '--inventory'], directory)
            self.config.update(primitives=json.loads(inventory), training_states=len(cases))
            self.manifest['configuration_sha256'] = digest(encode(self.config))
            self.write('manifest.json', encode(self.manifest))
            payload = encode(dict(cases=cases, limits=self.config['budget']['limits'],
                                  pairs=self.config['pairs'], strategy=self.config['strategy']))
            events = self.worker('learn', ['start.py'], directory, payload)
            if (self.metrics['inventory'].get('hash_probe') !=
                    self.metrics['learn'].get('hash_probe')):
                raise ValueError('hash seed changed during discovery')
        self.write('events.jsonl', events)
        frozen = freeze([json.loads(line) for line in events.splitlines()],
                        self.config, self.files['training.json'])
        self.write('frozen.json', encode(frozen))
        self.write('freeze.json', encode(self.files))
        self.check_freeze()
        print(self.path.name, 'frozen', self.files['frozen.json'], frozen['stats'], flush=True)

    def score(self) -> bool:
        self.check_freeze()
        with tempfile.TemporaryDirectory() as temporary:
            raw = self.worker('score', [str(ROOT / ADAPTER), 'score', self.config['split'],
                                        str(self.path / 'frozen.json')], Path(temporary))
        self.check_freeze()
        report = json.loads(raw)
        report.update(event='evaluation', frozen_sha256=self.files['frozen.json'])
        self.write('score.json', encode(report))
        print(self.path.name, 'scored', report['counts'], 'matches', report['matches'],
              'independent fits', report['handshakes'], flush=True)
        if not self.config['pairs']:
            return report['ablation_passed']
        return report['passed']


def campaign(output: Path, cases: list, budget: dict, train_only: bool,
             strategy: str = 'baseline', hash_seed=None) -> int:
    """Freeze the entire requested cohort before opening any evaluation split."""
    snapshot = revision()
    output.mkdir(parents=True)
    if strategy == 'compare':
        runs = [Run(output / mode / case, case, budget, snapshot, mode, hash_seed)
                for mode in ('baseline', 'optimized') for case in cases]
    else:
        runs = [Run(output / case, case, budget, snapshot, strategy, hash_seed) for case in cases]
    failed = False
    for stage in ('train',) if train_only else ('train', 'score'):
        for run in runs:
            run.started = time.monotonic()
            try:
                if stage == 'train':
                    run.train()
                    state = 'frozen'
                else:
                    state = 'pass' if run.score() else 'fail'
                    failed |= state == 'fail'
                if run.used_seconds() > budget['seconds']:
                    raise ValueError('wall_time')
                run.elapsed = run.used_seconds()
                run.status(state)
            except (OSError, ValueError, KeyError, RuntimeError, MemoryError) as exc:
                run.elapsed = run.used_seconds()
                run.status('incomplete', str(exc))
                print(run.path.name, 'incomplete', exc, file=sys.stderr)
                return 2
    if strategy == 'compare' and not train_only:
        comparisons = {case: compare(output / 'baseline' / case, output / 'optimized' / case)
                       for case in cases}
        (output / 'comparison.json').write_bytes(encode(comparisons))
        for case, result in comparisons.items():
            print(case, 'evaluations saved', result.get('evaluations_saved'), result['errors'])
            failed |= not result['passed']
    return int(failed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', choices=['suite', *CASES], default='suite')
    parser.add_argument('--preset', choices=PRESETS, default='smoke')
    parser.add_argument('--strategy', choices=['baseline', 'optimized', 'compare'],
                        default='baseline')
    parser.add_argument('--hash-seed', type=int, help='explicit CPython hash seed for learner replay')
    parser.add_argument('--out', type=Path, help='new directory, never overwrite a previous run')
    parser.add_argument('--train-only', action='store_true', help='development run, no scorer')
    args = parser.parse_args()
    if args.hash_seed is not None and not 1 <= args.hash_seed < 2**32:
        parser.error('hash seed must be between 1 and 4294967295')
    output = args.out or ROOT / '.runs' / f'discovery-{time.time_ns()}'
    if output.exists():
        parser.error('output already exists')
    print(output.resolve(), flush=True)
    return campaign(output, list(CASES) if args.case == 'suite' else [args.case],
                    PRESETS[args.preset], args.train_only, args.strategy, args.hash_seed)


if __name__ == '__main__':
    sys.exit(main())
