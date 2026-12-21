"""Independent validation of learned predicates without a target formula."""
import argparse
import json
from pathlib import Path
from random import Random

from lakatos.permutation_words import predicates
from lakatos.repair import expand_domain
from reset_expansion import ORDERS, fit_width, learn, predict

LEDGER = Path(__file__).parent / 'experiments' / 'expansion.json'


def arithmetic(width, order, cycles=2):
    # Move each position forward by arithmetic, independently of the simulator.
    n = 4**width
    dest = [(order.index(p % 4)+1)*(n//4)-1-p//4 for p in range(n)]
    positions = list(range(n))
    for _ in range(cycles * width):
        positions = [dest[p] for p in positions]
    return all(p == x for p, x in enumerate(positions))


def controls():
    # A smaller grammar must honestly fail on the original packet.
    for options in (dict(max_length=3), dict(constants=False)):
        assert fit_width(2, **options)[-1]['run']['stop'] == 'OUTSIDE_VOCABULARY'
    assert learn(3)['model'] is None
    # Switch the requested operation to three cycles and retest its new predicate.
    trial = fit_width(1, cycles=3)[-1]
    assert trial['run']['stop'] == 'SURVIVED'
    word = trial['run']['history'][-1]['description']
    for order in ORDERS:
        assert predict([word], 1, order) == arithmetic(1, order, 3)
    # Inconclusive evidence must not trigger new hypotheses.
    def forbidden():
        raise AssertionError('premature expansion')
    sampled = expand_domain('sample', lambda i: (True, None, 1),
                            {frozenset([0]): []}, forbidden)
    assert sampled[-1]['run']['stop'] == 'INCONCLUSIVE_SCOPE'
    return word


def experiment():
    report = learn()
    model = report['model']
    assert model
    for stages in report['runs']:
        assert stages[0]['run']['stop'] == 'OUTSIDE_VOCABULARY'
        assert stages[-1]['run']['stop'] == 'SURVIVED'
    print('learned', model)
    # Do not refit after evaluating the first held-out width.
    truth = {}
    for width in range(1, 9):
        truth[width] = [arithmetic(width, order) for order in ORDERS]
        predictions = [predict(model, width, order) for order in ORDERS]
        assert predictions == truth[width], width
        print(width, 4**width, 'cards', sum(predictions), 'valid, 24/24 correct')

    # Keep the same six orders hidden across all four training widths.
    trials = []
    vocabulary = list(predicates(4))
    for seed in range(20):
        observed = frozenset(Random(seed).sample(range(24), 18))
        withheld = sorted(set(range(24)) - observed)
        small = learn(observed=observed)
        assert small['model']
        for width, stages in enumerate(small['runs'], 1):
            last = stages[-1]
            assert all(set(h['choices']) <= observed for s in stages for h in s['run']['history'])
            # Check uniqueness at the shortest fitting length in the grammar.
            matches = [d for d, w in vocabulary if len(w) <= last['length']
                       and d & observed == set(last['run']['selected'])]
            assert len(matches) == 1
            for i in withheld:
                assert predict(small['model'], width, ORDERS[i]) == truth[width][i]
        trials.append(dict(seed=seed, withheld=withheld, model=small['model']))
    print('withheld order predictions 480/480')
    report.update(orders=ORDERS, arithmetic=truth, trials=trials, alternate=controls())
    return report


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
        print('VOCABULARY EXPANSION PASS')
