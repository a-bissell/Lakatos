"""Replay frozen coordinate models on complete finite packet permutations.

No fitting, reranking or residual correction is allowed during evaluation.
Each packet step is charged once per position and shared across all models.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lakatos.discovery.coordinate_model import predict
from lakatos.discovery.representations import prepare_decoder, prepare_encoder, structural_cost
from tools import packet_universes as packets


ARMS = ('identity', 'supplied', 'composed', 'no_division', 'no_supplied', 'neither')


def _destinations(row):
    """Follow the same opaque token, never its apparent numeric value."""
    left, right = row['before'], row['after']
    if (not left or len(set(left)) != len(left) or len(left) != len(right)
            or set(left) != set(right)):
        raise ValueError('expected a permutation')
    index = {token: i for i, token in enumerate(right)}
    return [index[token] for token in left]


def _decoded(decode, coordinates):
    try:
        return decode(coordinates)
    except ValueError:
        return None


def _measure(program, model, rows, limits):
    """Use held-out data only to check a fixed encoder, decoder and rule."""
    encoder, decoder = program['encoder'], program['decoder']
    lossless = program['status'] == 'lossless'
    if (decoder is not None) != lossless:
        raise ValueError('incorrect decoder designation')
    costs = structural_cost(encoder, decoder, model, limits)
    encode = prepare_encoder(encoder, limits)
    decode = prepare_decoder(decoder, limits) if lossless else None
    costs.update(exceptions=0, residuals=0)
    sizes, outputs = [], {}
    witness = reconstruction_failure = None
    for row in rows:
        targets = _destinations(row)
        n = len(targets)
        coordinates = [encode(i, n) for i in range(n)]
        outputs[n] = []
        correct = reconstructed = invalid = residuals = 0
        for i, target in enumerate(targets):
            source = coordinates[i]
            expected = coordinates[target]
            prediction = predict(model, source)
            if lossless:
                restored = _decoded(decode, source)
                reconstructed += restored == i
                if restored != i and reconstruction_failure is None:
                    reconstruction_failure = dict(size=n, index=i, decoded=restored)
                dest = _decoded(decode, prediction)
                if dest is None or not 0 <= dest < n or coordinates[dest] != prediction:
                    invalid += 1
                    dest = None
                hit = dest == target and prediction == expected
                if not hit:
                    residuals += 1 + abs(target if dest is None else target - dest).bit_length()
            else:
                dest = None
                hit = prediction == expected
                residuals += sum(1 + abs(x-y).bit_length()
                                 for x, y in zip(prediction, expected) if x != y)
            outputs[n].append(dest if lossless else prediction)
            correct += hit
            if not hit and witness is None:
                witness = dict(size=n, index=i, target=target, decoded=dest,
                               source=source, expected=expected, prediction=prediction)
        costs['exceptions'] += n - correct
        costs['residuals'] += residuals
        sizes.append(dict(size=n, correct=correct, accuracy=correct/n, invalid=invalid,
                          reconstructed=reconstructed if lossless else None,
                          exceptions=n-correct, residuals=residuals))

    # Structural description is shared across the packet sizes.
    costs['total'] = sum(costs.values())
    count = sum(r['size'] for r in sizes)
    hits = count - costs['exceptions']
    return dict(id=program['id'], positions=count, correct=hits, accuracy=hits/count,
                objective='next_position' if lossless else 'next_tuple',
                reconstructed=sum(r['reconstructed'] for r in sizes) if lossless else None,
                costs=costs, sizes=sizes, witness=witness,
                reconstruction_failure=reconstruction_failure), outputs


def _return_time(mapping, horizon):
    """Repeatedly apply the frozen predicted step to every starting index."""
    start = list(range(len(mapping)))
    if set(mapping) != set(start):
        return None
    state = start
    for t in range(1, horizon + 1):
        state = [mapping[i] for i in state]
        if state == start:
            return t
    return None


def _evaluate(frozen, case, rows, stress_rows):
    limits, programs, chosen = frozen['limits'], frozen['programs'], frozen['selected']
    rows = sorted(rows, key=lambda r: len(r['before']))
    remaining = limits['queries'] - frozen['stats']['queries']
    queries = 0

    def charge(n):
        nonlocal queries
        queries += n
        if queries > remaining:
            raise ValueError('validation query budget exhausted')

    charge(sum(len(r['before']) for r in rows + stress_rows))
    metrics, predictions, alternatives = {}, {}, []
    tested = {}
    for arm in ARMS:
        i = chosen[arm]
        program = programs[i]
        if (i != program['id'] or program['status'] != 'lossless' or
                (arm in ARMS[:3] and arm != program['track'])):
            raise ValueError('invalid selected representation')
        if i not in tested:
            tested[i] = _measure(program, program['model'], rows, limits)
            for model in program['alternatives']:
                report, _ = _measure(program, model, rows, limits)
                alternatives.append(dict(model=model, **report))
        metrics[arm], predictions[arm] = tested[i]

    mismatched, lossy = [], []
    for program in programs:
        if program['status'] == 'lossy' and program.get('model'):
            report, _ = _measure(program, program['model'], rows, limits)
            lossy.append(report)
        elif program['status'] == 'lossless':
            key = program['id']
            if key not in tested:
                tested[key] = _measure(program, program['model'], rows, limits)
            if program['track'] == 'supplied':
                base = program['encoder'][1]
                if base != packets.PILES[case]:
                    mismatched.append(dict(base=base, **tested[key][0]))

    winner = programs[chosen['composed']]
    before = rows[0]['before']
    charge(len(before))
    negative = [dict(before=before, after=packets.negative(before))]
    control, _ = _measure(winner, winner['model'], negative, limits)
    stress, _ = _measure(winner, winner['model'], stress_rows, limits)

    follow = frozen['question']
    periods = []
    if follow is not None:
        horizon = follow['horizon']
        if (follow['kind'] != 'first_return' or follow['parent'] != winner['id'] or
                type(horizon) is not int or not 1 <= horizon <= limits['max_horizon']):
            raise ValueError('invalid follow-up question')
        for row in rows:
            n = len(row['before'])
            forecasts = {key: _return_time(predictions[key][n], horizon)
                         for key in ('identity', 'composed')}
            state = row['after']
            observed = None
            for t in range(1, horizon + 1):
                if t > 1:
                    charge(n)
                    state = packets.step(case, state)
                if state == row['before']:
                    observed = t
                    break
            periods.append(dict(size=n, observed=observed, **forecasts))
    benefit = {arm: sum(p['observed'] is not None and p[arm] == p['observed']
                        for p in periods) for arm in ('identity', 'composed')}
    composed = metrics['composed']
    lossless = [tested[i][0] for i in sorted(tested)]
    passed = (all(r['reconstruction_failure'] is None for r in [*lossless, *alternatives])
              and composed['correct'] == composed['positions']
              and composed['costs']['total'] < metrics['identity']['costs']['total']
              and any(r['witness'] for r in mismatched)
              and control['witness'] is not None
              and benefit['composed'] == len(rows) > benefit['identity'])
    # Hash aligned position predictions, not labels, input order or program IDs.
    checks = [{k: v for k, v in r.items() if k != 'id'}
              for r in (control, stress, *lossless, *lossy)]
    aligned = dict(targets=[_destinations(r) for r in rows], predictions=predictions,
                   checks=sorted(checks, key=lambda r: json.dumps(r, sort_keys=True)),
                   costs={arm: report['costs'] for arm, report in metrics.items()},
                   periods=periods)
    behavior = hashlib.sha256(json.dumps(aligned, sort_keys=True).encode()).hexdigest()
    return dict(case=case, passed=passed, queries=queries, metrics=metrics,
                alternatives=alternatives, mismatched=mismatched, lossy=lossy, lossless=lossless,
                stress=stress, negative=control, behavior_sha256=behavior,
                downstream=dict(question=follow, periods=periods, correct=benefit))


def score(frozen: dict, case: str, seed: int) -> dict:
    expected = sorted(packets.PILES[case]**k for k in packets.VALIDATION_WIDTHS)
    initial = sum(expected) + min(expected) + packets.stress_size(case)
    if frozen['stats']['queries'] + initial > frozen['limits']['queries']:
        raise ValueError('validation query budget exhausted')
    rows = packets.validation(case, seed)
    sizes = sorted(len(r['before']) for r in rows)
    if sizes != expected:
        raise ValueError('incomplete packet coverage')
    result = _evaluate(frozen, case, rows, packets.stress(case, seed))
    return dict(result, scope='exhaustive', domain='all positions at listed packet sizes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=packets.CASES)
    parser.add_argument('seed', type=int)
    parser.add_argument('frozen', type=Path)
    args = parser.parse_args()
    print(json.dumps(score(json.loads(args.frozen.read_bytes()), args.case, args.seed),
                     sort_keys=True, separators=(',', ':')))
