from functools import cache
from itertools import product

digits = tuple(product(range(3), repeat=2))
borrows = (-1, 0)

@cache
def below(p, x, y):
    if p is None:
        U, W, signs = 0, 0, (-1, 1)
    else:
        C, D, s, H, J, U, W, E = p
        signs = (s,)
    out = set()
    for a, b in digits:
        for h, j in product(borrows, repeat=2):
            X, Y = x-a+h, y-b+j
            same = (X % 3 == Y % 3)
            if p is None:
                if same:
                    continue
                C, D = X//3, Y//3
            elif (X//3, Y//3, same) != (H, J, E):
                continue
            for s, u, w in product(signs, borrows, (-1, 0, 1)):
                L, R = a+u-3*U, b+w+s-3*W
                if 0 <= L < 3 and 0 <= R < 3 and L != R:
                    out.add((C, D, s, h, j, u, w, a == b))
    return frozenset(out)

def advance(layer):
    groups = {}
    for (e, f, g), S in layer:
        for x, y in digits:
            flags = (e and x == y, f and x == 2, g and y == 2)
            T = frozenset().union(*(below(p, x, y) for p in S))
            groups.setdefault(flags, set()).add(T)
    result = set()
    for flags, family in groups.items():
        kept = []
        for T in sorted(family, key=len):
            if not any(A <= T for A in kept):
                kept.append(T)
                result.add((flags, T))
    return result

def accepts(flags, S):
    e, f, g = flags
    if f or g:
        return True
    bits = {E for C, D, s, h, j, u, w, E in S
            if h == j == 0 and u == C and w == D}
    return False in bits and (e or True in bits)

layer = {((True, True, True), frozenset([None]))}
for n in range(1, 14):
    layer = advance(layer)
    print(n, len(layer))
    if n >= 3 and not all(accepts(*v) for v in layer):
        raise ValueError(n)
    if n == 11:
        saved = layer
if layer != saved:
    raise ValueError("no closure")
print("verified")
