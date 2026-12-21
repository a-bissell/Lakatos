"""Can the finite-domain learner detect a restriction outside its vocabulary?"""
import argparse
import json
from itertools import product
from pathlib import Path
from random import Random

from gather_repair import ORDERS, subgroups
from invariants import final_deck
from lakatos.protocols import exhaustive
from lakatos.repair import repair_domain

LEDGER = Path(__file__).parent / 'experiments' / 'reset-repair.json'


def reset_tests():
    def check(i, position, deck):
        if deck[position] != position:
            return dict(order=list(ORDERS[i]), position=position, card=deck[position])

    @exhaustive
    def test(i):
        deck = final_deck(16, 4, [ORDERS[i]] * 4)
        for p in range(16):
            witness = check(i, p, deck)
            if witness:
                return False, witness, p+1
        return True, None, 16

    def replay(i, w):
        return check(i, w['position'], final_deck(16, 4, [ORDERS[i]] * 4))
    return test, replay


def arithmetic_resets(width):
    """Follow each card forward independently of the deck simulator."""
    n = 4**width
    valid = set()
    for i, order in enumerate(ORDERS):
        for start in range(n):
            p = start
            for _ in range(2*width):
                p = (order.index(p % 4)+1)*(n//4)-1-p//4
            if p != start:
                break
        else:
            valid.add(i)
    return valid


def closure_failure(valid):
    for i, j in product(sorted(valid), repeat=2):
        composed = tuple(ORDERS[i][x] for x in ORDERS[j])
        k = ORDERS.index(composed)
        if k not in valid:
            return [i, j, k]
    raise AssertionError('Expected a failure of closure')


def digit_prediction(width):
    """Post-fit diagnostic only. Each digit sees width-1 complements per cycle."""
    predicted = set()
    for i, order in enumerate(ORDERS):
        rank = [order.index(x) for x in range(4)]
        step = rank if width % 2 else [3-r for r in rank]
        if all(step[step[x]] == x for x in range(4)):
            predicted.add(i)
    return predicted


def shuffled(groups, valid, test, replay):
    for seed in range(20):
        order = list(range(24))
        Random(seed).shuffle(order)
        space = {frozenset(order.index(i) for i in h): desc for h, desc in groups.items()}

        @exhaustive
        def attack(i):
            return test(order[i])

        def reuse(i, witness):
            return replay(order[i], witness)

        for probe in (None, reuse):
            run = repair_domain('shuffled reset', attack, space, replay=probe)
            assert run['stop'] == 'OUTSIDE_VOCABULARY', (seed, run['stop'])
            assert {order[i] for i in run['coverage']['valid']} == valid


def experiment():
    test, replay = reset_tests()
    groups = subgroups()
    runs = {}
    for key, probe in [('single', None), ('replay', replay)]:
        for exact in (False, True):
            name = key + ('_exact' if exact else '_subset')
            runs[name] = repair_domain('16-card reset after four identical gathers',
                                      test, groups, replay=probe, require_exact=exact)
    valid = arithmetic_resets(2)
    assert len(valid) == 10 and valid == arithmetic_resets(4)
    for width in (1, 2, 3, 4):
        assert digit_prediction(width) == arithmetic_resets(width)
    assert digit_prediction(3) != valid
    assert len(groups) == 30 and all(len(g) != 10 for g in groups)
    assert runs['single_subset']['stop'] == 'NO_CONSISTENT_DOMAIN'
    subset = runs['replay_subset']
    assert subset['stop'] == 'SURVIVED' and len(subset['selected']) == 4
    assert set(subset['selected']) < valid
    for key in ('single_exact', 'replay_exact'):
        run = runs[key]
        assert run['stop'] == 'OUTSIDE_VOCABULARY' and 'selected' not in run
        assert set(run['coverage']['valid']) == valid
    audit = runs['replay_exact']['coverage']
    assert audit['omitted'] == sorted(valid - set(subset['selected']))
    shuffled(groups, valid, test, replay)

    # Positive control only. Supply the missing set after blind inference.
    expanded = dict(groups)
    expanded[frozenset(valid)] = ['explicit control']
    fit = repair_domain('expanded control', test, expanded, replay=replay)
    assert fit['stop'] == 'SURVIVED' and set(fit['selected']) == valid
    assert repair_domain('budget', test, groups, max_repairs=0)['stop'] == 'BUDGET_EXHAUSTED'
    assert repair_domain('sample', lambda i: test(i), groups)['stop'] == 'INCONCLUSIVE_SCOPE'

    @exhaustive
    def empty(i):
        return False, i, 1
    assert repair_domain('empty', empty, groups)['stop'] == 'EMPTY_DOMAIN'
    failure = closure_failure(valid)
    print('valid', sorted(valid), 'subset', subset['selected'], 'omitted', audit['omitted'])
    print('closure failure', failure, 'shuffled trials 40/40')
    return dict(orders=[list(o) for o in ORDERS], runs=runs, closure_failure=failure,
                independently_verified=sorted(valid), expanded_control=fit)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    result = experiment()
    if args.record:
        with LEDGER.open('x', encoding='utf-8') as stream:
            json.dump(result, stream, indent=2)
            stream.write('\n')
    else:
        assert result == json.loads(LEDGER.read_text(encoding='utf-8'))
        print('RESET REPAIR REPLAY PASS')
