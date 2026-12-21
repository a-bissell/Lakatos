"""Held-out tests of the frozen Phase 6 models. No fitting in this module."""
import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random

from lakatos.refuter import Conjecture, refute
from lakatos.sequence_search import evaluate

ROOT = Path(__file__).parent / 'experiments'
DROP = {(0, 1), (2, 3)}
ADD = {(0, 2), (1, 3)}


def predictions(model, limit):
    rule, = model['full']['shortest']
    rec = model['recurrence']
    weights, = rec['shortest']
    a, b, c = map(Fraction, rec['boundary'])
    start, low = rec['first_row'], rec['first_column']
    values = {}
    for n in range(start, limit+1):
        for k in range(low, n+1):
            if k == low:
                y = a + b*n + c*n*n
            elif n == start:
                y = rec['seed'][k-low]
            else:
                y = weights[0] + sum(w*values.get((n-i, k-j), 0)
                    for w, (i,j) in zip(weights[1:], rec['offsets']))
            assert y == evaluate(rule, n, k), (n, k, y)
            assert y == int(y)
            values[n, k] = int(y)
    return values


def free_edges(n):
    return [e for e in combinations(range(n), 2) if e not in DROP | ADD]


def counts(n, edges):
    """Count every nonempty clique once by growing in increasing vertex order."""
    adj = [0]*n
    for u, v in edges:
        assert u < v
        adj[u] |= 1 << v
    result = [0]*(n+1)

    def extend(available, size):
        while available:
            bit = available & -available
            available ^= bit
            result[size+1] += 1
            extend(available & adj[bit.bit_length()-1], size+1)
    extend((1 << n)-1, 0)
    return result


def changes(n, rest):
    assert rest.isdisjoint(DROP | ADD)
    before, after = counts(n, rest | DROP), counts(n, rest | ADD)
    return [abs(a-b) for a,b in zip(before, after)]


