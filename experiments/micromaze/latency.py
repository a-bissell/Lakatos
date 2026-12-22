"""Single delayed detector on the two-junction Comb. See paper/micromaze/latency.tex.

All times count shared pulses. Locations returned here are rail coordinates,
not row-major Maze indices. Witnesses are words in product(arrivals, repeat=2)
order. They must induce one policy on *delivered* histories, including stop.
"""

from dataclasses import dataclass
from itertools import product
from typing import Optional

from .delay_solver import DelayedController, replay_policy
from .twins import Comb, sweep


def _check(c, delay):
    if c.m != 2 or type(delay) is not int or delay < 0:
        raise ValueError("two junctions and a nonnegative integer delay required")


def shortest_sites(c, delay):
    """Sites preserving the shortest route for each start, even for k=2."""
    _check(c, delay)
    p, q = c.rail.turns
    return range(q-c.k-2, p-delay+1) if delay <= 2 else range(0)


def matches_full(c, delay):
    """Best worst case with one freely located detector equals full sight."""
    _check(c, delay)
    return c.k == 2 or c.g + delay <= c.k + 2


def matches_instant(c, delay):
    """Compare optimized one-detector deadlines, allowing relocation."""
    _check(c, delay)
    gap = c.g - c.k
    return (delay == 0 or matches_full(c, delay) or gap >= c.k or
            (delay == 1 and (gap >= 6 or (c.k, gap) == (6, 5))))


def monotone_limit(c, turns):
    """Greatest supported delay at a right/up budget. -1 impossible, None unlimited."""
    _check(c, 0)
    if type(turns) is not int or turns < 2:
        raise ValueError("expected an integer turn budget >= 2")
    if turns >= c.k:
        return None
    lead = turns - (c.g - c.k)
    if lead < 0:
        return -1
    return lead + max(0, min(turns - 2, lead + 1 - (c.k - turns)))


def monotone_turns(c, delay):
    """Minimum worst-case turn budget, excluding the last h−1 ascents."""
    _check(c, delay)
    lo, hi = 2, c.k
    while lo < hi:
        mid = (lo + hi)//2
        if delay <= monotone_limit(c, mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def monotone_time(c, delay):
    return c.full + monotone_turns(c, delay) - 2


@dataclass
class Witness:
    site: Optional[int]
    words: list

    def check(self, c, delay):
        maze = c.maze()
        spots = [] if self.site is None else [c.h*maze.w + self.site]
        return replay_policy(maze, spots, delay, self.words)


def monotone_witness(c, delay):
    """Place at the largest useful lead and schedule catch turns by slot."""
    r = monotone_turns(c, delay)
    k = c.k
    if r == k:
        return Witness(None, [sweep(c.arrivals, c.h)] * (k*k))
    lead = r - (c.g - k)
    words = []
    for i, j in product(range(1, k+1), repeat=2):
        # First r−2 up pulses are unconditional. Silence means j < r.
        extra = r-1 if j < r else min(j, k-1)
        slots = set(range(1, r-1)) | {extra, k}
        if i not in slots:
            # The hit at count k+i-lead is known before skipping i.
            slots.remove(k-1 if j == k else k)
            slots.add(i)
        words.append(sweep([k+v for v in slots], c.h))
    return Witness(3*k-lead, words)


def downstream_witness(c):
    """One-pulse latency, downstream detector and a possible reversal."""
    k, t = c.k, c.g-c.k-2
    if not (0 < t < k-2 and matches_instant(c, 1)):
        raise ValueError("requires the intermediate downstream regime")
    words = []
    for a, b in product(c.arrivals, repeat=2):
        if b <= k+t:
            turns = set(range(k+1, k+t+1)) | {2*k-1, 2*k}
        elif t == 3:  # k=6, g=11
            turns = set(range(8, 13))
        else:
            turns = {b, 2*k-1, 2*k}
        if a in turns:
            words.append(sweep(turns, c.h))
            continue
        # A first hits P+1 one right after missing its turn. One more
        # common pulse elapses before the report can change the plan.
        hit = a + 1
        x = hit if hit in turns else hit+1
        prefix = "".join("R" + ("U" if v in turns and
                         (v < x or v == hit or v == b) else "")
                         for v in range(1, x+1))
        word = prefix + "L"*(x-a) + "U"
        if b > x:
            word += "R"*(b-a) + "U"
        words.append(word + "U"*(c.h-1))
    return Witness(3*k+1, words)


def best_time(c: Comb, delay: int) -> int:
    """Exact all-direction deadline. Hard intermediate costs use finite search.

    Avoid creating the board when a proved tie or coincident bounds settle it.
    For the residual case, only sites that improve on the incumbent are needed.
    """
    if matches_instant(c, delay):
        return c.best_single
    if delay >= c.blind:
        return c.blind
    lower, best = c.best_single + 1, monotone_time(c, delay)
    if lower == best:
        return best
    maze = c.maze()
    for spot in sorted(maze.cells, key=lambda x: abs(x-c.h*maze.w-3*c.k)):
        controller = DelayedController(maze, (spot,), delay)
        while controller.possible(best-1):
            best -= 1
            if best == lower:
                return best
    return best
