"""Exact two-particle control on a finite maze, with observation before motion.

A belief is a set of current ordered pairs. The controller may stop only when
all its possibilities are at the ordered joint goal. Goals do not trap robots.
"""
from collections import deque
from dataclasses import dataclass
from itertools import permutations
from math import inf

ACTIONS = "URDL"
MODES = ("full", "tagged", "binary", "A", "B", "blind")


@dataclass
class Result:
    horizon: float
    traces: list
    pointwise: bool


class Maze:
    def __init__(self, rows, goals, starts=None):
        rows = tuple(rows)
        if not rows or not rows[0] or any(len(r) != len(rows[0]) or set(r)-set(".#") for r in rows):
            raise ValueError("expected a nonempty rectangle of . and #")
        self.rows, self.w = rows, len(rows[0])
        self.cells = tuple(i for i, c in enumerate("".join(rows)) if c == ".")
        self.states = tuple(permutations(self.cells, 2))
        self.index = {pair: i for i, pair in enumerate(self.states)}
        self.goals = tuple(goals)
        self.starts = tuple(tuple(s) for s in starts) if starts is not None else self.states
        if not self.starts or len(set(self.starts)) != len(self.starts):
            raise ValueError("expected nonempty distinct starts")
        if any(pair not in self.index or any(type(x) is not int for x in pair)
               for pair in (self.goals,) + self.starts):
            raise ValueError("each pair must contain two different open cells")
        self.goal = self.index[self.goals]
        self.initial = tuple(self.index[s] for s in self.starts)
        self.moves = []
        prev = [[] for _ in self.states]
        for dr, dc in ((-1, 0), (0, 1), (1, 0), (0, -1)):
            free = {}
            for cell in self.cells:
                row, col = divmod(cell, self.w)
                r, c = row+dr, col+dc
                ok = 0 <= r < len(rows) and 0 <= c < self.w and rows[r][c] == "."
                free[cell] = r*self.w + c if ok else cell
            # Equal proposed destinations mean the leading robot is pinned.
            move = tuple(i if free[a] == free[b] else self.index[free[a], free[b]]
                         for i, (a, b) in enumerate(self.states))
            self.moves.append(move)
            for i, j in enumerate(move):
                prev[j].append(i)

        self.dist = [inf] * len(self.states)
        self.dist[self.goal] = 0
        queue = deque([self.goal])
        while queue:
            j = queue.popleft()
            for i in prev[j]:
                if self.dist[i] == inf:
                    self.dist[i] = self.dist[j]+1
                    queue.append(i)
        self.full = max(self.dist[i] for i in self.initial)

    def step(self, state, action):
        if action not in tuple(ACTIONS):
            raise ValueError(action)
        return self.states[self.moves[ACTIONS.index(action)][self.index[tuple(state)]]]

    def controller(self, mode="full", spots=()):
        return Controller(self, mode, tuple(spots))


class Controller:
    def __init__(self, maze, mode, spots):
        if mode not in MODES or len(set(spots)) != len(spots) or any(
                type(x) is not int or x not in maze.cells for x in spots):
            raise ValueError("invalid sensor configuration")
        if (mode in ("blind", "full")) != (not spots):
            raise ValueError("specify spots only for optical modes")
        self.maze, self.mode, self.spots = maze, mode, spots

        def reading(i, pair):
            if mode == "full":
                return i
            if mode == "blind":
                return ""
            a, b = pair
            if mode in ("A", "B"):
                return "".join("1" if x == (a if mode == "A" else b) else "0" for x in spots)
            if mode == "binary":
                return "".join("1" if x in pair else "0" for x in spots)
            return "".join("A" if x == a else "B" if x == b else "-" for x in spots)

        self.obs = [reading(i, pair) for i, pair in enumerate(maze.states)]
        self.initial = self.partition(maze.initial)
        # Two exchanged labelings remain exchanged under every command.
        set_starts = set(maze.starts)
        self.impossible = maze.full == inf or (mode in ("blind", "binary") and
            any((b, a) in set_starts for a, b in maze.starts))
        self.choice = {}
        self.failed = {}

    def partition(self, states):
        buckets = {}
        for i in states:
            buckets.setdefault(self.obs[i], set()).add(i)
        return {v: frozenset(s) for v, s in buckets.items()}

    def _win(self, belief, left, strict):
        """Solve a post-observation AND/OR node. Cache only complete failures."""
        maze, d = self.maze, self.maze.dist
        if len(belief) == 1:
            return d[next(iter(belief))] <= left
        key = (strict, belief)
        if self.failed.get(key, -1) >= left or max(map(d.__getitem__, belief)) > left:
            return False
        if (strict, belief, left) in self.choice:
            return True
        # All particles still receive the same pulse. A command is admissible
        # only if every possible successor can still finish on time.
        options = []
        for a, move in enumerate(maze.moves):
            if any(d[move[i]] >= (d[i] if strict else left) for i in belief):
                continue
            children = self.partition(move[i] for i in belief)
            if belief in children.values():
                continue
            groups = sorted(children.values(), key=len, reverse=True)
            options.append((len(groups[0]), sum(map(len, groups)), a, groups))
        for _, _, a, groups in sorted(options):
            if all(self._win(g, left-1, strict) for g in groups):
                self.choice[strict, belief, left] = a
                return True
        self.failed[key] = max(left, self.failed.get(key, -1))
        return False

    def possible(self, deadline, strict=False):
        """Strict asks if every start attains its own joint shortest time."""
        if type(deadline) is not int or deadline < 0:
            raise ValueError("deadline must be a nonnegative integer")
        return not self.impossible and all(
            self._win(g, deadline, strict) for g in self.initial.values())

    def solve(self, extra=8, replay=True):
        """Exact minimum or inf for a proved obstruction. None means bound exhausted."""
        if type(extra) is not int or extra < 0:
            raise ValueError("extra must be a nonnegative integer")
        if self.impossible:
            return Result(inf, [], False)
        first = self.maze.full
        for t in range(first, first+extra+1):
            if self.possible(t):
                strict = t == first and self.possible(t, strict=True)
                return Result(t, [self.trace(i, t, strict) for i in self.maze.initial]
                              if replay else [], strict)
        return None

    def trace(self, start, horizon, strict):
        maze, d = self.maze, self.maze.dist
        i, belief = start, self.initial[self.obs[start]]
        path, bits, sizes, commands = [], [], [], ""
        for left in range(horizon, -1, -1):
            if i not in belief:
                raise AssertionError("true state lost")
            path.append(maze.states[i])
            bits.append(self.obs[i])
            sizes.append(len(belief))
            if belief == {maze.goal}:
                return dict(states=path, readings=bits, counts=sizes, actions=commands)
            if len(belief) == 1:
                a = next(k for k, move in enumerate(maze.moves) if d[move[i]] < d[i])
            else:
                a = self.choice[strict, belief, left]
            commands += ACTIONS[a]
            move = maze.moves[a]
            i = move[i]
            belief = self.partition(move[j] for j in belief)[self.obs[i]]
        raise AssertionError("policy exceeded deadline")
