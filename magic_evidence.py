"""Independent finite comparisons for experiments/magic-literature.md."""
from itertools import permutations


def historical_table():
    from tricks.t21_four_pile_law import law_vector

    # Hugard, The 52 Card Trick. One-based ranks for the first three deals.
    rows = "111 221 331 441 222 332 442 223 333 443 224 334 444".split()
    same = []
    for target in range(52):
        block, offset = divmod(target, 13)
        ranks = [int(c) - 1 for c in rows[offset]] + [block]
        converted = [3 - a if i % 2 == 0 else a for i, a in enumerate(ranks)]
        modern = law_vector(target + 1, 52, 4)
        if modern == converted:
            same.append(target + 1)
        for start in range(52):
            x = y = z = start
            for a, b, c in zip(ranks, converted, modern):
                x = 13*a + x//4
                y = 13*b + 12 - y//4
                z = 13*c + 12 - z//4
            assert x == y == z == target
    print("Historical, converted and t21 tables pass 2704 cases each. Equal vectors:", same)


def plants_packet():
    """Check the page 30 offset with a standard ternary force after localization."""
    from tricks.t23_six_pile_buckets import bucket_vector

    for n in range(1, 53):
        offset = 0 if n <= 27 else 25
        t = n - offset - 1
        assert 0 <= t < 27
        # Positive row convention. In the simulator's reversed-row
        # convention only the middle rank needs complementing.
        ranks = (t % 3, t // 3 % 3, t // 9)
        for start in range(27):
            x = y = start
            for i, rank in enumerate(ranks):
                x = 9 * rank + x // 3
                a = 2 - rank if i == 1 else rank
                y = 9 * a + 8 - y // 3
            assert x == y == t
            assert offset + x + 1 == n

        # Compare with t23, retaining the entire deck throughout.
        for start in range(52):
            x = start
            for rank in bucket_vector(n):
                piles = [list(range(j, 52, 6))[::-1] for j in range(6)]
                selected = piles.pop(x % 6)
                piles.insert(rank, selected)
                x = [card for pile in piles for card in pile].index(x)
            assert x + 1 == n
    print("Plants offset after localization: 1404 cases. Full-deck t23: 2704 cases.")


def two_reports():
    # Forward and inverse position permutations, independent of t16 and deck_sim.
    orders = list(permutations(range(3)))
    inverse = {o: [x for j in o for x in reversed(range(j, 52, 3))] for o in orders}
    forward = {o: [deck.index(x) for x in range(52)] for o, deck in inverse.items()}
    reach = [{(0, 51)}]
    for _ in range(7):
        reach.append({(d[x], d[y]) for d in inverse.values() for x, y in reach[-1]})
    assert list(map(len, reach)) == [1, 6, 36, 216, 997, 2009, 2597, 2652]

    def move(pair, order):
        x, y = pair
        return forward[order][x], forward[order][y]

    def report(pair):
        return tuple(x % 3 for x in pair)

    # One report-only round, then reveal the positions. Seven rounds suffice.
    for obs in {report(p) for p in reach[7]}:
        group = [p for p in reach[7] if report(p) == obs]
        assert any(all(move(p, o) in reach[6] for p in group) for o in orders)

    # Two report-only rounds, then reveal the positions. Seven cannot suffice.
    witnesses = [
        [(33, 13)], [(6, 28), (6, 37)], [(3, 1), (3, 37)],
        [(0, 31)], [(12, 1)], [(0, 16), (0, 34)],
    ]
    for first, starts in zip(orders, witnesses, strict=True):
        assert all(p in reach[7] and report(p) == (0, 1) for p in starts)
        states = [move(p, first) for p in starts]
        assert len({report(p) for p in states}) == 1
        for second in orders:
            assert any(move(p, second) not in reach[5] for p in states)
    print("Seven rounds with a reveal after one gather pass. After two they fail.")


def center_pile():
    """Our endpoint task with a restricted selection, not a Scarne reconstruction."""
    from tricks.t16_double_reveal import PERMS, back_reach, build_G, solve

    g = build_G(21)
    starts = set(permutations(range(1, 21, 3), 2))
    target = (0, 20)
    reach = [back_reach(g, 21, target, k) for k in range(6)]
    assert [len(starts & b) for b in reach] == [0, 0, 0, 3, 26, 42]
    # Every start gives report (1,1). Even revealing both positions after
    # this gather leaves an uncovered start for each possible first action.
    counts = {}
    for s, order in enumerate(PERMS):
        covered = sum((g[x][s], g[y][s]) in reach[4] for x, y in starts)
        rank = order.index(1)
        assert covered == (36, 41, 36)[rank]
        counts[rank] = covered
    assert len(counts) == 3
    policy = solve(starts, 6, target, g, {})
    assert policy is not None
    for x, y in starts:
        history = ()
        for _ in range(6):
            history += ((x % 3, y % 3),)
            s = policy[history]
            x, y = g[x][s], g[y][s]
        assert (x, y) == target
    print("Center-pile endpoint model: 5 full-information, 6 reports. All 42 pairs pass.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    historical_table()
    plants_packet()
    two_reports()
    center_pile()
