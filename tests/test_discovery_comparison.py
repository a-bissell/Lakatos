"""Synthetic records for the independent comparison, with no evaluation split."""
import json

import pytest

from tools.discover import digest, encode
from tools.discovery_comparison import compare


def trial(root, strategy, fault=None):
    path = root / strategy
    path.mkdir()
    fast = strategy == 'optimized'
    training = [dict(items=[], relation=[]), dict(items=['a'], relation=[]),
                dict(items=['a', 'b'], relation=[['a', 'b']])]
    limits = dict(cost=6, depth=4)
    config = dict(strategy=strategy, budget=dict(limits=limits, seconds=10), pairs=True,
                  training_states=3)
    if fault == 'budget':
        config['budget']['seconds'] += 1
    manifest = dict(revision='a', dirty=False, source_sha256={'code': 'b'},
                    configuration=config, configuration_sha256=digest(encode(config)))
    rows = [dict(id=0, arity=0, ast=['count', ['items']], values=[0, 1, 2], cost=2, depth=2),
            dict(id=1, arity=0, ast=['count', ['pairs']], values=[0, 0, 1], cost=2, depth=2)]
    for i, j in ((0, 1), (1, 0)):
        pred = ['eq', ['var', i], ['var', j]]
        rows.append(dict(id=2+i, arity=1, ast=['count', ['filter', ['items'], pred]],
                         values=[1, 1, 0], cost=6, depth=4))
    if fault == 'depth':
        rows[2]['depth'] -= 1
    if fault == 'behavior':
        rows[2]['values'] = rows[3]['values'] = [0, 1, 1]
    concepts = [{k: v for k, v in row.items() if k != 'values' or not row['arity']}
                for row in rows]
    reuse = int(fast and fault != 'no gain')
    if reuse:
        rows[3]['exact_alias_of'] = 2
    stats = dict(explored=4, pruned=0, evaluated=4-reuse, merged=reuse, deferred=1,
                 evaluations=12-3*reuse, concepts=4, macro_programs=2 if fast else 0)
    if fault == 'counts':
        stats['evaluations'] -= 1
    events = [dict(row, event='concept') for row in rows] + [dict(event='complete', stats=stats)]
    frozen = dict(training_sha256=digest(encode(training)), limits=limits, stats=stats,
                  concepts=concepts, fits=[], pairs=True)
    if fast:
        split = dict(arity=0, design=1, choice=0, separated=[0, 0 if fault == 'split' else 1])
        def group(head, *rest):
            return dict(arity=int(head >= 2), representative=head, shadows=list(rest), scope='sampled')
        pilot = [group(0, 1), group(2)]
        final = [group(0), group(1), group(2)]
        if not reuse:
            pilot[-1] = final[-1] = group(2, 3)
            stats['deferred'] = 2
        if fault == 'lost shadow':
            pilot[0] = group(0)
        frozen.update(fingerprints=dict(scope='sampled', split=split, pilot_groups=pilot,
                                        final_groups=final), promotions=[dict(source_id=2)])
    data = {'manifest.json': encode(manifest), 'training.json': encode(training),
            'events.jsonl': b'\n'.join(map(encode, events)), 'frozen.json': encode(frozen)}
    files = {k: digest(v) for k, v in data.items()}
    score = dict(event='evaluation', passed=True, frozen_sha256=files['frozen.json'],
                 matches={'test': [1 if fault == 'score' else 0]}, handshakes=[],
                 counts=dict(holdout=1), macro_checks=(1 if fault == 'macro' else 8 * int(fast)))
    worker = dict(seconds=1, peak_bytes=200, exit=0, stopped=None)
    status = dict(state='incomplete' if fault == 'incomplete' else 'pass', seconds=2,
                  workers=dict(learn=worker, score=dict(worker, peak_bytes=300)))
    data.update({'freeze.json': encode(files), 'score.json': encode(score),
                 'status.json': encode(status)})
    for name, content in data.items():
        (path / name).write_bytes(content)
    return path


def test_matched_observations_and_work(tmp_path):
    a = trial(tmp_path, 'baseline')
    b = trial(tmp_path, 'optimized')
    result = compare(a, b)
    assert result['passed'] and result['same_behaviors'] and result['same_scores']
    assert result['baseline']['behavior_classes'] == 3
    assert result['optimized']['learn_peak_bytes'] == 200
    assert result['optimized']['peak_bytes'] == 300
    assert result['evaluations_saved'] == 3
    assert json.loads(encode(result)) == result
    (b / 'events.jsonl').write_bytes(b'')
    assert not compare(a, b)['passed']
    (a / 'status.json').unlink()
    assert not compare(a, b)['passed']


@pytest.mark.parametrize('fault', ['budget', 'counts', 'incomplete', 'score', 'no gain',
                                   'behavior', 'depth', 'macro', 'split', 'lost shadow'])
def test_comparison_does_not_certify_mismatched_runs(tmp_path, fault):
    result = compare(trial(tmp_path, 'baseline'), trial(tmp_path, 'optimized', fault))
    assert not result['passed'] and result['errors']
    if fault in ('behavior', 'depth'):
        assert not result['same_behaviors']
