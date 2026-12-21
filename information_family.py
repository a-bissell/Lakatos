"""Finite-state proof for three-pile targeting on N = 3^(k+1)-3.

See PROOF_information.md for the arithmetic and the induction on layers.
Python's // and % use floor division, including for negative carries.
"""
from collections import defaultdict
from functools import lru_cache
from itertools import product

DIGITS = list(product(range(3), repeat=2))
RANKS = {eq: [(a, b) for a, b in DIGITS if (a == b) == eq] for eq in (False, True)}


def initial(eq):
    # Guess the two eventual high quotients and the sign of the half-deck
    # shift. Column zero of the intermediate positions must already differ.
    return frozenset((c, d, sign, 0, 0, c//3, d//3, eq)
                     for c, d, sign in product(range(-3, 3), range(-3, 3), (-1, 1))
                     if c % 3 != d % 3)


def steps(state, x, y):
    """Read one pair of input trits and choose the preceding rank digits."""
    c, d, sign, bx, by, u, w, eq = state
    for a, b in RANKS[eq]:
        # Check digit i of 3A+c and 3B+d+sign*M.
        if (a+u) % 3 == (b+w+sign) % 3:
            continue
        # Digit subtraction in x-3A and y-3B. X,Y range from -3 to 2.
        X, Y = x-a-bx, y-b-by
        U, W = (a+u)//3, (b+w+sign)//3
        final = X == c and Y == d and U == W == 0
        child = (c, d, sign, int(X < 0), int(Y < 0), U, W, X % 3 == Y % 3)
        yield (a, b), child, final


@lru_cache(None)
def transitions(state, x, y):
    options = list(steps(state, x, y))
    return [child for _, child, _ in options], any(ok for _, _, ok in options)


def rank_word(k, x, y):
    """Produce a positive-row word for one known start. Zero-based positions."""
    n = 3**(k+1) - 3
    if k < 3 or not (0 <= x < n and 0 <= y < n and x != y):
        raise ValueError("Need k >= 3 and distinct valid positions")

    # Explicit DFS: large digit lengths must not depend on Python's call limit.
    same = x % 3 == y % 3
    columns = []
    for _ in range(k):
        x, y = x//3, y//3
        columns.append((x % 3, y % 3))
    dead = set()
    for root in sorted(initial(same)):
        stack = [(root, steps(root, *columns[0]))]
        prefix = []
        while stack:
            state, options = stack[-1]
            i = len(stack)
            for ranks, child, final in options:
                if i == k:
                    if final:
                        first = 2 if root[2] == 1 else 1
                        return prefix + [ranks, (0, first)] + [(0, 1)] * k
                elif (i+1, child) not in dead:
                    stack.append((child, steps(child, *columns[i])))
                    prefix.append(ranks)
                    break
            else:
                dead.add((i, state))
                stack.pop()
                if prefix:
                    prefix.pop()
    raise AssertionError("no accepting path")


def prove():
    # After reading digit zero, equality is the only relevant information.
    # xmax and ymax track whether every digit ABOVE digit zero so far was 2.
    layer = {(eq, True, True, initial(eq)) for eq in (False, True)}
    seen = {}
    for i in range(1, 25):
        if i >= 3:
            seen[frozenset(layer)] = i
        nxt = set()
        for same, xmax, ymax, states in layer:
            for x, y in DIGITS:
                flags = (same and x == y, xmax and x == 2, ymax and y == 2)
                children = set()
                accept = False
                for s in states:
                    out, ok = transitions(s, x, y)
                    children.update(out)
                    accept |= ok
                if i >= 3 and not any(flags) and not accept:
                    raise AssertionError((i, x, y))
                nxt.add((*flags, frozenset(children)))
        # For identical flags, every continuation accepted from a subset
        # also works from a superset. Retain the harder prefixes.
        minimal = defaultdict(list)
        for same, xmax, ymax, states in sorted(nxt, key=lambda t: len(t[-1])):
            family = minimal[same, xmax, ymax]
            if not any(other <= states for other in family):
                family.append(states)
        nxt = {(*flags, s) for flags, sets in minimal.items() for s in sets}
        print(i, len(nxt), max(len(s[-1]) for s in nxt), flush=True)
        # Compare whole layers, never just counts. The iteration limit
        # is only a guard. Exhausting it without a cycle is a failure.
        if frozenset(nxt) in seen:
            print("PASS: layer before step", i+1, "equals layer before step", seen[frozenset(nxt)])
            return
        layer = nxt
    raise AssertionError("no repeated layer")


if __name__ == "__main__":
    prove()
