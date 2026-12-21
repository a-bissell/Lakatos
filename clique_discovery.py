"""Measure training graphs and freeze exact fits before independent tests."""
import argparse
import json
from itertools import combinations
from pathlib import Path

from campaign_moves import graphs
from lakatos.sequence_search import OPS, expressions, stencil

FROZEN = Path(__file__).parent / 'experiments' / 'clique-model.json'


def measure():
    data, witnesses = {}, []
    for n in range(4, 8):
        edges = list(combinations(range(n), 2))
        for k in range(3, min(n, 5)+1):
            data[n, k] = -1
        subsets = {k: [sum(1 << edges.index(e) for e in combinations(vs, 2))
                       for vs in combinations(range(n), k)]
                   for k in range(3, min(n, 5)+1)}
        # Generate the Phase 5 moves but recount every clique directly.
        best = {}
        for count, (_, (g, h), _, _) in enumerate(graphs(n), 1):
            for k, masks in subsets.items():
                a = sum(g & s == s for s in masks)
                b = sum(h & s == s for s in masks)
                if abs(a-b) > data[n, k]:
                    data[n, k] = abs(a-b)
                    best[k] = dict(n=n, k=k, graphs=[g, h], counts=[a, b])
        witnesses.append(dict(n=n, moves=count, extrema=list(best.values())))
    return data, witnesses


def discover():
    data, witnesses = measure()
    return dict(observations=[[n,k,v] for (n,k),v in data.items()], witnesses=witnesses,
                recurrence=stencil(data),
                arithmetic=expressions(data, ('+', '-', '*', 'min', 'max', '**')),
                full=expressions(data, tuple(OPS)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--freeze', action='store_true')
    args = parser.parse_args()
    model = discover()
    for key in ('observations', 'recurrence', 'arithmetic', 'full'):
        print(key, model[key])
    data = json.dumps(model, indent=2)
    if args.freeze:
        with FROZEN.open('x', encoding='utf-8') as f:
            f.write(data+'\n')
    elif json.loads(data) != json.loads(FROZEN.read_text(encoding='utf-8')):
        raise AssertionError('Training replay diverged')
    else:
        print('CLIQUE DISCOVERY PASS')
