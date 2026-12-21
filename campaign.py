"""Controlled cross-domain discovery. See experiments/campaign-plan.md."""
import json
from time import perf_counter

from lakatos.fitter import FeatureBasis, exact_fit
from lakatos.protocols import exhaustive
from lakatos.refuter import Conjecture, refute
from campaign_moves import DOMAINS

BASIS = FeatureBasis(('N',), lambda n: {'N': n})


def predict(coeffs, n):
    return sum(c*x for c, x in zip(coeffs, BASIS.feature_row(n)))


def run(domain):
    fields, sizes, stream, cost = DOMAINS[domain]
    start = perf_counter()
    if len(fields) != 12 or len(sizes) != 4:
        raise ValueError('Unexpected design')
    comparisons = 0
    peaks = {f: [] for f in fields}
    separates = {}
    initial, frozen = {}, {}
    for stage, n in enumerate(sizes):
        if (cost(n) > 250000 or comparisons + cost(n)*len(fields) > 3000000
                or perf_counter()-start > 180):
            raise RuntimeError('Predeclared budget exceeded')
        best = [-1]*len(fields)
        first = {}
        for count, (sig, move, before, after) in enumerate(stream(n), 1):
            changes = tuple(abs(a-b) for a, b in zip(before, after))
            # Same-signature controls come from the development grid only.
            if stage < 3:
                prior, values = first.setdefault(sig, (move, changes))
            for i, (f, delta) in enumerate(zip(fields, changes)):
                if delta > best[i]:
                    best[i] = delta
                    point = dict(n=n, peak=delta, move=move, values=(before[i], after[i]))
                    if len(peaks[f]) == stage:
                        peaks[f].append(point)
                    else:
                        peaks[f][-1] = point
                if stage < 3 and f not in separates and delta != values[i]:
                    separates[f] = dict(n=n, signature=sig, moves=[prior, move],
                                        changes=[values[i], delta])
        if count != cost(n):
            raise ValueError('Incomplete traversal')
        comparisons += count*len(fields)
        if stage == 1:
            initial = {f: exact_fit(BASIS, sizes[:2], [x['peak'] for x in peaks[f]])
                       for f in fields}
        if stage == 2:
            for f in fields:
                frozen[f] = initial[f]
                if predict(initial[f], n) != peaks[f][-1]['peak']:
                    frozen[f] = exact_fit(BASIS, sizes[:3], [x['peak'] for x in peaks[f]])
    rows = []
    for f in fields:
        @exhaustive
        def test(n):
            point = peaks[f][sizes.index(n)]
            y = predict(frozen[f], n)
            if y != point['peak']:
                return False, dict(point, prediction=str(y)), cost(n)
            return True, None, cost(n)
        result = refute(Conjecture(f, 'sharp one-move change', test, cost,
                                  [(n,) for n in sizes[:3]], beyond=[(sizes[3],)]),
                        verbose=False)
        rows.append(dict(field=f, points=peaks[f], initial=list(map(str, initial[f])),
                         third_prediction=str(predict(initial[f], sizes[2])),
                         repaired=initial[f] != frozen[f], frozen=list(map(str, frozen[f])),
                         prediction=str(predict(frozen[f], sizes[3])),
                         status=result['status'], witness=result.get('witness'),
                         separation=separates.get(f)))
    return dict(domain=domain, comparisons=comparisons, rows=rows), perf_counter()-start


if __name__ == '__main__':
    import argparse
    from pathlib import Path
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    for name in DOMAINS:
        data, elapsed = run(name)
        print(name, data['comparisons'], f'{elapsed:.3f}s')
        for r in data['rows']:
            print(r['field'], [x['peak'] for x in r['points']], r['frozen'],
                  r['status'], 'repaired' if r['repaired'] else '', bool(r['separation']))
        path = Path(__file__).parent / 'experiments' / f'campaign-{name}.json'
        payload = json.dumps(data, indent=2)
        if args.record:
            with path.open('x', encoding='utf8') as out:
                out.write(payload+'\n')
        elif json.loads(path.read_text(encoding='utf8')) != json.loads(payload):
            raise AssertionError('Campaign replay diverged')
    if not args.record:
        print('CAMPAIGN REPLAY PASS')
