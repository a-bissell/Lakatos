"""Detectors that cannot be discarded in the two-junction problem.

The geometric coordinates used here have the rail at y=0. The original
solver numbers cells from the top left, including walls.
"""
from dataclasses import dataclass
from itertools import product

from .twins import Comb, sweep


@dataclass(frozen=True)
class Family:
    r: int

    def __post_init__(self):
        if type(self.r) is not int or self.r < 1:
            raise ValueError("r must be a positive integer")

    @property
    def q(self):
        return 2**self.r - 1

    @property
    def d(self):
        return 2*self.q + 3

    @property
    def k(self):
        return 2*self.d + self.q + 2

    @property
    def a(self):
        return 2*self.d - self.q

    @property
    def board(self):
        return Comb(self.k, 2*self.k-self.q+1)

    @property
    def deadline(self):
        return 3*self.k-self.q

    @property
    def early(self):
        return tuple(2**(i+1)-2 for i in range(self.r))

    @property
    def sites(self):
        p, b = self.board.rail.turns
        return tuple((self.k+z, 0) for z in self.early) + (
            (self.k+2*self.q+1, 0), (b+self.d, 0), (p, 1))

    def word(self, u, j):
        """Offline policy compilation. Verify each decision against bit histories."""
        k, d, q, g = self.k, self.d, self.q, self.board.g
        if not (0 <= u < k and 1 <= j <= k):
            raise ValueError("expected a valid start")
        a, b = 2*k-u, k+j
        # w counts wrong-turn tests before an early A reading, or all q.
        w = next((z-u for z in self.early if z >= u), q)
        hit = b-g
        if 0 <= hit < w:
            # The wrong branch caught B. Release it immediately.
            possible_a = (a,) if u <= 2*q+1 else range(k+1, k+self.a+1)
            return "UR"*hit + "UD" + sweep([x-hit for x in (*possible_a, b)], 1)
        prefix = "UR"*w
        if w == q:
            # Both remaining distances are in [k+1, 2k-q].
            return prefix + sweep(range(k+1-w, 2*k-q-w+1), 1)

        # A was identified after w <= u probes. Listen for B past its own turn.
        if b+d <= a:
            return prefix + "R"*(b+d-w) + "L"*d + "U" + "R"*(a-b) + "U"
        word = prefix + "R"*(a-w) + "U"
        if b != a and b+d <= 2*k:
            return word + "R"*(b+d-a) + "L"*d + "U"

        # B may have turned with A. Cover all remaining silent starts.
        word += "R"*(2*k-a)
        for t in range(2*k, 2*k-d, -1):
            if t < 2*k:
                word += "L"
            if not g <= t < g+w:
                word += "U"
        return word

def check_histories(rail, sites, cases):
    """Replay a policy using a trie of anonymous observations, including stop."""
    masks = {xy: 1 << i for i, xy in enumerate(sites)}
    if len(masks) != len(sites):
        raise ValueError("duplicate detector")
    trie = {}
    longest = count = 0
    for arrivals, word in cases:
        node = 0
        state = rail.start(arrivals)
        for action in word+"!":
            reading = masks.get(state[0], 0) | masks.get(state[1], 0)
            key = (node, reading)
            if key not in trie:
                trie[key] = (len(trie)+1, action)
            node, expected = trie[key]
            if action != expected:
                raise AssertionError(("ambiguous history", arrivals, node, action, expected))
            if action != "!":
                state = rail.step(state, action)
        if state != rail.goal:
            raise AssertionError(("incorrect stop", arrivals, word, state))
        longest = max(longest, len(word))
        count += 1
    return dict(starts=count, horizon=longest, decisions=len(trie))


def verify_family(r):
    f = Family(r)
    c = f.board
    for u in range(f.q):
        if not any(u <= z <= 2*u for z in f.early):
            raise AssertionError(("uncovered offset", u))
    for i in range(r):
        u = 2**i-1
        if [z for z in f.early if u <= z <= 2*u] != [f.early[i]]:
            raise AssertionError(("nonunique site", i))
    result = check_histories(c.rail, f.sites,
                             (((2*f.k-u, f.k+j), f.word(u, j))
                              for u, j in product(range(f.k), range(1, f.k+1))))
    if result["horizon"] != f.deadline:
        raise AssertionError(result)
    return dict(r=r, q=f.q, d=f.d, k=f.k, g=c.g, a=f.a, full=c.full, blind=c.blind,
                sites=[list(xy) for xy in f.sites], **result)
