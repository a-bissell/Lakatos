"""Exact observation-history search with fixed integer latency.

At decision t (after t pulses) the controller receives the sample from
t-delay, including the initial sample when t == delay. Earlier decisions
receive no sample. Stopping costs no pulse and also has to respect history.
Sensor positions are row-major Maze cell IDs, including walls in the numbering.
"""

from math import inf

from domains.micromaze import ACTIONS, Result
from .audit import step


def _validate(maze, spots, delay):
    if type(delay) is not int or delay < 0:
        raise ValueError("delay must be a nonnegative integer")
    if (any(type(x) is not int or x not in maze.cells for x in spots)
            or len(set(spots)) != len(spots)):
        raise ValueError("use distinct open cells")


def replay_policy(maze, spots, delay, words):
    """Independently verify a word for every start, in maze.starts order.

    Rebuild measurements from the physical paths, and use an independent
    leading-robot-first transition rule. Include stop in the consistency test.
    """
    spots, words = tuple(spots), tuple(words)
    _validate(maze, spots, delay)
    if len(words) != len(maze.starts):
        raise ValueError("one word per hidden start required")
    policy = {}
    for start, word in zip(maze.starts, words):
        if not isinstance(word, str) or any(a not in ACTIONS for a in word):
            raise ValueError("invalid action word")
        state, samples, history = start, [], ()
        for t, action in enumerate(word + "!"):
            samples.append(tuple(x in state for x in spots))
            history += (samples[t-delay] if t >= delay else None,)
            if policy.setdefault(history, action) != action:
                raise AssertionError(("inconsistent action or stop", start, t, history))
            if action != "!":
                state = step(maze.rows, state, action)
        if state != maze.goals:
            raise AssertionError(("wrong destination", start, word, state))
    return max(map(len, words))


class DelayedController:
    """Solve a finite maze using one anonymous bit per installed detector."""

    def __init__(self, maze, spots, delay):
        self.maze, self.spots, self.delay = maze, tuple(spots), delay
        _validate(maze, self.spots, delay)
        self.width = len(self.spots)
        self.shift = self.width * delay
        masks = {x: 1 << i for i, x in enumerate(reversed(self.spots))}
        self.obs = tuple(masks.get(a, 0) | masks.get(b, 0) for a, b in maze.states)
        self.initial = self._partition((i, 0) for i in maze.initial)
        self.choice, self.failed = {}, {}

    def _sample(self, i, pending):
        # Append today's bits, then remove the oldest sample. A zero-padded
        # queue is safe since every world in a history is at the same tick.
        # No allocation proportional to an arbitrarily large delay is needed.
        packed = (pending << self.width) | self.obs[i]
        if packed.bit_length() <= self.shift:
            return 0, packed
        seen = packed >> self.shift
        return seen, packed ^ (seen << self.shift)

    def _partition(self, worlds):
        groups = {}
        for i, pending in worlds:
            seen, queue = self._sample(i, pending)
            groups.setdefault(seen, set()).add((i, queue))
        return {seen: frozenset(group) for seen, group in groups.items()}

    def _win(self, group, left, strict):
        # Worlds are (physical state, pending readings). The same current
        # state can have different pending observations in different worlds.
        d = self.maze.dist
        if any(d[i] > left for i, _ in group):
            return False
        if len(group) == 1 or all(i == self.maze.goal for i, _ in group):
            return True
        key = strict, group
        if self.failed.get(key, -1) >= left:
            return False
        if (strict, group, left) in self.choice:
            return True
        # Each action must be common to the group. Only a delivered sample
        # can split it for the next decision. In strict mode, each action must
        # reduce every world's true distance by one.
        for a, move in enumerate(self.maze.moves):
            if any(d[move[i]] >= (d[i] if strict else left) for i, _ in group):
                continue
            children = self._partition((move[i], q) for i, q in group)
            if group in children.values():
                continue  # repeating the same belief cannot improve its deadline
            if all(self._win(g, left-1, strict) for g in
                   sorted(children.values(), key=len, reverse=True)):
                self.choice[strict, group, left] = a
                return True
        self.failed[key] = left
        return False

    def possible(self, deadline, strict=False):
        """Strict mode asks for a shortest joint route on every start."""
        if type(deadline) is not int or deadline < 0:
            raise ValueError("deadline must be a nonnegative integer")
        return all(self._win(g, deadline, strict) for g in self.initial.values())

    def solve(self, extra=8, replay=True):
        """Return the optimum through maze.full + extra, or None if exceeded."""
        if type(extra) is not int or extra < 0:
            raise ValueError("extra must be a nonnegative integer")
        first = self.maze.full
        if first == inf:
            return Result(inf, [], False)
        for t in range(first, first+extra+1):
            if self.possible(t):
                strict = t == first and self.possible(t, strict=True)
                traces = []
                if replay:
                    traces = [self.trace(i, t, strict) for i in self.maze.initial]
                    length = replay_policy(self.maze, self.spots, self.delay,
                                           [r["actions"] for r in traces])
                    if length != t:
                        raise AssertionError(("unexpected horizon", length, t))
                return Result(t, traces, strict)
        return None

    def trace(self, start, horizon, strict):
        maze, i, queue = self.maze, start, 0
        groups = self.initial
        states, readings, counts, actions = [], [], [], ""
        for t in range(horizon+1):
            seen, queue = self._sample(i, queue)
            group = groups[seen]
            if (i, queue) not in group:
                raise AssertionError("true world lost")
            states.append(maze.states[i])
            bitstring = format(seen, f"0{self.width}b") if self.width else ""
            readings.append(bitstring if t >= self.delay else None)
            counts.append(len(group))
            if all(j == maze.goal for j, _ in group):
                return dict(states=states, readings=readings, counts=counts, actions=actions)
            if len(group) == 1:
                a = next(n for n, move in enumerate(maze.moves)
                         if maze.dist[move[i]] < maze.dist[i])
            else:
                a = self.choice[strict, group, horizon-t]
            actions += ACTIONS[a]
            move = maze.moves[a]
            groups = self._partition((move[j], q) for j, q in group)
            i = move[i]
        raise AssertionError("policy exceeded deadline")


def solve(comb, spots, delay, replay=True):
    """Solve a two-turn Comb, capped by its guaranteed blind sweep."""
    return DelayedController(comb.maze(), spots, delay).solve(comb.blind-comb.full, replay)
