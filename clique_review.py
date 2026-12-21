"""Post-fit checks only. This file is not imported by either search."""
from itertools import combinations
import json
from math import comb

from clique_validation import ROOT, DROP, ADD, predictions


def direct(n, k, edges):
    return sum(all(e in edges for e in combinations(vs, 2))
               for vs in combinations(range(n), k))


def review():
    model = json.loads((ROOT / 'clique-model.json').read_text(encoding='utf8'))
    grid = predictions(model, 100)
    assert all(value == comb(n-4, k-2) for (n,k), value in grid.items())
    print('Post-fit comparison with previous derivation:', len(grid), 'cells through N=100')
    data = json.loads((ROOT / 'clique-validation.json').read_text(encoding='utf8'))
    checked = 0
    for batch in [data['exhaustive']] + data['sampled']:
        for row in batch['results']:
            n, k = batch['n'], row['k']
            fields = ['witness'] if n == 8 else ['random_witness', 'clone_witness']
            for field in fields:
                rest = set(map(tuple, row[field]))
                assert rest.isdisjoint(DROP | ADD)
                diff = abs(direct(n, k, rest | DROP) - direct(n, k, rest | ADD))
                assert diff == row[field.replace('witness', 'peak')]
                checked += 1
    print('Independently replayed witnesses', checked)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    review()
