"""Cross-check the block search by explicit replay and position arithmetic."""
from itertools import permutations

import invariants as inv
import multiround as multi


def arithmetic_check(q, m, b, period):
    # Use the closed-form position update instead of the deck simulator.
    n = b ** m
    size = n // b
    ctx = inv.context(n, b, q)
    values = {ps: q.fn(ps, ctx) for ps in permutations(range(n), 2)}
    # Pull back along a single reference suffix. Every possible first
    # order must give that same next layer on every ordered pair.
    previous = values
    for r in range(1, period + 1):
        layer = None
        for order in permutations(range(b)):
            dest = [(order.index(p % b) + 1) * size - 1 - p // b for p in range(n)]
            actual = {ps: previous[dest[ps[0]], dest[ps[1]]] for ps in values}
            if layer is None:
                layer = actual
            assert actual == layer
        assert (layer == values) == (r == period)
        previous = layer
    return len(values) * r * len(inv.all_orders(b))


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    for m, expected in [(2, 7), (3, 8), (4, 8)]:
        counts, hits = multi.search(m)
        assert len(hits) == expected
        assert counts['total'] == sum(counts[k] for k in ('constant', 'fixed', 'rejected')) + expected
        for q, period in hits:
            assert q.arity == 2
            for r in range(1, period + 1):
                ok, witness, _, _ = inv.claim_holds(q, 'fixed', 2**m, 2, inv.all_orders(2), r)
                assert ok == (r == period), (q.name, r, witness)
            for b in (2, 3):
                assert multi.oracle(q, m, b, period).get('family') == 'LibraryInvariant'
                assert multi.oracle(q, m, b, 1)['verdict'] == 'NOT_MATCHED'
        print('width', m, 'replayed', len(hits))

    by_name = {q.name: q for q, _ in hits}
    for step in (2, 3):
        q = by_name[f'pair digit-equal stride-{step} (lens=radix)']
        for m, b, period in [(3, 4, 3), (5, 2, 5), (6, 2, step)]:
            checks = arithmetic_check(q, m, b, period)
            print(q.name, (m, b), 'first return', period, 'transition checks', checks)
        assert multi.oracle(q, 6, 2, step, 'partial')['verdict'] == 'ABSTAIN'
        assert multi.oracle(q, 6, 2, 0)['verdict'] == 'NOT_MATCHED'
        assert multi.oracle(q, 6, 2, -1)['verdict'] == 'NOT_MATCHED'
        assert multi.oracle(q, 6, 2, 2 * step)['verdict'] == 'MATCHED'
        assert multi.oracle(q, 5, 2, step)['verdict'] == 'NOT_MATCHED'
        ok, witness, _, _ = inv.claim_holds(q, 'fixed', 15, 2, inv.all_orders(2), 4)
        assert not ok
        print('N=15, b=2, rounds=4', witness)

    # Compare the early rejection rule against direct replay, including
    # quantities with order-dependent transitions and single-card features.
    for arity in (1, 2):
        states, maps = multi.transitions(9, 3, arity)
        for q in inv.quantities():
            if q.arity != arity:
                continue
            ctx = inv.context(9, 3, q)
            result = multi.first_return([q.fn(ps, ctx) for ps in states], maps, 3)
            direct = next((r for r in range(1, 4) if inv.claim_holds(
                q, 'fixed', 9, 3, inv.all_orders(3), r)[0]), None)
            assert result == direct, q.name
    print('MULTIROUND ACCEPTANCE PASS')


if __name__ == '__main__':
    main()
