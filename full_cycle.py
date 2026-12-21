"""Small exhaustive checks of the full-cycle reachability argument."""
from collections import defaultdict
from itertools import combinations, permutations, product

import invariants as inv


def check(m, b, arity):
    n = b ** m
    classes = defaultdict(set)
    for ps in permutations(range(n), arity):
        key = tuple((x // b**j) % b == (y // b**j) % b
                    for j in range(m) for x, y in combinations(ps, 2))
        classes[key].add(ps)
    maps = [inv.inverse(inv.final_deck(n, b, orders))
            for orders in product(inv.all_orders(b), repeat=m)]
    for group in classes.values():
        for ps in group:
            reached = {tuple(dest[p] for p in ps) for dest in maps}
            if reached != group:
                raise AssertionError((m, b, arity, ps, reached ^ group))
    print((m, b, arity), 'classes', len(classes),
          'paths', len(maps) * sum(map(len, classes.values())))


if __name__ == '__main__':
    for m, b in [(3, 2), (2, 3), (2, 4)]:
        for arity in (1, 2, 3):
            check(m, b, arity)
    print('FULL CYCLE PASS')
