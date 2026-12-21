"""Compare three searches and their ablations on one frozen packet cohort."""
import argparse
import json
from pathlib import Path
import shutil
import sys
import tempfile
import time

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.discover import BOOT, ROOT, BoundedRun, digest, encode, revision


LEARNER = ('lakatos/discovery/representations.py', 'lakatos/discovery/coordinate_model.py',
           'lakatos/discovery/representation_search.py')
ADAPTER = 'tools/packet_universes.py'
SCORER = 'tools/representation_scoring.py'
SOURCES = (*LEARNER, BOOT, ADAPTER, SCORER, 'deck_sim.py', 'tools/represent.py',
           'tools/discover.py', 'tools/discovery_process.py', 'tools/discovery_comparison.py',
           'lakatos/__init__.py', 'lakatos/discovery/__init__.py')
CASES = ('two', 'three', 'two-renamed', 'three-renamed')
TRACKS = ('identity', 'supplied', 'composed')
ABLATIONS = ('no_division', 'no_supplied', 'neither')
SEED = 17
PRESETS = {
    name: dict(limits=dict(cost=32, depth=8, steps=4096, candidates=10_000 * scale,
                           queries=20_000 * scale, max_literal=6, max_offset=2,
                           max_iterations=32, max_horizon=32),
               seconds=60 * scale, memory_mib=512 * scale, stored_bytes=(16 << 20) * scale)
    for name, scale in [('smoke', 1), ('research', 2)]
}


def install(directory: Path):
    (directory / 'lakatos/discovery').mkdir(parents=True)
    for package in ('lakatos', 'lakatos/discovery'):
        (directory / package / '__init__.py').touch()
    for source in LEARNER:
        shutil.copyfile(ROOT / source, directory / source)
    shutil.copyfile(ROOT / BOOT, directory / 'start.py')


def _operations(node, depth):
    if (depth < 1 or type(node) is not list or not 1 <= len(node) <= 3
            or type(node[0]) is not str):
        raise ValueError('invalid representation tree')
    yield node[0]
    for child in node[1:]:
        if type(child) is not int:
            yield from _operations(child, depth-1)


def _audit(row, limits, positions):
    """Check track provenance from the wires, independently of learner labels."""
    enc, dec = row['encoder'], row.get('decoder')
    left = list(_operations(enc, limits['depth']))
    right = [] if dec is None else list(_operations(dec, limits['depth']))
    ops = set(left + right)
    if row['uses_division'] != bool(ops & {'quot', 'rem'}):
        raise ValueError('incorrect division attribution')
    if (row['status'] == 'lossless') != (dec is not None):
        raise ValueError('invalid decoder designation')
    if row['track'] == 'identity':
        if enc != ['tuple', ['x']] or dec != ['at', 0]:
            raise ValueError('invalid identity wiring')
    elif row['track'] == 'supplied':
        if (len(enc) != 2 or enc[0] != 'pos' or type(enc[1]) is not int or
                not 2 <= enc[1] <= limits['max_literal'] or dec != ['unpos', enc[1]]):
            raise ValueError('invalid supplied wiring')
    elif ops & {'pos', 'unpos'} or enc == ['tuple', ['x']]:
        raise ValueError('invalid composed wiring')
    if row['status'] == 'rejected':
        return
    cost = row['costs']
    parts = ('encoder', 'decoder', 'rule', 'constants', 'exceptions', 'residuals')
    if (any(type(cost[k]) is not int or cost[k] < 0 for k in parts) or
            cost['encoder'] != len(left) or cost['decoder'] != len(right) or
            cost['total'] != sum(cost[k] for k in parts) or
            cost['exceptions'] != positions - row['correct'] or
            bool(cost['exceptions']) != bool(cost['residuals']) or
            (dec is not None and row['reconstructed'] != positions)):
        raise ValueError('inconsistent training costs')


