"""Compare exact returns under restricted gathers and scheduled orders."""
from itertools import combinations

import invariants as inv
import multiround as multi


def parity(order):
    return sum(x > y for x, y in combinations(order, 2)) % 2


def families(b):
    identity = tuple(range(b))
    reverse = identity[::-1]
    orders = inv.all_orders(b)
    return {
        'all': orders,
        'cyclic': [identity[i:] + identity[:i] for i in range(b)],
        'reversal': [identity, reverse],
        'even': [o for o in orders if parity(o) == 0],
        'fixed': [identity],
        'alternating': [identity, reverse],
    }


def alternating_return(values, maps, limit):
    """Test both initial phases. Independent order choices are not allowed."""
    paths = [list(range(len(values))) for _ in maps]
    for r in range(1, limit + 1):
        for phase, path in enumerate(paths):
            step = maps[(phase + r - 1) % 2]
            paths[phase] = [step[i] for i in path]
        if all([values[i] for i in path] == values for path in paths):
            return r
    return None


def orientation(ps, ctx):
    """Signed orientation of three labeled symbols in a four-symbol column."""
    total = 0
    for col in zip(*(ctx['D'][p] for p in ps)):
        if len(set(col)) == 3:
            total += (-1) ** parity(col + (6 - sum(col),))
    return total


def pool(b):
    qs = inv.quantities(weighted=True, modular=True, strides=(2, 3), distances=True)
    if b == 4:
        qs.append(inv.Quantity('triple orientation sum', 3, 'radix', orientation))
    return qs


def search(m=2, b=4, limit=4):
    """Return the first universal period per quantity and gather family."""
    if m < 1 or b < 2 or limit < 1:
        raise ValueError('Expected positive width and limit, radix >= 2')
    n = b ** m
    groups = families(b)
    tables, rows = {}, []
    for q in pool(b):
        if q.arity not in tables:
            states, maps = multi.transitions(n, b, q.arity, groups['all'])
            tables[q.arity] = states, dict(zip(groups['all'], maps))
        states, maps = tables[q.arity]
        ctx = inv.context(n, b, q)
        values = [q.fn(ps, ctx) for ps in states]
        if len(set(values)) < 2:
            continue
        periods = {}
        for name, orders in groups.items():
            test = alternating_return if name == 'alternating' else multi.first_return
            periods[name] = test(values, [maps[o] for o in orders], limit)
        rows.append((q, periods))
    return rows


def preserving_orders(q, m, b):
    """All one-round gathers preserving q on every tracked tuple."""
    orders = inv.all_orders(b)
    states, maps = multi.transitions(b**m, b, q.arity, orders)
    ctx = inv.context(b**m, b, q)
    values = [q.fn(ps, ctx) for ps in states]
    return [o for o, mapping in zip(orders, maps)
            if all(values[i] == v for i, v in zip(mapping, values))]


def summarize(rows, m=2, b=4, limit=4):
    # A universal consequence is valid on every subfamily. Never infer
    # a universal match from agreement on a restricted set of orders.
    cache, partitions = {}, {}
    print('enumerated', len(pool(b)), 'nonconstant', len(rows))
    for name, orders in families(b).items():
        n = b**m
        _, maps = multi.transitions(n, b, 1, orders)
        test = alternating_return if name == 'alternating' else multi.first_return
        reset = test(list(range(n)), maps, limit)
        hits = [(q, p[name]) for q, p in rows if p[name]]
        extra = [(q, p[name]) for q, p in rows if p[name] and
                 (not p['all'] or p[name] % p['all'])]
        known = 0
        for q, period in hits:
            key = (q.name, period)
            if key not in cache:
                cache[key] = multi.oracle(q, m, b, period)['verdict']
            known += cache[key] == 'MATCHED'
        distinct = {}
        for q, period in extra:
            if reset and period >= reset:
                continue
            if q.name not in partitions:
                partitions[q.name] = inv._partition_key(q, n, b)
            distinct.setdefault((period, q.arity, partitions[q.name]), q.name)
        print(name, 'returns', len(hits), 'universal matches', known,
              'restriction dependent', len(extra), 'deck reset', reset,
              'distinct before reset', len(distinct))
        for (period, _, _), label in distinct.items():
            print(' ', period, label, cache[label, period])


if __name__ == '__main__':
    rows = search()
    summarize(rows)
    for q, _ in rows:
        if q.name in ('pair digit-circular count (lens=radix)',
                      'pair digit-gap count (lens=radix)',
                      'triple orientation sum', 'card digits sum-mod (lens=2)'):
            print(q.name, 'preserved by', preserving_orders(q, 2, 4))
