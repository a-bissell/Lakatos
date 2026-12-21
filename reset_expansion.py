"""Learn two-cycle deck reset rules from simulator queries."""
from functools import lru_cache

from gather_repair import ORDERS, subgroups
from invariants import final_deck
from lakatos.permutation_words import evaluate, predicates, repeating_block
from lakatos.protocols import exhaustive
from lakatos.repair import expand_domain


def simulator(width, cycles=2):
    @lru_cache(None)
    def deck(i):
        return final_deck(4**width, 4, [ORDERS[i]] * (cycles * width))

    def mismatch(i, p):
        if deck(i)[p] != p:
            return dict(position=p, card=deck(i)[p])

    @exhaustive
    def test(i):
        for p in range(len(deck(i))):
            witness = mismatch(i, p)
            if witness:
                return False, witness, p+1
        return True, None, len(deck(i))

    def replay(i, witness):
        return mismatch(i, witness['position'])
    return test, replay


def fit_width(width, *, cycles=2, max_length=5, constants=True, observed=None):
    observed = frozenset(range(len(ORDERS)) if observed is None else observed)
    if not observed or not observed <= set(range(len(ORDERS))):
        raise ValueError('Expected a nonempty subset of order IDs')

    def project(pairs):
        for domain, description in pairs:
            if domain & observed:
                yield domain & observed, description

    test, replay = simulator(width, cycles)
    groups = {}
    for domain, generators in project(subgroups().items()):
        if domain not in groups or len(generators) < len(groups[domain]):
            groups[domain] = generators
    return expand_domain(f'reset width {width} after {cycles} cycles',
                         test, groups,
                         lambda: project(predicates(4, max_length=max_length, constants=constants)),
                         replay=replay)


def learn(width_count=4, *, observed=None):
    runs, words = [], []
    for width in range(1, width_count+1):
        stages = fit_width(width, observed=observed)
        runs.append(stages)
        last = stages[-1]
        if last['run']['stop'] != 'SURVIVED' or last['length'] == 0:
            return dict(runs=runs, model=None)
        words.append(last['run']['history'][-1]['description'])
    return dict(runs=runs, model=repeating_block(words))


def predict(model, width, order):
    if not model or width < 1:
        raise ValueError('Need a fitted model and positive width')
    return evaluate(model[(width-1) % len(model)], order)


if __name__ == '__main__':
    experiment = learn()
    for stages in experiment['runs']:
        for stage in stages:
            print(stage['run']['name'], stage['length'], stage['vocabulary'],
                  stage['run']['stop'])
    print('Learned block (None denotes the input order)', experiment['model'])