def planes(total, j):
    """Truth vector for bit j of every assignment numbered 0..total-1."""
    if total < 8:
        return sum(1 << i for i in range(total) if i & (1 << j))
    if j < 3:
        return int.from_bytes(bytes([(0xaa, 0xcc, 0xf0)[j]])*(total//8), 'little')
    span = 1 << (j-3)
    block = bytes(span) + bytes([255])*span
    return int.from_bytes(block*(total//8//len(block)), 'little')


def increment(bits, flags):
    """Parallel ripple-carry addition, one independent counter per graph."""
    i = 0
    while flags:
        if i == len(bits):
            bits.append(flags)
            break
        flags, bits[i] = flags & bits[i], flags ^ bits[i]
        i += 1


def extreme(bits, universe, high):
    keep, value = universe, 0
    for plane in reversed(bits):
        preferred = keep & (plane if high else universe ^ plane)
        value = 2*value + int(bool(preferred) == high)
        if preferred:
            keep = preferred
    return value, keep


def exhaustive(n):
    free = free_edges(n)
    total = 1 << len(free)
    universe = (1 << total)-1
    vectors = {e: planes(total, j) for j,e in enumerate(free)}
    result = []
    for k in range(3, n+1):
        bits, bias = [], 0
        for vs in combinations(range(n), k):
            before = after = universe
            for edge in combinations(vs, 2):
                if edge in DROP:
                    after = 0
                elif edge in ADD:
                    before = 0
                else:
                    before &= vectors[edge]
                    after &= vectors[edge]
                if not (before or after):
                    break
            if before == after:
                continue
            # before - after = before + (1 - after) - 1, without signed bits.
            increment(bits, before)
            increment(bits, universe ^ after)
            bias += 1
        lo, left = extreme(bits, universe, False)
        hi, right = extreme(bits, universe, True)
        peak = max(bias-lo, hi-bias)
        winners = (left if bias-lo == peak else 0) | (right if hi-bias == peak else 0)
        witness = (winners & -winners).bit_length()-1
        rest = {e for j,e in enumerate(free) if witness & (1 << j)}
        assert changes(n, rest)[k] == peak
        result.append(dict(k=k, peak=peak, attaining=bin(winners).count('1'),
                           witness=sorted(rest)))
    return dict(n=n, switches=total, results=result)


def extensions(model, n):
    """Try adjacent and nonadjacent clones of each unmodified training vertex."""
    seen = set()
    for batch in model['witnesses']:
        size = batch['n']
        for witness in batch['extrema']:
            mask = witness['graphs'][0]
            original = {e for i,e in enumerate(combinations(range(size), 2))
                        if mask & (1 << i)} - DROP
            for v in range(4, size):
                for adjacent in (False, True):
                    rest = set(original)
                    for new in range(size, n):
                        for u in range(new):
                            if (u == v and adjacent) or tuple(sorted((u,v))) in rest:
                                rest.add((u, new))
                    key = frozenset(rest)
                    if key not in seen:
                        seen.add(key)
                        yield rest


def sample(model, n, predictions):
    rng = Random(6000+n)
    ks = range(3, n+1)
    free = free_edges(n)
    records = {k: dict(k=k, predicted=predictions[n,k], random_peak=-1,
                       clone_peak=-1, violations=0) for k in ks}

    def examine(rest, kind):
        delta = changes(n, rest)
        for k in ks:
            row = records[k]
            if delta[k] > row[kind+'_peak']:
                row[kind+'_peak'] = delta[k]
                row[kind+'_witness'] = sorted(rest)
            if delta[k] > row['predicted']:
                row['violations'] += 1

    for i in range(256):
        p = (1 + i % 8)/9
        examine({e for e in free if rng.random() < p}, 'random')
    generated = list(extensions(model, n))
    for rest in generated:
        examine(rest, 'clone')
    return dict(n=n, random=256, clones=len(generated), results=list(records.values()))


def experiment():
    source = (ROOT / 'clique-model.json').read_text(encoding='utf8')
    model = json.loads(source)
    predicted = predictions(model, 14)
    assert all(predicted[n,k] == value for n,k,value in model['observations'])
    # Verify the bit-sliced extrema and multiplicities by scalar enumeration.
    for n in (4, 5, 6):
        free = free_edges(n)
        scalar = [changes(n, {e for j,e in enumerate(free) if mask & (1 << j)})
                  for mask in range(1 << len(free))]
        for row in exhaustive(n)['results']:
            values = [x[row['k']] for x in scalar]
            assert row['peak'] == max(values) and row['attaining'] == values.count(max(values))
    exact = exhaustive(8)
    for row in exact['results']:
        row['predicted'] = predicted[8,row['k']]
    print('N=8 switches', exact['switches'], 'peak and frequency',
          [(r['k'], r['peak'], r['attaining']) for r in exact['results']])
    trials = [sample(model, n, predicted) for n in range(9, 15)]
    for t in trials:
        print('N', t['n'], 'clones', t['clones'], 'predicted/random/clone',
              [(r['predicted'], r['random_peak'], r['clone_peak']) for r in t['results']])
    return dict(model_sha256=sha256(source.encode()).hexdigest(), exhaustive=exact, sampled=trials)


def grade(data):
    """Grade the two evidence scopes separately using the frozen predictions."""
    model = json.loads((ROOT / 'clique-model.json').read_text(encoding='utf-8'))
    grid = predictions(model, 14)
    training = {batch['n']: batch for batch in model['witnesses']}
    exact = data['exhaustive']
    trials = {t['n']: t for t in data['sampled']}

    def test(n):
        if n in training:
            batch = training[n]
            rows = [(r['k'], abs(r['counts'][0]-r['counts'][1])) for r in batch['extrema']]
            cases = batch['moves']
        elif n == exact['n']:
            rows = [(r['k'], r['peak']) for r in exact['results']]
            cases = exact['switches']
        else:
            batch = trials[n]
            rows = [(r['k'], max(r['random_peak'], r['clone_peak'])) for r in batch['results']]
            cases = batch['random'] + batch['clones']
        for k, observed in rows:
            if observed != grid[n,k]:
                return False, dict(n=n, k=k, observed=observed, predicted=grid[n,k]), cases
        return True, None, cases

    for scope, attacks, expected in [('exhaustive', [8], 'ROBUST_CONJECTURE'),
                                     ('sampled', sorted(trials), 'ROBUST_SAMPLED')]:
        claim = Conjecture('Clique disruption', 'Maximum equals frozen prediction',
                           test, lambda n: n, [(n,) for n in training],
                           beyond=[(n,) for n in attacks], scope=scope)
        verdict = refute(claim, verbose=False)
        assert verdict['status'] == expected, verdict
        print(scope, attacks, verdict['status'])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    data = experiment()
    path = ROOT / 'clique-validation.json'
    payload = json.dumps(data, indent=2)
    if args.record:
        with path.open('x', encoding='utf-8') as stream:
            stream.write(payload+'\n')
    else:
        assert json.loads(payload) == json.loads(path.read_text(encoding='utf-8'))
        grade(data)
        print('CLIQUE VALIDATION REPLAY PASS')
