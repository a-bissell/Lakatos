"""Freeze the full action-question campaign before evaluating any policy."""
import argparse
import json
from pathlib import Path
import shutil
import sys
import tempfile
import time

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import discover
from tools.discover import ROOT, digest, encode, revision


ADAPTER = 'tools/action_universes.py'
SCORER = 'tools/action_scoring.py'
EXTRA = ('lakatos/protocols.py', 'lakatos/refuter.py', 'lakatos/repair.py',
         'lakatos/discovery/measurements.py', 'lakatos/discovery/agenda.py',
         'lakatos/discovery/inquiry.py')
SOURCES = (*discover.SOURCES, *EXTRA, ADAPTER, SCORER, 'tools/inquire.py')
SEEDS = (11, 23, 37, 53, 71)
POLICIES = ('agenda', 'random', 'cost')
CONTROLS = ('renamed', 'synthetic', 'null')
PLAN = ([('switch', seed, policy) for seed in SEEDS for policy in POLICIES] +
        [(case, SEEDS[0], 'agenda') for case in CONTROLS])
PRESETS = {
    name: dict(limits=dict(cost=16, depth=8, steps=100_000, candidates=10_000 * scale,
                           queries=20_000 * scale, pilot=8, rounds=20 * scale,
                           guards=6, max_period=3),
               seconds=60 * scale, memory_mib=512 * scale, stored_bytes=(16 << 20) * scale)
    for name, scale in [('smoke', 1), ('research', 2)]
}


def install(directory: Path):
    discover.install(directory)
    for name in EXTRA:
        shutil.copyfile(ROOT / name, directory / name)


def freeze(events: list, config: dict, training: list) -> dict:
    """Bind question lineage and sampled witnesses to the original observations."""
    expected = sorted(['lakatos', 'lakatos.discovery'] +
                      [name[:-3].replace('/', '.') for name in (*discover.LEARNER, *EXTRA)])
    if not events or events[0] != dict(event='isolation', modules=expected):
        raise ValueError('unexpected learner imports')
    if events[-1]['event'] != 'complete':
        raise ValueError(events[-1].get('reason', 'missing completion'))
    if len(events) < 3 or events[1] != dict(event='registry', registry=config['registry']):
        raise ValueError('registry drift')
    limits, stats = config['budget']['limits'], events[-1]['stats']
    measurements, retained, questions = [], [], {}
    candidates = calls = rejected = rounds = 0
    promoted = set()
    for row in events[2:-1]:
        kind = row['event']
        if kind in ('measurement', 'proposal', 'rejected'):
            candidates += 1
            rejected += kind == 'rejected' or 'reason' in row
            if kind == 'measurement':
                if row['id'] != len(measurements):
                    raise ValueError('invalid measurement id')
                measurements.append(row['measurement'])
            continue
        if kind not in ('question', 'promotion') or row['scope'] != 'sampled':
            raise ValueError('unexpected event or training scope')
        parent = questions.get(row.get('parent'))
        if kind == 'question':
            if (row['id'] in questions or (row.get('parent') is not None and not parent)
                    or not calls <= row['calls'] <= len(training)):
                raise ValueError('invalid question record')
            calls = row['calls']
            questions[row['id']] = row
            rounds += parent is None
            if row['question']['kind'] == 'conservation' and row['status'] == 'refuted':
                witness = row['witness']
                index = witness['index']
                if not 0 <= index < len(training) or witness['transition'] != training[index]:
                    raise ValueError('witness outside training')
        elif (not parent or parent['status'] != 'supported' or row['status'] != 'empirical'
              or row['parent'] in promoted):
            raise ValueError('unsupported promotion')
        else:
            promoted.add(row['parent'])
        retained.append(row)
    if (stats['candidates'] != candidates or candidates > limits['candidates'] or
            stats['queries'] != len(training) or len(training) > limits['queries'] or
            stats['rounds'] != rounds or rounds > limits['rounds'] or
            stats['rejected'] != rejected or stats['promotions'] != len(promoted) or
            stats['measurements'] != len(measurements) or stats['questions'] != len(questions)):
        raise ValueError('inconsistent work counts')
    return dict(version=3, limits=limits, measurements=measurements, events=retained,
                training_sha256=digest(encode(training)), stats=stats)


