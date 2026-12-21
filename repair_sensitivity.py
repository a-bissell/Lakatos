"""Vary attack and tie-break order while keeping the identity first."""
from random import Random

from gather_repair import NAMES, ORDERS, pool, replay_test, subgroups, training_test
from lakatos.protocols import exhaustive
from lakatos.repair import repair_domain
from repair_acceptance import expected


def trial(q, groups, order, reuse):
    # Relabel only the search choices. Score the original gather orders.
    labels = {choice: i for i, choice in enumerate(order)}
    space = {frozenset(labels[x] for x in h): desc for h, desc in groups.items()}
    check = training_test(q)
    replay = replay_test(q)

    @exhaustive
    def attack(i):
        return check(order[i])

    def reuse_witness(i, witness):
        return replay(order[i], witness)

    run = repair_domain(q.name, attack, space, replay=reuse_witness if reuse else None)
    return run['stop'], {order[i] for i in run.get('selected', [])}, len(run['history'])-1


if __name__ == '__main__':
    groups = subgroups()
    quantities = {q.name: q for q in pool(4)}
    for name, target in zip(NAMES, expected()):
        for reuse in (False, True):
            outcomes = []
            for seed in range(20):
                tail = list(range(1, len(ORDERS)))
                Random(seed).shuffle(tail)
                stop, choices, repairs = trial(quantities[name], groups, [0]+tail, reuse)
                result = 'exact' if choices == target else stop
                outcomes.append((result, repairs))
            print(name, 'replay', reuse, 'exact', sum(s == 'exact' for s, _ in outcomes),
                  'of 20', 'per seed', outcomes)
