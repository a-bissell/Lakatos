"""Boundary, model and mutation tests. Run with assertions enabled."""
from itertools import permutations, product

from deck_sim import deal_into_piles, gather_order
from information_family import rank_word
from information_check import check as exact_depths
from information_reverse import accepts, digits, extend, check, verify_cover


def physical_maps(n):
    piles = deal_into_piles(list(range(n)), 3)
    moves = []
    for order in permutations(range(3)):
        deck = gather_order(piles, order)
        moves.append([deck.index(i) for i in range(n)])
    return moves


def compare(k):
    """Compute winning starts for the restricted prefix directly on physical decks."""
    p = 3**k
    n = 3*p-3
    m = n//2
    moves = physical_maps(n)
    pairs = set(permutations(range(n), 2))
    good = set()
    extended = set()
    for x, y in pairs:
        for w in (y-m, y+m):
            if 0 <= w < 3*p and all(x//3**i % 3 != w//3**i % 3 for i in range(k+1)):
                good.add((x, y))
                if w >= n:
                    extended.add((x, y))
    # Some high auxiliary values w are legal even though w is not a card.
    assert extended
    # Anchor the positive-coordinate prefix at its final time.
    for _ in range(k):
        good = {(x, y) for x, y in pairs if any((g[x], g[y]) in good for g in moves)}
    if k % 2:
        good = {(n-1-x, n-1-y) for x, y in good}
    # Compare every high-digit pair separately, without antichain reduction.
    for word in product(digits, repeat=k):
        state = (True, True, True, frozenset([None]))
        a = b = 0
        for x, y in word:
            state = extend(state, x, y)
            a, b = 3*a+x, 3*b+y
        for i, j in digits:
            pair = 3*a+i, 3*b+j
            assert (pair in pairs) == (not state[1] and not state[2]
                                       and not (state[0] and i == j))
            if pair in pairs:
                terminal = any(eq == (i == j) and h == l == 0 and u == c and w == d
                               for c, d, _, h, l, u, w, eq in state[3])
                assert terminal == (pair in good)
        assert accepts(state) == all((3*a+i, 3*b+j) in good
                                     for i, j in digits if (3*a+i, 3*b+j) in pairs)
    print(f"k={k}: direct suffix criterion after prefix succeeds on {len(good)}/{len(pairs)}")
    if k == 2:
        assert pairs-good == {(21, 6), (22, 7), (23, 8)}
    else:
        assert good == pairs


def delayed_obstruction(k):
    """Test all compatible histories of the adversary against every physical action."""
    p = 3**k
    n = 3*p-3
    moves = physical_maps(n)
    intervals = {tuple(range(n))}
    for _ in range(k-1):
        nxt = set()
        for positions in intervals:
            groups = [positions[j::3] for j in range(3)]
            for group in groups:
                if len(group) == len(groups[0]):
                    for g in moves:
                        nxt.add(tuple(sorted(g[x] for x in group)))
        intervals = nxt
    for positions in intervals:
        assert len(positions) == 9 and positions[-1]-positions[0] == 8
        groups = [positions[j::3] for j in range(3)]
        # A single report pair must defeat every order; the start can depend on it.
        assert any(all(any(abs(g[x]-g[y]) in (p, 2*p) for x in a for y in b)
                       for g in moves) for a, b in permutations(groups, 2))
    print(f"k={k}: obstruction survives in all {len(intervals)} final intervals")


def large_words():
    for k in (3, 4, 12, 100, 600):
        p = 3**k
        n = 3*p-3
        for x, y in [(0, 1), (n-1, n-2), (n//2, 0), (0, p), (2*p, 0)]:
            word = rank_word(k, x, y)
            assert len(word) == 2*k+1
            for a, b in word:
                assert 0 <= a < 3 and 0 <= b < 3
                assert (a == b) == (x % 3 == y % 3)
                x, y = (p-1)*a+x//3, (p-1)*b+y//3
            assert (x, y) == (0, n//2)
    print("25 boundary rank words replayed through k=600")


def negative_controls(cover):
    # Remove all already-distinct valid prefixes or corrupt a terminal.
    for bad in ({node for node in cover if any(node[:3])},
                cover | {(False, False, False, frozenset())}):
        try:
            verify_cover(bad)
        except AssertionError:
            continue
        raise AssertionError("invalid cover accepted")
    print("Incomplete and corrupt covers rejected")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    compare(2)
    exact_depths(24, (0, 12), 6, 7, 6)
    compare(3)
    for k in range(3, 7):
        delayed_obstruction(k)
    large_words()
    negative_controls(check())
