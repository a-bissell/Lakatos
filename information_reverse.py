"""Most-significant-first proof of the prefix lemma. No forward solver imports.

Read k high digit pairs from the top down; trit zero is a terminal test.
See experiments/information-audit.md for the state meaning and proof.
"""
from functools import lru_cache
from itertools import product


digits = tuple(product(range(3), repeat=2))
states_ordered = tuple(product((-1, 0), (-1, 0), (-1, 1), (-1, 0), (-1, 0),
                               (-1, 0), (-1, 0, 1), (False, True)))
state_domain = frozenset(states_ordered)


@lru_cache(None)
def predecessors(state, x, y):
    """Solve the digit equations backwards. None denotes the top boundary."""
    top = state is None
    if top:
        up, wp = 0, 0
    else:
        c, d, s, px, py, up, wp, equal = state
    out = set()
    for a, b in digits:
        # h,j are signed incoming borrows. Guess them from below.
        for h, j in product((-1, 0), repeat=2):
            X, Y = x-a+h, y-b+j
            if not top and (X//3 != px or Y//3 != py or (X%3 == Y%3) != equal):
                continue
            if top:
                if X%3 == Y%3:
                    continue
                # The top raw differences are the original c,d. Only their
                # floor quotients are needed in the bottom acceptance test.
                c, d = X//3, Y//3
            for sign in ((-1, 1) if top else (s,)):
                for u, w in product((-1, 0), (-1, 0, 1)):
                    left = a+u-3*up
                    right = b+w+sign-3*wp
                    if 0 <= left < 3 and 0 <= right < 3 and left != right:
                        out.add((c, d, sign, h, j, u, w, a == b))
    return frozenset(out)


def extend(node, x, y):
    same, mx, my, options = node
    states = frozenset().union(*(predecessors(t, x, y) for t in options))
    return same and x == y, mx and x == 2, my and y == 2, states


def accepts(node):
    same, mx, my, states = node
    if mx or my:  # one position outside the deck, regardless of trit zero
        return True
    possible = {eq for c, d, _, h, j, u, w, eq in states
                if h == j == 0 and u == c and w == d}
    # Different low digits are always allowed. Equal low digits are
    # allowed precisely when some higher digit already differed.
    return False in possible and (same or True in possible)


def verify_cover(basis):
    """No trust in cycle detection or antichain pruning is required here."""
    groups = {}
    for node in basis:
        if not node[3] <= state_domain or any(type(flag) is not bool for flag in node[:3]):
            raise AssertionError("out-of-domain node")
        if not accepts(node):
            raise AssertionError("invalid terminal")
        groups.setdefault(node[:3], []).append(node[3])

    def covered(node):
        if not any(s <= node[3] for s in groups.get(node[:3], ())):
            raise AssertionError("missing cover")

    # All 9^3 three-column prefixes, including currently invalid prefixes.
    for word in product(digits, repeat=3):
        node = (True, True, True, frozenset([None]))
        for digit in word:
            node = extend(node, *digit)
        covered(node)
    for node in basis:
        for digit in digits:
            covered(extend(node, *digit))
    print("Inductive cover:", len(basis), "nodes,", 9*len(basis), "edges")


def check():
    layer = {(True, True, True, frozenset([None]))}
    seen = {}
    basis = set()
    for depth in range(1, 26):
        groups = {}
        for node in layer:
            for x, y in digits:
                child = extend(node, x, y)
                groups.setdefault(child[:3], set()).add(child[3])
        nxt = set()
        for flag, family in groups.items():
            minimal = []
            for states in sorted(family, key=len):
                if any(s <= states for s in minimal):
                    continue
                minimal.append(states)
                nxt.add((*flag, states))
                if depth >= 3 and not accepts((*flag, states)):
                    raise AssertionError((depth, flag))
        layer = frozenset(nxt)
        print(depth, len(layer), flush=True)
        if depth >= 3:
            basis.update(layer)
            if layer in seen:
                print("Reverse closure", seen[layer], depth)
                reduced = {}
                for node in sorted(basis, key=lambda t: len(t[3])):
                    keep = reduced.setdefault(node[:3], [])
                    if not any(s <= node[3] for s in keep):
                        keep.append(node[3])
                cover = {(*flag, s) for flag, sets in reduced.items() for s in sets}
                verify_cover(cover)
                return cover
            seen[layer] = depth
    raise AssertionError("no closure")


if __name__ == "__main__":
    check()
