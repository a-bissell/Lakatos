"""Regression, policy replay and command-line checks for the rotary domain."""

from collections import Counter
from dataclasses import replace
from itertools import combinations
import json
from math import inf
from pathlib import Path
import subprocess
import sys
import unittest

from domains.rotary import Rule, horizon, period, solve


class RotarySolverTests(unittest.TestCase):
    def test_eight_detents(self):
        layouts = {m: horizon(8, m) for m in combinations(range(8), 3)}
        self.assertEqual(Counter(layouts.values()), {4: 2, 5: 22, 6: 17, 7: 4, 8: 5, 9: 6})
        self.assertEqual({m for m, h in layouts.items() if h == 4},
                         {(1, 3, 4), (4, 5, 7)})
        self.assertEqual(layouts[0, 3, 6], 8)
        for k in range(3):
            self.assertTrue(all(horizon(8, m) > 4 for m in combinations(range(8), k)))

    def test_one_mark_disclosure(self):
        for m in range(2, 11):
            for r in range(2 * m + 1):
                self.assertEqual(horizon(2 * m, (0,), r), m + min(r, m - 1))
            self.assertEqual(horizon(2 * m, (0,)), 2 * m - 1)

    def test_periodic_disclosure(self):
        self.assertEqual(period(8, (0, 4)), 4)
        self.assertEqual(period(9, ()), 1)
        self.assertEqual(period(9, range(9)), 1)
        impossible = solve(8, (0, 4))
        self.assertEqual(impossible.horizon, inf)
        self.assertEqual(impossible.replay(), ())
        self.assertEqual([horizon(8, (0, 4), r) for r in range(6)], [4, 4, 5, 6, 6, 7])
        for n, p in [(9, 1), (8, 2), (12, 3), (15, 5), (30, 15)]:
            marks = tuple(range(1 % p, n, p))
            for delay in (p - 1 + p // 2, 2 * n):
                expected = delay + (n - p + 1) // 2
                self.assertEqual(horizon(n, marks, delay), expected)
                solution = solve(n, marks, delay)
                self.assertEqual(solution.horizon, expected)
                solution.replay()

    def test_all_small_layouts(self):
        for n in range(3, 8):
            for mask in range(1 << n):
                marks = {i for i in range(n) if mask >> i & 1}
                hidden = horizon(n, marks)
                self.assertEqual(hidden == inf, period(n, marks) < n)
                self.assertEqual(hidden, horizon(n, set(range(n)) - marks))
                self.assertEqual(hidden, horizon(n, ((-i) % n for i in marks)))
                costs = [horizon(n, marks, r) for r in range(n + 1)]
                self.assertEqual(costs[0], n // 2)
                self.assertTrue(all(b - a in (0, 1) for a, b in zip(costs, costs[1:])))
                for r in [None, *range(n + 1)]:
                    solution = solve(n, marks, r)
                    t = hidden if r is None else costs[r]
                    self.assertEqual(solution.horizon, t)
                    rows = solution.traces
                    self.assertEqual(len(rows), 0 if t == inf else n)
                    for i, row in enumerate(rows):
                        self.assertEqual(row.start, i)
                        self.assertEqual(len(row.observations), t)
                        self.assertEqual(len(row.actions), t)
                        self.assertEqual(row.positions[0], i)
                        self.assertEqual(row.positions[-1], 0)
                        self.assertEqual(row.disclosed,
                                         row.positions[r] if r is not None and r < t else None)

    def test_longer_example_and_nonanticipation(self):
        result = solve(34, [16, 11, 14, 5, 0])
        self.assertEqual(result.horizon, 17)
        self.assertEqual(result.marks, (0, 5, 11, 14, 16))
        self.assertEqual(result, solve(34, iter(result.marks)))
        policy = {}
        for row in result.replay():
            x = row.start
            history = ""
            for move in row.actions:
                history += str(int(x in result.marks))
                self.assertEqual(policy.setdefault(history, move), move)
                x = (x + move) % result.n
            self.assertEqual(history, row.observations)
            self.assertEqual(x, 0)

    def test_corrupt_witnesses(self):
        result = solve(8, (1, 3, 4))
        first, rest = result.policy[0], result.policy[1:]
        damaged = [
            replace(result, policy=rest),
            replace(result, policy=(first,) + result.policy),
            replace(result, policy=(replace(first, move=2),) + rest),
            replace(result, policy=(replace(first, move=False),) + rest),
            replace(result, policy=result.policy + (Rule(9, (0,), 0),)),
            replace(result, horizon=inf, policy=()),
            replace(result, policy=(), horizon=0),
            replace(solve(8, (0, 4)), delay=0),
            replace(solve(8, (0, 4), 0), delay=None),
        ]
        for bad in damaged:
            with self.assertRaises(ValueError):
                bad.replay()

    def test_invalid_inputs(self):
        for args in [(2, []), (3.0, []), (True, []), (8, None), (8, 2),
                     (8, "03"), (8, [0, 0]), (8, [1, 8]), (8, [-1]), (8, [False]),
                     (8, [0.0]), (8, [], -1), (8, [], True), (8, [], 1.5)]:
            for f in (horizon, solve):
                with self.assertRaises(ValueError):
                    f(*args)

    def test_command_line(self):
        def run(*args):
            return subprocess.run([sys.executable, "-S", "-B", "-m", "domains.rotary", *args],
                                  cwd=Path(__file__).resolve().parents[1],
                                  text=True, capture_output=True)

        good = run("--n", "8", "--marks", "1", "3", "4", "--json")
        self.assertEqual(good.returncode, 0, good.stderr)
        record = json.loads(good.stdout)
        self.assertEqual(record["horizon"], 4)
        self.assertEqual(len(record["traces"]), 8)
        self.assertTrue(record["policy"])
        self.assertIsNone(json.loads(run("--marks", "--json").stdout)["horizon"])
        self.assertIn("Minimum ticks=5", run("--marks", "0", "--delay", "1").stdout)
        self.assertIn("Impossible", run("--marks", "0", "4").stdout)
        self.assertEqual(run("--marks", "2", "2").returncode, 2)


if __name__ == "__main__":
    unittest.main()
