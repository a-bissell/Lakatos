from functools import cache
from itertools import permutations
cards = range(78)
starts = frozenset(permutations(cards, 2))
back = [[x for i in order for x in reversed(cards[i::3])]
        for order in permutations(range(3))]
moves = [[p.index(x) for x in cards] for p in back]

def curve(B):
    pre = [{(0, B)}]
    for _ in range(11):
        pre.append({(p[x], p[y]) for p in back
                    for x, y in pre[-1]})
    @cache
    def win(S, t, r):
        if not S <= pre[t]:
            return False
        if r == 0 or t == 0:
            return True
        groups = {}
        for x, y in S:
            groups.setdefault((x % 3, y % 3), []).append((x, y))
        for group in groups.values():
            if not any(win(frozenset((p[x], p[y]) for x, y in group),
                           t-1, r-1) for p in moves):
                return False
        return True
    return [next(t for t in range(12) if win(starts, t, r))
            for r in (0, 1, 2, 3, 12)]

for B in (39, 13, 22):
    print(B, curve(B))
