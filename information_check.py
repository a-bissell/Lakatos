"""Target-by-target verification independent of the campaign's bitset solver."""
from functools import lru_cache
from itertools import permutations

from deck_sim import deal_into_piles, gather_order


def check(n, target, full, reports, blind):
    """Three piles. blind = report-only rounds before exact positions are revealed."""
    orders = list(permutations(range(3)))
    starts = frozenset(permutations(range(n), 2))
    # Build arithmetic position maps, separately grounded in the physical simulator.
    lengths = [len(range(j, n, 3)) for j in range(3)]
    moves = []
    for order in orders:
        ends = [sum(lengths[j] for j in order[:order.index(i)+1]) for i in range(3)]
        move = [ends[x % 3] - 1 - x // 3 for x in range(n)]
        deck = gather_order(deal_into_piles(list(range(n)), 3), order)
        assert [deck[i] for i in move] == list(range(n))
        moves.append(move)

    reach = [{target}]
    for _ in range(full):
        reach.append({(x, y) for x, y in starts
                      if any((m[x], m[y]) in reach[-1] for m in moves)})
    assert all(level != starts for level in reach[:-1]) and reach[-1] == starts
    # Once universal, exact full-information reachability stays universal.
    reach.extend([starts] * (reports - full))

    def actions(group):
        for s, m in enumerate(moves):
            yield s, frozenset((m[x], m[y]) for x, y in group)

    policy = {}

    @lru_cache(None)
    def win(state, k, hidden):
        if not state <= reach[k]:
            return False
        if not hidden:
            return True
        groups = {}
        for x, y in state:
            groups.setdefault((x % 3, y % 3), []).append((x, y))
        for obs, group in groups.items():
            for s, child in actions(group):
                if win(child, k-1, hidden-1):
                    policy[state, k, obs] = s, child
                    break
            else:
                return False
        return True

    # Losing at reports-1 even with a later reveal implies the ordinary lower bound.
    assert not win(starts, reports-1, blind)
    assert win(starts, reports, reports)
    histories = {}
    for x, y in starts:
        state = starts
        history = ()
        deck = list(range(n))
        for k in range(reports, 0, -1):
            piles = deal_into_piles(deck, 3)
            obs = tuple(next(i for i, pile in enumerate(piles) if card in pile)
                        for card in (x, y))
            history += (obs,)
            s, state = policy[state, k, obs]
            assert histories.setdefault(history, s) == s
            deck = gather_order(piles, orders[s])
            assert (deck.index(x), deck.index(y)) in state
        assert (deck.index(x), deck.index(y)) == target
    print(n, target, [len(level) for level in reach[:full+1]],
          f"full={full} reports={reports} verified={len(starts)}")

    if n == 14 and target == (3, 10):
        # Row s lists starts with the same two reports if the first action is s.
        rows = [[(3, 1), (12, 1)], [(0, 1), (0, 10)], [(0, 10), (9, 1)],
                [(0, 4), (0, 13), (9, 4)], [(12, 1), (12, 10)], [(0, 1), (9, 1)]]
        for m, row in zip(moves, rows):
            assert {(x % 3, y % 3) for x, y in row} == {(0, 1)}
            after = [(m[x], m[y]) for x, y in row]
            assert len({(x % 3, y % 3) for x, y in after}) == 1
            assert all(not child <= reach[3] for _, child in actions(after))
    win.cache_clear()


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    check(14, (3, 10), 4, 6, 2)
    check(24, (0, 23), 5, 7, 2)
    check(25, (0, 24), 5, 7, 2)
    check(52, (0, 51), 7, 8, 2)
    check(52, (10, 19), 6, 8, 3)
    check(73, (2, 26), 8, 11, 3)
    check(82, (0, 81), 8, 11, 4)
