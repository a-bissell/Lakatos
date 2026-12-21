"""Learn gather restrictions at 16 cards without using family labels."""
from itertools import permutations

import invariants as inv
from lakatos.protocols import exhaustive
from lakatos.repair import repair_domain
from restricted import pool

ORDERS = tuple(permutations(range(4)))
NAMES = ('card digits sum-mod (lens=2)', 'pair digit-gap count (lens=radix)',
         'pair digit-circular count (lens=radix)', 'triple orientation sum')


def subgroups():
    """Breadth-first generator extension gives shortest generating lists."""
    index = {p: i for i, p in enumerate(ORDERS)}
    table = [[index[tuple(p[i] for i in q)] for q in ORDERS] for p in ORDERS]
    queue = [frozenset([0])]
    groups = {queue[0]: []}
    for group in queue:
        for g in range(len(ORDERS)):
            if g in group:
                continue
            generators = groups[group] + [g]
            reached, todo = set(group), list(group)
            while todo:
                x = todo.pop()
                for y in generators:
                    z = table[x][y]
                    if z not in reached:
                        reached.add(z)
                        todo.append(z)
            child = frozenset(reached)
            if child not in groups:
                groups[child] = generators
                queue.append(child)
    return groups


def training_test(q):
    ctx = inv.context(16, 4, q)
    states = inv.tracked(16, q.arity)

    @exhaustive
    def test(i):
        order = ORDERS[i]
        dest = inv.inverse(inv.final_deck(16, 4, [order]))
        for count, ps in enumerate(states, 1):
            before = q.fn(ps, ctx)
            after = q.fn(tuple(dest[p] for p in ps), ctx)
            if before != after:
                return False, dict(order=list(order), positions=list(ps),
                                   before=before, after=after), count
        return True, None, len(states)
    return test


def replay_test(q):
    ctx = inv.context(16, 4, q)

    def replay(i, witness):
        order = ORDERS[i]
        dest = inv.inverse(inv.final_deck(16, 4, [order]))
        ps = witness['positions']
        after = q.fn(tuple(dest[p] for p in ps), ctx)
        if after != witness['before']:
            return dict(witness, order=list(order), after=after)
    return replay


def learn(replay=True):
    hypotheses = subgroups()
    quantities = {q.name: q for q in pool(4)}
    return [repair_domain(name, training_test(quantities[name]), hypotheses,
                          replay=replay_test(quantities[name]) if replay else None)
            for name in NAMES]


if __name__ == '__main__':
    for run in learn():
        print(run['name'], run['stop'], len(run['history'])-1, run.get('selected'))