class Run(discover.BoundedRun):
    source_names = SOURCES

    def __init__(self, path: Path, case: str, seed: int, policy: str, budget: dict, snapshot: dict):
        config = dict(budget=budget, split=case, seed=seed, policy=policy,
                      training=f'{case}/development-v1/{seed}', evaluation=f'{case}/public-v1',
                      training_scope='sampled', simulator_call='one observed transition')
        attribution = dict(question_schema='programmer', question='runtime search',
                           representation='programmer', grammar='programmer',
                           construction='runtime search', parameters='runtime search',
                           repair_predicate='learned concept', scoring_weights='programmer',
                           refuter='existing library', repair='existing library',
                           observations='raw adapter', evidence='public evaluator', proof=None)
        super().__init__(path, dict(version=3, **snapshot, configuration=config,
                                    attribution=attribution, promotion_record='frozen.json'))

    def train(self, *, knowledge=None):
        config = self.config
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary).resolve() / 'learner'
            if ROOT == directory or ROOT in directory.parents:
                raise ValueError('use temporary storage outside the checkout')
            raw = self.worker('train', [str(ROOT / ADAPTER), config['split'], str(config['seed'])],
                              directory.parent)
            rows = json.loads(raw)
            self.write('training.json', encode(rows))
            install(directory)
            command = ['start.py', '--inquiry']
            inventory = self.worker('inventory', [*command, '--inventory'], directory)
            config.update(registry=json.loads(inventory), training_transitions=len(rows),
                          training_sha256=self.files['training.json'])
            if knowledge is not None:
                config.update(knowledge_sha256=digest(encode(knowledge)),
                              previous_definitions=len(knowledge))
            self.manifest['configuration_sha256'] = digest(encode(config))
            self.write('manifest.json', encode(self.manifest))
            payload = dict(rows=rows, limits=config['budget']['limits'],
                           policy=config['policy'], seed=config['seed'])
            if knowledge is not None:
                payload['knowledge'] = knowledge
            stream = self.worker('learn', command, directory, encode(payload))
        self.write('events.jsonl', stream)
        frozen = freeze([json.loads(line) for line in stream.splitlines()], config, rows)
        self.write('frozen.json', encode(frozen))
        self.write('freeze.json', encode(self.files))
        self.check_freeze()
        print(config['training'], config['policy'], 'frozen', frozen['stats'], flush=True)

    def score(self):
        self.check_freeze()
        case = self.config['split']
        with tempfile.TemporaryDirectory() as temporary:
            raw = self.worker('score', [str(ROOT / SCORER), case, str(self.path / 'frozen.json')],
                              Path(temporary))
        self.check_freeze()
        report = json.loads(raw)
        report.update(event='evaluation', frozen_sha256=self.files['frozen.json'])
        self.write('score.json', encode(report))
        if (report['case'] != case or report['scope'] != 'exhaustive' or
                report['training_scope'] != 'sampled'):
            raise ValueError('missing full independent validation')
        print(case, self.config['seed'], self.config['policy'], report['metrics'],
              report['matches'], flush=True)
        return report


def check_cohort(runs: list):
    """Compare every training input and budget within a seed before scoring."""
    if [(r.config['split'], r.config['seed'], r.config['policy']) for r in runs] != PLAN:
        raise ValueError('incomplete or unexpected cohort')
    inputs = {}
    for run in runs:
        run.check_freeze()
        common = run.config.copy()
        del common['policy']
        # freeze() already required actual calls to equal the batch length.
        key = (common['split'], common['seed'])
        if inputs.setdefault(key, common) != common:
            raise ValueError('unmatched scheduler inputs')


def comparison(results: list) -> dict:
    if [(r['case'], r['seed'], r['policy']) for r in results] != PLAN:
        raise ValueError('incomplete or unexpected scores')
    totals = {}
    for policy in POLICIES:
        group = [r['metrics'] for r in results if r['case'] == 'switch' and r['policy'] == policy]
        totals[policy] = {key: sum(r[key] for r in group) for key in
                          ('unique_nontrivial', 'redundant_questions', 'false_claims', 'refuted')}
        totals[policy]['calls_to_first'] = [r['calls_to_first'] for r in group]
    return dict(version=3, seeds=SEEDS, policies=POLICIES, results=results,
                switch_sums_across_seeds=totals,
                passed=all(r['passed'] for r in results if r['policy'] == 'agenda'))


def campaign(output: Path, budget: dict, train_only: bool) -> int:
    snapshot = revision(SOURCES)
    output.mkdir(parents=True)
    runs = [Run(output / case / str(seed) / policy, case, seed, policy, budget, snapshot)
            for case, seed, policy in PLAN]
    results = []
    try:
        for stage in ('train',) if train_only else ('train', 'score'):
            for run in runs:
                run.started = time.monotonic()
                if stage == 'train':
                    run.train()
                    state = 'frozen'
                else:
                    report = run.score()
                    state = 'pass' if report['passed'] else 'fail'
                    results.append(dict(case=report['case'], policy=run.config['policy'],
                                        seed=run.config['seed'], passed=report['passed'],
                                        training_sha256=run.files['training.json'],
                                        score_sha256=run.files['score.json'],
                                        metrics=report['metrics'], matches=report['matches']))
                if run.used_seconds() > budget['seconds']:
                    raise ValueError('wall_time')
                run.elapsed = run.used_seconds()
                run.status(state)
            run = None
            check_cohort(runs)
        if train_only:
            return 0
        summary = comparison(results)
        (output / 'comparison.json').write_bytes(encode(summary))
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, MemoryError) as exc:
        if run is not None:
            run.elapsed = run.used_seconds()
            run.status('incomplete', str(exc))
        else:
            (output / 'status.json').write_bytes(encode(dict(state='incomplete', reason=str(exc))))
        print(run.path if run else output, 'incomplete', exc, file=sys.stderr)
        return 2
    print(summary['switch_sums_across_seeds'])
    return int(not summary['passed'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preset', choices=PRESETS, default='smoke')
    parser.add_argument('--train-only', action='store_true', help='development run, no scorer')
    parser.add_argument('--out', type=Path, help='new directory, never overwrite a previous run')
    args = parser.parse_args()
    output = args.out or ROOT / '.runs' / f'inquiry-{time.time_ns()}'
    if output.exists():
        parser.error('output already exists')
    print(output.resolve(), flush=True)
    return campaign(output, PRESETS[args.preset], args.train_only)


if __name__ == '__main__':
    sys.exit(main())
