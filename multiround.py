"""Search for the first positive round count restoring a quantity exactly."""
from time import perf_counter

import invariants as inv
from novelty_oracle import Candidate, SuppressedLog, classify


def transitions(n, b, arity, orders=None):
    states = inv.tracked(n, arity)
    index = {ps: i for i, ps in enumerate(states)}
    maps = []
    for order in inv.all_orders(b) if orders is None else orders:
        dest = inv.inverse(inv.final_deck(n, b, [order]))
        maps.append([index[tuple(dest[p] for p in ps)] for ps in states])
    return states, maps


def first_return(values, maps, limit):
    """Pull values back one round at a time over every possible order.

    If two orders disagree at a state, no longer block can restore the
    quantity universally. Every prefix is a permutation, so some start
    reaches that state and the two suffixes still disagree.
    """
    current = values
    for r in range(1, limit + 1):
        next_values = [current[i] for i in maps[0]]
        for mapping in maps[1:]:
            if any(current[i] != v for i, v in zip(mapping, next_values)):
                return None
        if next_values == values:
            return r
        current = next_values
    return None


def search(width, radices=(2, 3), limit=4):
    """Require the same minimal period on every requested radix."""
    radices = tuple(radices)
    if width < 1 or limit < 1 or not radices or min(radices) < 2:
        raise ValueError('Use positive width and limit and radices >= 2')
    pool = inv.quantities(weighted=True, modular=True, strides=(2, 3))
    counts = dict(total=len(pool), constant=0, fixed=0, rejected=0)
    tables = {}
    hits = []
    for q in pool:
        periods = []
        for b in radices:
            n = b ** width
            key = (b, q.arity)
            if key not in tables:
                tables[key] = transitions(n, b, q.arity)
            states, maps = tables[key]
            ctx = inv.context(n, b, q)
            values = [q.fn(ps, ctx) for ps in states]
            if len(set(values)) == 1:
                counts['constant'] += 1
                break
            period = first_return(values, maps, limit)
            if period is None or (periods and period != periods[0]):
                counts['rejected'] += 1
                break
            periods.append(period)
        else:
            if periods[0] == 1:
                counts['fixed'] += 1
            else:
                hits.append((q, periods[0]))
    return counts, hits


def oracle(q, m, b, rounds, scope='exhaustive'):
    n = b ** m
    ctx = inv.context(n, b, q)
    cand = Candidate(q.name, n, 'invariant', arity=q.arity, radix=b,
                     quantity=lambda ps: q.fn(ps, ctx), sample_scope=scope,
                     invariant_rounds=rounds)
    return classify(cand, SuppressedLog())


if __name__ == '__main__':
    for m in (2, 3, 4):
        start = perf_counter()
        counts, hits = search(m)
        print('width', m, counts, 'hits', len(hits))
        for q, period in hits:
            results = [oracle(q, m, b, period).get('family', 'review') for b in (2, 3)]
            print(period, q.name, *results)
        print(f'{perf_counter()-start:.3f}s')
