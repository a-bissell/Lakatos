"""Worst-case homing on a labeled cycle with a common terminal tick.

The controller knows the layout but not the initial detent. Each tick it
reads the bit at the *current* position and commands -1, 0 or +1. With
delay=r it also learns its exact position just after r commands. None means
that it must use only the binary sensor. Every start must end at position 0.

Search uses integer masks. Replay instead partitions actual runs by their
observations. Only standard Python is required.
"""

from dataclasses import dataclass
from math import inf
from typing import Iterable, Optional, Union


def _layout(n, marks, delay=None):
    if type(n) is not int or n < 3:
        raise ValueError("n must be an integer of at least 3")
    if delay is not None and (type(delay) is not int or delay < 0):
        raise ValueError("delay must be a nonnegative integer or None")
    if isinstance(marks, (str, bytes)):
        raise ValueError("marks must be a collection of indices")
    try:
        values = tuple(marks)
    except TypeError as exc:
        raise ValueError("marks must be iterable") from exc
    if any(type(i) is not int or not 0 <= i < n for i in values):
        raise ValueError("each mark must be an integer in [0, n)")
    if len(values) != len(set(values)):
        raise ValueError("duplicate mark")
    return tuple(sorted(values))


def _period(n, mask):
    # The least positive rotation fixing a cyclic word divides its length.
    for p in range(1, n):
        if n % p:
            continue
        wrapped = (mask & ((1 << p) - 1)) << (n - p)
        if (mask >> p) | wrapped == mask:
            return p
    return n


def period(n: int, marks: Iterable[int]) -> int:
    """Least positive rotation preserving the marks, n for an aperiodic layout."""
    return _period(n, sum(1 << i for i in _layout(n, marks)))


def _shift(group, move, n, full):
    if move == -1:
        return (group >> 1) | ((group & 1) << (n - 1))
    if move == 1:
        return ((group << 1) & full) | (group >> (n - 1))
    return group


def _decide(n, mask, delay, deadline):
    """Find winning actions for one deadline, or return None.

    A key (tick, group) records the possible positions *after* the reading.
    A single action must work for both nonempty successor readings. This is
    depth-first AND/OR search with memoization and an explicit stack. The
    third stack field indexes the next candidate action at that node.
    """
    full = (1 << n) - 1
    # Without future disclosure an uninformative hold can be moved to the end.
    moves = (-1, 1) if delay is None else (-1, 1, 0)
    answers = {}
    for root in (mask, full ^ mask):
        if not root:
            continue
        stack = [(0, root, 0)]
        while stack:
            tick, group, choice = stack[-1]
            key = tick, group
            left = deadline - tick
            # The middle arc [left+1, n-left-1] is too far from home.
            if choice == len(moves) or (
                left < n // 2 and (group >> (left + 1)) & ((1 << (n - 2 * left - 1)) - 1)
            ):
                answers[key] = None
            elif tick == delay or (group & (group - 1)) == 0:
                # From here each position can take a shortest path, then hold.
                # A sentinel marks feasibility. The path is expanded separately.
                answers[key] = 0
            else:
                moved = _shift(group, moves[choice], n, full)
                for child in (moved & mask, moved & ~mask):
                    if not child:
                        continue
                    child_key = tick + 1, child
                    if child_key not in answers:
                        stack.append((*child_key, 0))
                        break
                    if answers[child_key] is None:
                        stack[-1] = tick, group, choice + 1
                        break
                else:
                    answers[key] = moves[choice]
                if key not in answers:
                    continue
            stack.pop()
        if answers[0, root] is None:
            return None
    return answers


def _optimum(n, mask, delay, witness):
    p = _period(n, mask)
    radius = n // 2
    # Indistinguishable positions p apart remain p apart under every action.
    if p < n and delay is None:
        return inf, {}
    if p < n:
        # Each surviving residue mod p fills a complete fibre. The shortest
        # arc containing a fibre spans n-p edges. With enough time, sweep
        # p-1 ticks, steer the identified residue to a best centred fibre
        # in at most floor(p/2) ticks and hold until disclosure.
        base = delay + (n - p + 1) // 2
        if delay >= p - 1 + p // 2 and not witness:
            return base, {}
        lo, hi = max(radius, base), delay + radius
    else:
        # A full sweep identifies a start by its distinct cyclic word.
        # Its last reading precedes the first shortest-path command.
        lo = radius
        hi = radius + (n - 1 if delay is None else min(delay, n - 1))

    # Winning deadlines form a final interval since we can hold at home.
    # Try the physical lower bound first for fast layout searches.
    best = None
    target = lo
    while lo < hi:
        candidate = _decide(n, mask, delay, target)
        if candidate is None:
            lo = target + 1
        else:
            hi, best = target, candidate
        target = (lo + hi) // 2
    if witness and best is None:
        best = _decide(n, mask, delay, lo)
        if best is None:
            raise RuntimeError("constructive bound failed")
    return lo, best


