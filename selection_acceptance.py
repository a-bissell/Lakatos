"""Independently check minimality and replay selections without target labels."""
import argparse
import json
from itertools import permutations
from math import factorial
from pathlib import Path

from active_reset import competing_models, investigate, plan
from lakatos.selection import select_experiment

LEDGER = Path(__file__).parent / 'experiments' / 'active-reset.json'


def prediction(model, m, order):
    # Evaluate one slot at a time without the planner's compiler or evaluator.
    words, (a, c, d) = model
    b = len(order)
    for start in range(b):
        x = start
        for token in reversed(words[(m-1) % len(words)]):
            x = order[x] if token is None else (a*x+c*b+d) % b
        if x != start:
            return False
    return True


def check_minimum(models, chosen):
    # Enumerate by packet size, then rounds. Width one contains no
    # constants, so its factorially many orders all give unanimous votes.
    cost = chosen['cost']
    covered = 0
    for n in range(2, cost[0]+1):
        for m in range(1, n.bit_length()):
            for b in range(2, n+1):
                if b**m != n or (n, 2*m) > cost:
                    continue
                if m == 1:
                    assert all(source[0] == (None, None) for source, _ in models.values())
                    covered += factorial(b)
                    continue
                splits = []
                for order in permutations(range(b)):
                    votes = {name: prediction(model, m, order) for name, model in models.items()}
                    yes = sum(votes.values())
                    if 0 < yes < len(votes):
                        splits.append((max(yes, len(votes)-yes), order, votes))
                if (n, 2*m) < cost:
                    assert not splits
                    covered += factorial(b)
                else:
                    assert (b, m) == chosen['design']
                    assert min(splits) == (chosen['worst_remaining'], chosen['choice'],
                                           chosen['predictions'])
                    return dict(cheaper_orders=covered, minimum_splits=len(splits))
    raise AssertionError('Selected design missing')


def checked_measure(design, order):
    # Independent round-position calculation for the observation.
    b, m = design
    n = b**m
    result = [None]*n
    for card in range(n):
        p = card
        for _ in range(2*m):
            p = (order.index(p % b)+1)*(n//b)-1-p//b
        result[p] = card
    return result == list(range(n)), result


def controls(models):
    def forbidden(*args):
        raise AssertionError('No informative experiment should be executed')
    below = investigate(models, max_cards=8, measure=forbidden)
    assert below['history'][0]['status'] == 'NO_SPLIT_IN_BOUNDS'
    same = next(iter(models.values()))
    duplicate = investigate(dict(a=same, b=same), measure=forbidden)
    assert len(duplicate['remaining']) == 2
    # Swapping the observed answer must select the other hypothesis.
    def opposite(design, order):
        result, _ = checked_measure(design, order)
        return not result, None
    assert investigate(models, measure=opposite)['remaining'] != investigate(models)['remaining']
    # A cheaper unbalanced split must precede a more expensive balanced split.
    def select(cost):
        return select_experiment(dict(enumerate(range(4))), [1, 2], cost,
                                 lambda x, d: (x, d), lambda d: [0],
                                 lambda expr, _: expr[0] < expr[1])
    assert select(lambda d: d)['design'] == 1
    assert select(lambda d: 1)['design'] == 2


def hypothetical_answers(models):
    """Give each candidate a turn as the source of binary answers."""
    depths = []
    for name, truth in models.items():
        def measure(design, order):
            return prediction(truth, design[1], order), None
        run = investigate(models, measure=measure)
        assert run['remaining'] == [name]
        active = models
        for step in run['history']:
            check_minimum(active, step)
            active = {k: v for k, v in active.items()
                      if step['predictions'][k] == step['observed']}
        depths.append(len(run['history']))
    # No binary decision tree can resolve more than 2**d alternatives at depth d.
    assert max(depths) == (len(models)-1).bit_length()
    print('hypothetical answer depths', depths)


def experiment():
    results = []
    for bound in (4, 12):
        candidates = competing_models(bound)
        planned = plan(candidates)
        run = investigate(candidates)
        assert len(run['remaining']) == 1
        assert planned['choice'] == run['history'][0]['choice']
        for decision in run['history']:
            decision['minimum_check'] = check_minimum(candidates, decision)
            assert checked_measure(decision['design'], decision['choice']) == (
                decision['observed'], decision['deck'])
            print(len(candidates), 'models', decision['cost'], decision['choice'],
                  decision['minimum_check'], 'reset', decision['observed'])
            candidates = {k: v for k, v in candidates.items()
                          if decision['predictions'][k] == decision['observed']}
        assert list(candidates) == run['remaining']
        results.append(run)
    assert results[0]['remaining'] == results[1]['remaining']
    controls(competing_models())
    hypothetical_answers(competing_models(12))
    return results


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    data = json.dumps(experiment(), indent=2) + '\n'
    if args.record:
        with LEDGER.open('x', encoding='utf-8') as stream:
            stream.write(data)
    else:
        assert json.loads(data) == json.loads(LEDGER.read_text(encoding='utf-8'))
        print('EXPERIMENT SELECTION PASS')