def freeze(events: list, config: dict) -> dict:
    expected = sorted(['lakatos', 'lakatos.discovery'] +
                      [name[:-3].replace('/', '.') for name in LEARNER])
    if not events or events[0] != dict(event='isolation', modules=expected):
        raise ValueError('unexpected learner imports')
    terminal = events[-1]
    if terminal['event'] != 'complete':
        raise ValueError(terminal.get('reason', 'missing completion'))
    if len(events) < 3 or events[1] != dict(event='registry', registry=config['registry']):
        raise ValueError('registry drift')
    programs = events[2:-1]
    limits = config['budget']['limits']
    stats, selected = terminal['stats'], terminal['selected']
    work = stats['decoder_programs']
    if type(work) is not int or work < 0:
        raise ValueError('invalid decoder count')
    for i, row in enumerate(programs):
        if (row['event'] != 'candidate' or type(row['id']) is not int or row['id'] != i or
                row['track'] not in TRACKS or row['status'] not in ('lossless', 'lossy', 'rejected') or
                type(row['uses_division']) is not bool or
                type(row['work']) is not int or row['work'] < 1):
            raise ValueError('invalid candidate')
        _audit(row, limits, config['training_positions'])
        work += row['work']
    if (stats['programs'] != len(programs) or work != stats['candidates'] or
            work > limits['candidates'] or stats['queries'] != config['training_positions'] or
            stats['queries'] > limits['queries']):
        raise ValueError('inconsistent work counts')
    if set(selected) != set(TRACKS + ABLATIONS):
        raise ValueError('incomplete comparison')
    for arm, i in selected.items():
        if (type(i) is not int or not 0 <= i < len(programs) or
                programs[i]['status'] != 'lossless' or
                (arm in TRACKS and programs[i]['track'] != arm) or
                (arm in ('no_division', 'neither') and programs[i]['uses_division']) or
                (arm in ('no_supplied', 'neither') and programs[i]['track'] == 'supplied')):
            raise ValueError('invalid selection')
    question = terminal['question']
    raw, winner = (programs[selected[key]]['costs'] for key in ('identity', 'composed'))
    eligible = winner['exceptions'] == 0 and winner['total'] < raw['total']
    if eligible != (question is not None):
        raise ValueError('question trigger disagrees with training evidence')
    if question is not None and (
            question['kind'] != 'first_return' or question['parent'] != selected['composed'] or
            type(question['horizon']) is not int or not 1 <= question['horizon'] <= limits['max_horizon']):
        raise ValueError('invalid question')
    return dict(terminal, version=4, programs=programs, limits=limits,
                training_sha256=config['training_sha256'])


