"""Produce a candidate certificate in isolation, without a target formula."""
import argparse
import json
from pathlib import Path

from domains.graphs.proof_search import synthesize


def generate():
    return synthesize({(0, 1), (2, 3)}, {(0, 2), (1, 3)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    result = generate()
    print('Synthesized bound:', result['radius'], '* choose(N -', result['support'],
          ', k -', result['rank'], ') for k >=', result['min_k'])
    print('Local factors', result['branches'][0]['factors'])
    print('Sharp extensions', result['witnesses'])
    if args.record:
        path = Path(__file__).parent / 'experiments' / 'clique-certificate.json'
        with path.open('x', encoding='utf8') as stream:
            json.dump(result, stream, indent=2)
            stream.write('\n')