def horizon(n: int, marks: Iterable[int], delay: Optional[int] = None) -> Union[int, float]:
    """Minimum guaranteed tick, or math.inf when no policy can home."""
    marks = _layout(n, marks, delay)
    return _optimum(n, sum(1 << i for i in marks), delay, False)[0]


@dataclass(frozen=True)
class Rule:
    """One command after the reading at tick t, counting from t=0."""

    tick: int
    positions: tuple[int, ...]
    move: int


@dataclass(frozen=True)
class Trace:
    """One run. positions includes the starting and terminal indices."""

    start: int
    observations: str
    actions: tuple[int, ...]
    positions: tuple[int, ...]
    disclosed: Optional[int]


@dataclass(frozen=True)
class Solution:
    """A finite controller, or an impossibility certificate by periodicity."""

    n: int
    marks: tuple[int, ...]
    delay: Optional[int]
    horizon: Union[int, float]
    policy: tuple[Rule, ...]

    @property
    def traces(self) -> tuple[Trace, ...]:
        return self.replay()

    def replay(self) -> tuple[Trace, ...]:
        """Check policy legality and all starts, independently of the search.

        This certifies the upper bound. Minimality is a separate search claim.
        A zero-length tuple represents a verified impossibility.
        """
        n, t = self.n, self.horizon
        marks = set(_layout(n, self.marks, self.delay))
        if t == inf:
            if self.policy or self.delay is not None or period(n, marks) == n:
                raise ValueError("invalid impossibility certificate")
            return ()
        if type(t) is not int or t < 0:
            raise ValueError("invalid horizon")
        commands = {}
        for rule in self.policy:
            if (not isinstance(rule, Rule)
                    or type(rule.tick) is not int or type(rule.move) is not int
                    or rule.move not in (-1, 0, 1)
                    or type(rule.positions) is not tuple
                    or any(type(i) is not int for i in rule.positions)):
                raise ValueError("invalid rule")
            key = rule.tick, rule.positions
            if key in commands:
                raise ValueError("duplicate rule")
            commands[key] = rule.move
        paths = [[i] for i in range(n)]
        actions = [[] for _ in range(n)]
        histories = [list(range(n))]
        used = set()
        for tick in range(t):
            children = []
            for starts in histories:
                groups = {}
                for i in starts:
                    x = paths[i][-1]
                    reading = x if tick == self.delay else x in marks
                    groups.setdefault(reading, []).append(i)
                for group in groups.values():
                    key = tick, tuple(sorted(paths[i][-1] for i in group))
                    if key not in commands:
                        raise ValueError(f"missing rule for {key}")
                    used.add(key)
                    move = commands[key]
                    for i in group:
                        actions[i].append(move)
                        paths[i].append((paths[i][-1] + move) % n)
                    children.append(group)
            histories = children
        if any(path[-1] != 0 for path in paths):
            raise ValueError("missed home at the terminal tick")
        if len(used) != len(commands):
            raise ValueError("unreachable rule")
        return tuple(
            Trace(i, "".join("1" if x in marks else "0" for x in path[:-1]),
                  tuple(actions[i]), tuple(path),
                  path[self.delay] if self.delay is not None and self.delay < t else None)
            for i, path in enumerate(paths)
        )


def solve(n: int, marks: Iterable[int], delay: Optional[int] = None) -> Solution:
    """Compute the optimum and expand the reachable part of its controller."""
    marks = _layout(n, marks, delay)
    mask = sum(1 << i for i in marks)
    t, choices = _optimum(n, mask, delay, True)
    if t == inf:
        return Solution(n, marks, delay, t, ())
    full = (1 << n) - 1
    beliefs = {full}
    rules = []
    for tick in range(t):
        groups = set()
        for belief in beliefs:
            if tick == delay:
                while belief:
                    groups.add(belief & -belief)
                    belief &= belief - 1
            else:
                groups.update((belief & mask, belief & ~mask))
        beliefs = set()
        for group in sorted(groups - {0}):
            if group & (group - 1):
                positions = tuple(x for x in range(n) if group & (1 << x))
                move = choices[tick, group]
            else:
                x = group.bit_length() - 1
                positions = (x,)
                move = 0 if x == 0 else (-1 if 2 * x <= n else 1)
            rules.append(Rule(tick, positions, move))
            beliefs.add(_shift(group, move, n, full))
    return Solution(n, marks, delay, t, tuple(rules))