class Run(BoundedRun):
    source_names = SOURCES

    def __init__(self, path: Path, case: str, budget: dict, snapshot: dict):
        config = dict(split=case, seed=SEED, budget=budget, tracks=TRACKS, ablations=ABLATIONS,
                      training=f'{case}/development-v1/{SEED}', evaluation=f'{case}/public-v1/{SEED}',
                      simulator_call='one observed position transition, shared by all searches')
        attribution = dict(grammar='programmer', supplied='programmer', identity='programmer',
                           composed='runtime search', parameters='runtime search',
                           question_schema='programmer', question='learned representation',
                           observations='raw adapter', evidence='public evaluator', proof=None)
        super().__init__(path, dict(version=4, **snapshot, configuration=config,
                                    attribution=attribution))

    def train(self):
        config = self.config
        limits = config['budget']['limits']
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary).resolve() / 'learner'
            if ROOT in directory.parents or ROOT == directory:
                raise ValueError('use temporary storage outside the checkout')
            rows = json.loads(self.worker('train', [str(ROOT / ADAPTER), config['split'],
                                                    str(SEED)], directory.parent))
            positions = sum(len(r['before']) for r in rows)
            if not 0 < positions <= limits['queries']:
                raise ValueError('queries')
            self.write('training.json', encode(rows))
            install(directory)
            command = ['start.py', '--represent']
            registry = json.loads(self.worker('inventory', [*command, '--inventory'], directory))
            config.update(registry=registry, training_positions=positions,
                          training_sha256=self.files['training.json'])
            self.manifest['configuration_sha256'] = digest(encode(config))
            self.write('manifest.json', encode(self.manifest))
            stream = self.worker('learn', command, directory, encode(dict(rows=rows, limits=limits)))
        self.write('events.jsonl', stream)
        frozen = freeze([json.loads(line) for line in stream.splitlines()], config)
        self.write('frozen.json', encode(frozen))
        self.write('freeze.json', encode(self.files))
        self.check_freeze()
        print(config['split'], 'frozen', frozen['stats'], frozen['selected'], flush=True)

    def score(self):
        self.check_freeze()
        command = [str(ROOT / SCORER), self.config['split'], str(SEED), str(self.path / 'frozen.json')]
        with tempfile.TemporaryDirectory() as temporary:
            report = json.loads(self.worker('score', command, Path(temporary)))
        self.check_freeze()
        report.update(event='evaluation', frozen_sha256=self.files['frozen.json'])
        self.write('score.json', encode(report))
        if (report['scope'] != 'exhaustive' or type(report['passed']) is not bool or
                not report['behavior_sha256']):
            raise ValueError('incomplete validation')
        queries = report['queries']
        total = self.config['training_positions'] + queries
        if type(queries) is not int or queries < 1 or total > self.config['budget']['limits']['queries']:
            raise ValueError('queries')
        summary = {arm: (m['correct'], m['positions'], m['costs']['total'])
                   for arm, m in report['metrics'].items()}
        print(self.config['split'], '(correct, positions, proxy units)', summary, flush=True)
        return dict(passed=report['passed'], behavior_sha256=report['behavior_sha256'],
                    metrics=report['metrics'], queries=total, score_sha256=self.files['score.json'])


def campaign(output: Path, budget: dict, train_only: bool) -> int:
    snapshot = revision(SOURCES)
    output.mkdir(parents=True)
    runs = [Run(output / case, case, budget, snapshot) for case in CASES]
    results = {}
    try:
        for stage in ('train',) if train_only else ('train', 'score'):
            for run in runs:
                run.started = time.monotonic()
                try:
                    if stage == 'train':
                        run.train()
                        state = 'frozen'
                    else:
                        result = results[run.config['split']] = run.score()
                        state = 'pass' if result['passed'] else 'fail'
                finally:
                    run.elapsed = run.used_seconds()
                if run.elapsed > budget['seconds']:
                    raise ValueError('wall_time')
                run.status(state)
            for run in runs:
                run.check_freeze()
                if run.config['registry'] != runs[0].config['registry']:
                    raise ValueError('inconsistent registries')
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, MemoryError) as exc:
        run.status('incomplete', str(exc))
        print(run.path, 'incomplete', exc, file=sys.stderr)
        return 2
    if train_only:
        return 0
    relabeling = {case: results[case]['behavior_sha256'] == results[case+'-renamed']['behavior_sha256']
                  for case in CASES if not case.endswith('-renamed')}
    passed = all(r['passed'] for r in results.values()) and all(relabeling.values())
    summary = dict(version=4, seed=SEED, results=results, relabeling=relabeling, passed=passed)
    (output / 'comparison.json').write_bytes(encode(summary))
    print('relabeling', relabeling, 'passed', passed)
    return int(not passed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preset', choices=PRESETS, default='smoke')
    parser.add_argument('--train-only', action='store_true', help='freeze without scoring')
    parser.add_argument('--out', type=Path, help='fresh directory for the four attempts')
    args = parser.parse_args()
    output = args.out or ROOT / '.runs' / f'represent-{time.time_ns()}'
    if output.exists():
        parser.error('output already exists')
    print(output.resolve(), flush=True)
    return campaign(output, PRESETS[args.preset], args.train_only)


if __name__ == '__main__':
    sys.exit(main())
