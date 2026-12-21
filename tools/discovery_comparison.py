"""Compare complete public runs using their records, outside both learners."""
from hashlib import sha256
import json
from pathlib import Path


def _behaviors(rows, training, limits, stats):
    """For every observed behavior compute the lowest cost at each depth bound."""
    programs, classes = {}, {}
    evaluations = evaluated = 0
    for row in rows:
        cid, arity = row['id'], row['arity']
        cost, depth, values = row['cost'], row['depth'], tuple(row['values'])
        if (cid in programs or not 0 <= arity <= cost <= limits['cost']
                or not 1 <= depth <= limits['depth']
                or len(values) != sum(len(state['items'])**arity for state in training)
                or any(type(v) is not int for v in values)):
            raise ValueError('invalid concept record')
        if 'exact_alias_of' in row:
            original = programs[row['exact_alias_of']]
            if (arity, values) != original[:2]:
                raise ValueError('alias observations disagree')
        else:
            evaluated += 1
            evaluations += len(values)
        programs[cid] = (arity, values, cost, depth, row['ast'])
        frontier = classes.setdefault((arity, values), {})
        for bound in range(depth, limits['depth'] + 1):
            frontier[bound] = min(frontier.get(bound, cost), cost)

    if (not programs or len(programs) != stats['concepts'] or evaluations != stats['evaluations']
            or evaluated != stats['evaluated'] or len(programs) - evaluated != stats['merged']
            or len(programs) + stats['pruned'] != stats['explored']):
        raise ValueError('inconsistent evaluation counts')
    return programs, classes


def _check_split(fingerprints, training, programs, retained, deferred):
    """Reconstruct the initial collision and the observed disagreement."""
    split = fingerprints['split']
    if fingerprints['scope'] != 'sampled' or not split:
        raise ValueError('missing sampled split')
    x, y = (programs[cid] for cid in split['separated'])
    arity, design, choice = x[0], split['design'], split['choice']
    widths = [len(row['items'])**arity for row in training]
    if (split['arity'] != arity or y[0] != arity or not 0 < design < len(training)
            or not 0 <= choice < widths[design]):
        raise ValueError('invalid split arguments')
    i = sum(widths[:design]) + choice
    if x[1][:widths[0]] != y[1][:widths[0]] or x[1][i] == y[1][i]:
        raise ValueError('split disagrees with observations')
    if deferred != len(retained) - len(fingerprints['pilot_groups']):
        raise ValueError('inconsistent shadow count')
    for stage in ('pilot_groups', 'final_groups'):
        expected = {}
        for cid in retained:
            arity, values = programs[cid][:2]
            if stage == 'pilot_groups':
                values = values[:len(training[0]['items'])**arity]
            expected.setdefault((arity, values), []).append(cid)
        actual = fingerprints[stage]
        members = [[row['representative'], *row['shadows']] for row in actual]
        if (sorted(members) != sorted(expected.values()) or
                any(row['scope'] != 'sampled' or row['arity'] != programs[row['representative']][0]
                    for row in actual)):
            raise ValueError('shadow partition disagrees with observations')


def _load(directory: Path, strategy: str) -> dict:
    hashes = json.loads((directory / 'freeze.json').read_bytes())

    def frozen_bytes(name):
        data = (directory / name).read_bytes()
        if sha256(data).hexdigest() != hashes[name]:
            raise ValueError('digest mismatch for ' + name)
        return data

    manifest = json.loads(frozen_bytes('manifest.json'))
    training = json.loads(frozen_bytes('training.json'))
    frozen = json.loads(frozen_bytes('frozen.json'))
    score = json.loads((directory / 'score.json').read_bytes())
    status = json.loads((directory / 'status.json').read_bytes())
    config = manifest['configuration'].copy()
    encoded = json.dumps(config, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    if (sha256(encoded).hexdigest() != manifest['configuration_sha256']
            or config.pop('strategy') != strategy or config['training_states'] != len(training)
            or frozen['training_sha256'] != hashes['training.json']
            or frozen['limits'] != config['budget']['limits'] or frozen['pairs'] != config['pairs']
            or score.pop('frozen_sha256') != hashes['frozen.json']):
        raise ValueError('mismatched inputs or evaluation')

    workers = status['workers']
    passed = score['passed'] if config['pairs'] else score['ablation_passed']
    if (status['state'] != 'pass' or not passed or score['event'] != 'evaluation'
            or any(w['exit'] or w['stopped'] for w in workers.values())):
        raise ValueError('run incomplete or failed')
    checks = score.pop('macro_checks', 0)
    stats = frozen['stats']
    events = [json.loads(line) for line in frozen_bytes('events.jsonl').splitlines()]
    if events[-1]['event'] != 'complete' or events[-1]['stats'] != stats:
        raise ValueError('incomplete event stream')
    rows = [row for row in events if row['event'] == 'concept']
    programs, classes = _behaviors(rows, training, frozen['limits'], stats)
    if strategy == 'optimized':
        expected = stats['macro_programs'] * (len(training) + score['counts']['holdout'])
        if not (checks == expected and len(frozen['promotions']) == 1 and stats['macro_programs'] >= 2):
            raise ValueError('missing macro evidence')
        retained = [row['id'] for row in rows if 'exact_alias_of' not in row]
        body = frozen['promotions'][0]['source_id']
        if body not in retained or programs[body][0] != 1 or len(set(programs[body][1])) < 2:
            raise ValueError('invalid macro source observations')
        _check_split(frozen['fingerprints'], training, programs, retained, stats['deferred'])
    elif stats['merged']:
        raise ValueError('baseline used aliases')
    if (len(rows) != len(frozen['concepts']) or any(
            any(event[k] != row[k] for k in ('id', 'arity', 'cost', 'depth', 'ast'))
            or not row['arity'] and event['values'] != row['values']
            for event, row in zip(rows, frozen['concepts']))):
        raise ValueError('frozen concepts disagree with events')

    peaks = [w['peak_bytes'] for w in workers.values() if w['peak_bytes'] is not None]
    metrics = dict(stats=stats, behavior_classes=len(classes), macro_checks=checks,
                   wall_seconds=status['seconds'], peak_bytes=max(peaks, default=None),
                   learn_seconds=workers['learn']['seconds'],
                   learn_peak_bytes=workers['learn']['peak_bytes'])
    workload = (manifest['revision'], manifest['dirty'], manifest['source_sha256'],
                config, hashes['training.json'])
    return dict(workload=workload, behaviors=classes, concepts=programs, fits=frozen['fits'],
                scores=score, metrics=metrics)


def compare(baseline: Path, optimized: Path) -> dict:
    """Require parity and fewer actual interpreter invocations on this workload."""
    try:
        a, b = _load(baseline, 'baseline'), _load(optimized, 'optimized')
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError) as exc:
        return dict(passed=False, errors=[str(exc)])

    same = {'same_' + key: a[key] == b[key]
            for key in ('workload', 'behaviors', 'concepts', 'fits', 'scores')}
    errors = [key for key, ok in same.items() if not ok]
    saved = a['metrics']['stats']['evaluations'] - b['metrics']['stats']['evaluations']
    if saved <= 0:
        errors.append('no decrease in interpreter evaluations')
    return dict(passed=not errors, errors=errors, baseline=a['metrics'], optimized=b['metrics'],
                evaluations_saved=saved, **same)
