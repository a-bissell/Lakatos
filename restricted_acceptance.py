"""Independent checks for three restricted one-round invariants."""
from itertools import permutations
from math import prod

import invariants as inv
import multiround as multi
import restricted as reg


def sign(xs):
    v = prod(y - x for i, x in enumerate(xs) for y in xs[i+1:])
    return (v > 0) - (v < 0)


def score(ps, m, b, family):
    total = 0
    for j in range(m):
        col = tuple((p // b**j) % b for p in ps)
        if family == 'even':
            total += sign(col + (6 - sum(col),))
        else:
            gap = abs(col[0] - col[1])
            total += min(gap, b-gap) if family == 'cyclic' else gap
    return total


def verify(q, m, b, family):
    n = b**m
    ctx = inv.context(n, b, q)
    values = {}
    for ps in permutations(range(n), q.arity):
        values[ps] = score(ps, m, b, family)
        assert q.fn(ps, ctx) == values[ps]
    assert len(set(values.values())) > 1
    orders = reg.families(b)[family]
    witness = None
    for order in permutations(range(b)):
        if family == 'even':
            assert (order in orders) == (sign(order) == 1)
        allowed = order in orders
        if not allowed and witness:
            continue
        dest = [(order.index(p % b)+1)*(n//b)-1-p//b for p in range(n)]
        for ps, before in values.items():
            after = values[tuple(dest[p] for p in ps)]
            if before != after:
                assert not allowed, (order, ps)
                witness = order, ps, before, after
                break
    assert witness
    print(family, 'packet', n, 'piles', b, 'cases', len(values)*len(orders),
          'outside-family witness', witness)


def schedules(rows):
    identity, reverse = reg.families(4)['alternating']
    for family in ('fixed', 'alternating'):
        for r in range(1, 5):
            starts = (0, 1) if family == 'alternating' else (0,)
            for start in starts:
                orders = [(identity, reverse)[(i+start) % 2] if family == 'alternating'
                          else identity for i in range(r)]
                assert (inv.final_deck(16, 4, orders) == list(range(16))) == (r == 4)
    # Replay both alternating phases directly, independent of the map composition.
    for q, periods in rows:
        if periods['alternating'] == periods['reversal']:
            continue
        ctx = inv.context(16, 4, q)
        for r in range(1, periods['alternating']+1):
            holds = True
            for a, b in ((identity, reverse), (reverse, identity)):
                dest = inv.inverse(inv.final_deck(16, 4, ([a, b]*2)[:r]))
                if any(q.fn(ps, ctx) != q.fn(tuple(dest[p] for p in ps), ctx)
                       for ps in inv.tracked(16, q.arity)):
                    holds = False
                    break
            assert holds == (r == periods['alternating'])


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    rows = reg.search()
    assert len(rows) == 521
    assert [sum(p[f] is not None for _, p in rows)
            for f in reg.families(4)] == [28, 99, 170, 29, 521, 521]
    by_name = {q.name: (q, p) for q, p in rows}
    groups = reg.families(4)
    expected = {key: set(groups[key]) for key in ('cyclic', 'reversal', 'even')}
    expected['cyclic'].update(o[::-1] for o in groups['cyclic'])
    binary, _ = by_name['card digits sum-mod (lens=2)']
    for m in (2, 3, 4):
        keep = set(reg.preserving_orders(binary, m, 4))
        for o in groups['all']:
            for p in range(4**m):
                high, low = divmod(p, 4)
                new = (o.index(low) + 1) * 4**(m-1) - high - 1
                if bin(p).count('1') % 2 != bin(new).count('1') % 2:
                    assert o not in keep
                    break
            else:
                assert o in keep
        assert len(keep) == 4
        print('binary parity', 4**m, 'cards, preserving orders', sorted(keep))
    for family, label in [('cyclic', 'pair digit-circular count (lens=radix)'),
                          ('reversal', 'pair digit-gap count (lens=radix)'),
                          ('even', 'triple orientation sum')]:
        q, periods = by_name[label]
        assert set(reg.preserving_orders(q, 2, 4)) == expected[family]
        assert periods[family] == 1 and periods['all'] is None
        assert multi.oracle(q, 2, 4, 1)['verdict'] == 'NOT_MATCHED'
        assert inv.claim_holds(q, 'fixed', 16, 4, reg.families(4)[family])[0]
        assert not inv.claim_holds(q, 'fixed', 16, 4, inv.all_orders(4))[0]
        verify(q, 2, 4, family)
        verify(q, 3, 4, family)
        if family != 'even':
            verify(q, 3, 5, family)
    schedules(rows)
    print('RESTRICTED ACCEPTANCE PASS')


if __name__ == '__main__':
    main()
