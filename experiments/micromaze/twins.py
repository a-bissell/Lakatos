"""Shared-field robots on a rail with regularly spaced upward branches."""
from dataclasses import dataclass
from itertools import product
from typing import Tuple

from domains.micromaze import Maze


def sweep(arrivals, h):
    """Turn once per distinct arrival, then finish the final ascent."""
    last, word = 0, []
    for t in sorted(set(arrivals)):
        word.extend(("R" * (t - last), "U"))
        last = t
    return "".join(word) + "U" * (h - 1)


@dataclass(frozen=True)
class Rail:
    turns: Tuple[int, ...]
    h: int
    end: int

    def __post_init__(self):
        if (self.h < 1 or not self.turns or self.turns[0] < 0 or self.turns[-1] > self.end
                or any(y - x < 2 for x, y in zip(self.turns, self.turns[1:]))):
            raise ValueError("expected isolated upward stems on the rail")

    def start(self, arrivals):
        state = tuple((p - r, 0) for p, r in zip(self.turns, arrivals))
        if (len(state) != len(self.turns) or len(arrivals) != len(self.turns)
                or len(set(state)) != len(state) or any(x < 0 or x > self.end for x, _ in state)):
            raise ValueError("invalid start")
        return state

    @property
    def goal(self):
        return tuple((p, self.h) for p in self.turns)

    def step(self, state, action):
        """Move the front of each train first. Positive y is up."""
        dx, dy = {"R": (1, 0), "U": (0, 1), "D": (0, -1), "L": (-1, 0)}[action]
        out, occupied = list(state), set(state)
        for i in sorted(range(len(state)), key=lambda i: -(state[i][0]*dx + state[i][1]*dy)):
            x, y = state[i]
            a, b = x + dx, y + dy
            if (0 <= a <= self.end and (b == 0 or (a in self.turns and 1 <= b <= self.h))
                    and (a, b) not in occupied):
                occupied.remove((x, y))
                occupied.add((a, b))
                out[i] = (a, b)
        return tuple(out)

    def run(self, arrivals, word):
        state = self.start(arrivals)
        for action in word:
            state = self.step(state, action)
        return state


@dataclass(frozen=True)
class Comb:
    k: int
    g: int
    h: int = 1
    m: int = 2

    def __post_init__(self):
        if any(type(x) is not int for x in (self.k, self.g, self.h, self.m)) or (
                self.k < 2 or self.g < self.k or self.h < 1 or self.m < 2):
            raise ValueError("require g >= k >= 2, h >= 1, m >= 2")

    @property
    def rail(self):
        turns = tuple(3*self.k + i*self.g for i in range(self.m))
        return Rail(turns, self.h, turns[-1]+3*self.k)

    @property
    def arrivals(self):
        return range(self.k+1, 2*self.k+1)

    @property
    def full(self):
        return 2*self.k + self.h - 1 + min(self.m, self.k)

    @property
    def blind(self):
        return 3*self.k + self.h - 1

    @property
    def best_single(self):
        if self.m != 2:
            raise ValueError("one-site time formula requires two robots")
        return self.full + min(self.k-2, max(0, self.g-self.k-2))

    @property
    def windows(self):
        return tuple(range(p-self.k-2, p+1) for p in self.rail.turns)

    def exact(self, sites):
        """Sites are rail coordinates. Stem bits can be dropped for this test."""
        sites = set(sites)
        return all(not sites.isdisjoint(window) for window in self.windows)

    def dark(self, sites):
        occupied = {p-r for p in self.rail.turns for r in self.arrivals}
        return occupied.isdisjoint(sites)

    def minimum_sites(self, dark=False):
        if dark:
            if self.g > self.k:
                return tuple(p-self.k for p in self.rail.turns)
            # At tight spacing the third start interval covers the first turn.
            return self.rail.turns[:1] if self.m == 2 else None
        stride = 1 + (self.k+2)//self.g
        return self.rail.turns[::stride]

    def maze(self):
        """Build the original unrestricted two-robot search problem."""
        if self.m != 2:
            raise ValueError("Maze requires two robots")
        rail = self.rail
        width = rail.end+1
        stems = "".join("." if x in rail.turns else "#" for x in range(width))
        starts = product(*(tuple(self.h*width+p-r for r in self.arrivals) for p in rail.turns))
        return Maze([stems]*self.h + ["."*width], rail.turns, starts)

    def check_policy(self, sites, mode="exact"):
        """Compile all histories, checking every action and stop for ambiguity."""
        rail, table = self.rail, {}
        if mode not in ("blind", "exact", "single"):
            raise ValueError(mode)
        if mode == "single" and (self.m != 2 or tuple(sites) != rail.turns[:1]):
            raise ValueError("single requires a detector on the first of two turns")
        if mode == "blind" and sites:
            raise ValueError("blind requires no sites")
        longest = 0
        for arrivals in product(self.arrivals, repeat=self.m):
            if mode == "blind":
                word = sweep(self.arrivals, self.h)
            elif mode == "single":
                # If B already passed P, scan every possible missed arrival.
                a, b = arrivals
                candidates = (b,) if b >= self.g else range(self.k+1, min(self.g, 2*self.k+1))
                word = sweep((a, *candidates), self.h)
            else:
                word = sweep(arrivals, self.h)
            longest = max(longest, len(word))
            state = rail.start(arrivals)
            prefix = ()
            for action in word+"!":
                prefix += (tuple((x, 0) in state for x in sites),)
                if table.setdefault(prefix, action) != action:
                    raise AssertionError((arrivals, sites, prefix, action))
                if action != "!":
                    state = rail.step(state, action)
            if state != rail.goal:
                raise AssertionError((arrivals, word, state))
        expected = self.full if mode == "exact" else (
            self.blind if mode == "blind" else self.best_single)
        if longest != expected:
            raise AssertionError((self, longest, expected))
        return len(table)


def irregular(s, h=1):
    """An unequal-gap family in which a temporary detour saves s-2 pulses."""
    if s < 3:
        raise ValueError("require s >= 3")
    k = 2*s
    arrivals = (3*s+1, *range(k+1, 3*s+1), *range(3*s+2, 4*s+1))
    turns = [3*k]
    for gap in (*range(k+1, 3*s+1), *([k+1]*(s-1))):
        turns.append(turns[-1] + gap)
    rail = Rail(tuple(turns), h, turns[-1]+3*k)
    word = "U" + "R"*s + "D" + sweep(range(k+1, 3*s+1), h)
    direct = sweep(arrivals, h)
    if rail.run(arrivals, word) != rail.goal or rail.run(arrivals, direct) != rail.goal:
        raise AssertionError((s, h))
    return dict(turns=list(turns), arrivals=list(arrivals), h=h, direct=direct, detour=word)
