"""Replay constructive witnesses and cross-check small horizons independently."""
from itertools import permutations
from random import Random

from deck_sim import deal_into_piles, gather_order
from information_check import check
from information_family import rank_word


def replay(k, x, y):
    n = 3**(k+1)-3
    # The full-information word has odd length. Reflect the input so the
    # last coordinate system agrees with the physical target.
    word = rank_word(k, n-1-x, n-1-y)
    deck = list(range(n))
    for i, (a, b) in enumerate(word):
        piles = deal_into_piles(deck, 3)
        j, l = deck.index(x) % 3, deck.index(y) % 3
        if i % 2:
            a, b = 2-a, 2-b
        order = next(o for o in permutations(range(3)) if o[a] == j and o[b] == l)
        deck = gather_order(piles, order)
    assert len(word) == 2*k+1 and (deck[0], deck[n//2]) == (x, y)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    for x, y in permutations(range(78), 2):
        replay(3, x, y)
    print("Physical full-information replay: all 6006 starts at k=3")
    random = Random(20261221)
    for k in range(4, 8):
        n = 3**(k+1)-3
        for _ in range(20):
            replay(k, *random.sample(range(n), 2))
        print(f"Physical full-information replay: 20 seeded starts at k={k}")
    for k in (3, 4):
        n = 3**(k+1)-3
        check(n, (0, n//2), 2*k+1, 3*k+1, k)
