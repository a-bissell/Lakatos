"""Deadlines, observation histories and limits of the spacing law."""
from itertools import product
import unittest

from experiments.micromaze.twins import Comb, irregular
from experiments.micromaze.twins_audit import profile, refutation
from experiments.micromaze.twins_sites import envelopes, obstruction, upstream


class TwoJunctionTests(unittest.TestCase):
    def test_gap_law(self):
        for g, sites, time in [(4, [10, 11, 12], 10), (5, [11, 12], 10),
                               (6, [12], 10), (7, [], 11), (8, [], 12), (10, [], 12)]:
            r = profile(4, g, 1, pairs=g == 7)
            self.assertEqual((r["exact_sites"], r["best_single"]), (sites, time))
            if g == 7:
                self.assertEqual((r["pairs"], r["exact_pairs"]), (561, 49))
        row = refutation()
        self.assertEqual(row["disposition"], "REFUTED")
        self.assertIn("killed at (7,)", row["detail"])

    def test_deadline_does_not_imply_shortest_routes(self):
        c = Comb(2, 5, 2)
        self.assertEqual(c.full, c.blind)
        self.assertEqual(len(c.minimum_sites()), 2)
        with self.assertRaises(AssertionError):
            c.check_policy([6])
        c.check_policy([6], "single")
        c.check_policy(c.minimum_sites())

    def test_dark_and_higher_multiplicity(self):
        for k, m in product(range(2, 5), range(2, 5)):
            for g in (k, k+1, k+2, k+3):
                c = Comb(k, g, 2, m)
                sites = c.minimum_sites()
                self.assertTrue(c.exact(sites))
                c.check_policy(sites)
                dark = c.minimum_sites(True)
                if m > 2 and g == k:
                    self.assertIsNone(dark)
                    self.assertFalse(any(c.dark([x]) for x in c.windows[0]))
                else:
                    self.assertTrue(c.dark(dark))
                    self.assertTrue(c.exact(dark))
                    self.assertEqual(len(dark), 1 if g == k else m)
        self.assertEqual(Comb(2, 2, 2, 3).minimum_sites(), (6,))

    def test_installed_detectors(self):
        self.assertEqual([r["time"] for r in obstruction()], [15]*15+[14])
        self.assertEqual(envelopes(3, 3)["classes"], 168)
        c = Comb(5, 15)
        self.assertEqual(upstream(c, [5, 20]), c.blind)
        self.assertEqual(upstream(c, [6, 21]), c.full+2)
        with self.assertRaises(ValueError):
            upstream(c, [16])

    def test_leader_first_matches_original_dynamics(self):
        c = Comb(2, 2, 2)
        maze, rail = c.maze(), c.rail

        def xy(i):
            row, col = divmod(i, maze.w)
            return col, c.h-row

        for state in maze.states:
            for a in "URDL":
                self.assertEqual(rail.step(tuple(map(xy, state)), a),
                                 tuple(map(xy, maze.step(state, a))))

    def test_irregular_spacing_can_reward_backtracking(self):
        r = irregular(3)
        self.assertEqual(r["turns"], [18, 25, 33, 42, 49, 56])
        self.assertEqual((len(r["direct"]), len(r["detour"])), (18, 17))
        for s in range(3, 13):
            r = irregular(s, 4)
            self.assertEqual(len(r["direct"])-len(r["detour"]), s-2)


if __name__ == "__main__":
    unittest.main()
