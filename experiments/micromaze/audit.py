"""Independent finite-horizon decision procedure for small micromazes.

Cells are row-major indices, including walls in the numbering. Inputs are
assumed to be valid instances. This checker uses only Python's standard
library, with no policy, distances or transition tables from the solver.
"""

from functools import lru_cache


_DELTAS = {"U": (-1, 0), "R": (0, 1), "D": (1, 0), "L": (0, -1)}


def step(rows, state, action):
    """Move the leading robot first, so the follower can enter a vacated cell."""
    dr, dc = _DELTAS[action]
    width = len(rows[0])
    robots = [divmod(cell, width) for cell in state]

    def projection(i):
        r, c = robots[i]
        return r * dr + c * dc

    for i in sorted((0, 1), key=projection, reverse=True):
        r, c = robots[i]
        r, c = r + dr, c + dc
        if (0 <= r < len(rows) and 0 <= c < width
                and rows[r][c] == "." and (r, c) not in robots):
            robots[i] = (r, c)
    return tuple(r * width + c for r, c in robots)


def check(rows, goals, starts, spots, mode, bound):
    """Can one observation-based policy finish every start within bound pulses?

    A group is the set of worlds left after a common observation history.
    Each group chooses a single action. All readings possible after that
    action must lead to winning groups, which can stop at different depths.
    """
    if mode not in ("full", "tagged", "binary", "A", "B", "blind"):
        raise ValueError(f"Unknown sensing mode {mode!r}")
    target = tuple(goals)
    spots = tuple(spots)

    @lru_cache(None)
    def read(state):
        if mode == "full":
            return state
        if mode == "tagged":
            a, b = state
            return tuple("A" if s == a else "B" if s == b else "." for s in spots)
        if mode == "binary":
            return tuple(s in state for s in spots)
        if mode in ("A", "B"):
            robot = state[0] if mode == "A" else state[1]
            return tuple(s == robot for s in spots)
        return ()

    @lru_cache(None)
    def move(state, action):
        return step(rows, state, action)

    def observe(states, left):
        groups = {}
        for state in states:
            groups.setdefault(read(state), set()).add(state)
        return all(win(frozenset(group), left) for group in groups.values())

    @lru_cache(None)
    def win(group, left):
        if group == {target}:
            return True
        if left == 0:
            return False
        for action in _DELTAS:
            if observe((move(state, action) for state in group), left - 1):
                return True
        return False

    return bound >= 0 and observe((tuple(state) for state in starts), bound)
