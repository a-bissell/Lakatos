"""Compare the optional triple grammar to v2 and cross-check held-out packets."""
from itertools import permutations, product
from time import perf_counter

import invariants as inv


def independent_check(q, b, m, rounds):
    # Reconstruct column diversity using only the three pair predicates.
    n = b ** m
    ctx = inv.context(n, b, q)
    values = {}
    for ps in permutations(range(n), 3):
        columns = []
        for j in range(m):
            x, y, z = [(p // b ** j) % b for p in ps]
            equal_pairs = (x == y) + (x == z) + (y == z)
            columns.append({0: 3, 1: 2, 3: 1}[equal_pairs])
        values[ps] = tuple(columns)
        assert values[ps] == q.fn(ps, ctx)

    # Direct position arithmetic, independent of the simulator and transport.
    count = 0
    size = n // b
    for orders in product(permutations(range(b)), repeat=rounds):
        dest = list(range(n))
        for order in orders:
            dest = [(order.index(p % b) + 1) * size - 1 - p // b for p in dest]
        for (x, y, z), before in values.items():
            after = values[dest[x], dest[y], dest[z]]
            assert after == tuple(before[(j + rounds) % m] for j in range(m))
            count += 1
    return count


def main():
    if not __debug__:
        raise RuntimeError("Acceptance checks require assertions")
    for triples in (False, True):
        start = perf_counter()
        report, pilot, kept = inv.search(triples=triples, verbose=False)
        print(f"{triples=} {pilot} cases={report['cases']} seconds={perf_counter()-start:.2f}")
        assert len(kept) == 1 + triples
        assert len(report['rows']) == 2 * len(kept)
        for row in report['rows']:
            print(row['name'], row['disposition'], row['detail'][:150])
            if row['name'].endswith('[any N]'):
                assert row['disposition'] == 'REFUTED'
            else:
                assert row['disposition'] == 'SURVIVOR'
                assert row['status'] == 'ROBUST_CONJECTURE'
                assert row['scope'] == 'exhaustive'
    (q, transport), = [(q, t) for q, t in kept if q.arity == 3]
    assert transport == 'cycle-left'
    for config in [(2, 4, 2), (3, 3, 1), (4, 2, 1)]:
        print(config, independent_check(q, *config))
    print('TRIPLE ACCEPTANCE PASS')


if __name__ == '__main__':
    main()
