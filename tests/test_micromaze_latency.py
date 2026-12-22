"""Regression tests for sampling, hidden starts and the two notions of free delay."""
import unittest
from itertools import product

from domains.micromaze import ACTIONS, Maze
from experiments.micromaze.audit import step
from experiments.micromaze.delay_solver import DelayedController, replay_policy, solve
from experiments.micromaze.latency import (best_time, downstream_witness, matches_full,
    matches_instant, monotone_limit, monotone_time, monotone_witness, shortest_sites)
from experiments.micromaze.twins import Comb, sweep


def literal_search(maze, spots, delay, budget):
    """Tiny-board reference using entire physical paths and no distance pruning."""
    def wins(paths, left):
        groups = {}
        for path in paths:
            seen = None if len(path) <= delay else tuple(x in path[-1-delay] for x in spots)
            groups.setdefault(seen, []).append(path)
        for group in groups.values():
            if all(p[-1] == maze.goals for p in group):
                continue
            if not left or not any(wins([p + (step(maze.rows, p[-1], a),) for p in group],
                                        left-1) for a in ACTIONS):
                return False
        return True
    return wins([(s,) for s in maze.starts], budget)


class LatencyTests(unittest.TestCase):
    def test_literal_history_search(self):
        m = Maze(("#..", "..."), (1, 2), [(1, 2), (3, 5), (3, 4), (4, 5)])
        for spots, d in product([(), (3,), (1, 5)], range(4)):
            control = DelayedController(m, spots, d)
            for budget in range(5):
                with self.subTest(spots=spots, delay=d, budget=budget):
                    self.assertEqual(control.possible(budget),
                                     literal_search(m, spots, d, budget))

    def test_zero_delay_agrees_with_original_controller(self):
        c = Comb(4, 6, 2)
        m = c.maze()
        for x in (12, 11, 14, 18):
            spots = (c.h*m.w+x,)
            original = m.controller("binary", spots).solve(2)
            result = solve(c, spots, 0)
            self.assertEqual((result.horizon, result.pointwise),
                             (original.horizon, original.pointwise))

    def test_interval_and_blind_tie(self):
        for d, expected in enumerate(([10, 11, 12], [10, 11], [10], [])):
            self.assertEqual(list(shortest_sites(Comb(4, 4), d)), expected)
        c = Comb(2, 5)
        self.assertTrue(matches_full(c, 100))
        self.assertFalse(shortest_sites(c, 100))
        self.assertFalse(solve(c, [], 100).pointwise)
        self.assertEqual(best_time(Comb(5, 5), 10**60), Comb(5, 5).blind)

    def test_delivered_samples_and_stopping(self):
        c = Comb(3, 4, 2)
        m = c.maze()
        spots = [c.h*m.w+8]
        result = DelayedController(m, spots, 1).solve(0)
        self.assertTrue(result.pointwise)
        for start, trace in zip(m.starts, result.traces):
            self.assertEqual(trace["readings"][:2], [None, str(int(spots[0] in start))])
        self.assertIsNone(DelayedController(m, spots, 2).solve(0))
        with self.assertRaisesRegex(AssertionError, "inconsistent"):
            replay_policy(m, spots, 2, [t["actions"] for t in result.traces])
        # Both words physically succeed. Blind histories disagree on stopping.
        blind = [sweep(c.arrivals, c.h)] * len(m.starts)
        blind[-1] += "U"
        with self.assertRaisesRegex(AssertionError, "inconsistent"):
            replay_policy(m, [], 0, blind)
        self.assertEqual(DelayedController(m, spots, 10**60).solve(1).horizon, c.blind)

    def test_shift_counterexample(self):
        c = Comb(4, 6)
        self.assertEqual([best_time(c, d) for d in range(5)], [10, 11, 11, 12, 12])
        self.assertEqual(Comb(4, 6+2).best_single, 12)
        self.assertEqual(monotone_limit(c, 3), 2)
        witness = monotone_witness(c, 2)
        self.assertEqual((witness.site, witness.check(c, 2)), (11, 11))
        self.assertIsNone(monotone_limit(c, 4))
        self.assertEqual(monotone_limit(Comb(4, 7), 2), -1)

    def test_downstream_boundary_and_replay(self):
        for k, g, tie in [(6, 10, False), (6, 11, True), (7, 12, False),
                          (7, 13, True), (8, 14, True), (11, 21, True)]:
            c = Comb(k, g, 3)
            self.assertEqual(matches_instant(c, 1), tie)
            self.assertFalse(matches_instant(c, 2))
            if tie:
                w = downstream_witness(c)
                self.assertEqual((w.site, w.check(c, 1)), (3*k+1, c.best_single))
            else:
                with self.assertRaises(ValueError):
                    downstream_witness(c)
        c = Comb(6, 11)
        w = downstream_witness(c)
        self.assertEqual(w.words[18], "RRRRRRRURURURRULU")
        self.assertEqual((c.full, c.best_single, w.check(c, 1), c.blind), (14, 17, 17, 18))
        self.assertTrue(matches_instant(Comb(11, 22), 200))

    def test_unrestricted_can_beat_forward(self):
        c = Comb(8, 11)
        self.assertEqual(monotone_time(c, 3), 22)
        self.assertEqual(best_time(c, 3), 21)

    def test_model_bounds(self):
        c = Comb(3, 3)
        for delay in (-1, 1.5, True):
            with self.assertRaises(ValueError):
                best_time(c, delay)
            with self.assertRaises(ValueError):
                DelayedController(c.maze(), [], delay)
        with self.assertRaises(ValueError):
            matches_full(Comb(3, 3, 1, 3), 0)
        with self.assertRaises(ValueError):
            DelayedController(c.maze(), [9, 9], 0)


if __name__ == "__main__":
    unittest.main()
