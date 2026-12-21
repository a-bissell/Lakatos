"""Plan two-cycle reset experiments using predictions alone, then observe."""
from itertools import permutations

from invariants import final_deck
from lakatos.affine_permutations import affine_fits, entries
from lakatos.permutation_words import evaluate
from lakatos.selection import select_experiment
from reset_expansion import learn


def competing_models(bound=4):
    # Train only on four piles. Allow wrapping to make every constant a
    # permutation at other sizes; no transfer or acceptance logs are read.
    source = learn()['model']
    token, = {t for word in source for t in word if t is not None}
    models = {}
    for a, c, d in affine_fits(token, bound):
        if abs(a) == 1:
            models[f'{a}*i{c:+}*b{d:+}'] = (source, (a, c, d))
    return models


def designs(max_cards):
    for b in range(2, max_cards+1):
        m = 1
        while b**m <= max_cards:
            yield b, m
            m += 1


def compile_word(model, design):
    source, coefficients = model
    b, m = design
    constant = tuple(x % b for x in entries(coefficients, b))
    return tuple(None if t is None else constant for t in source[(m-1) % len(source)])


def plan(models, max_cards=36):
    return select_experiment(
        models, designs(max_cards), lambda bm: (bm[0]**bm[1], 2*bm[1]),
        compile_word, lambda bm: permutations(range(bm[0])), evaluate)


def observe(design, order):
    b, m = design
    deck = final_deck(b**m, b, [order]*(2*m))
    return deck == list(range(len(deck))), deck


def investigate(models, max_cards=36, measure=observe):
    remaining = dict(models)
    history = []
    while len(remaining) > 1:
        decision = plan(remaining, max_cards)
        history.append(decision)
        if decision['status'] != 'PLANNED':
            break
        result, deck = measure(decision['design'], decision['choice'])
        decision.update(observed=result, deck=deck)
        remaining = {name: model for name, model in remaining.items()
                     if decision['predictions'][name] == result}
    return dict(history=history, remaining=list(remaining))


if __name__ == '__main__':
    for bound in (4, 12):
        result = investigate(competing_models(bound))
        print('coefficient bound', bound)
        for d in result['history']:
            print(d.get('cost'), d.get('choice'), d.get('predictions'), d.get('observed'))
        print('remaining', result['remaining'])
