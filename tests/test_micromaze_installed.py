"""Regression tests for the finite refutations and the scalable construction."""
from itertools import product
import unittest

from experiments.micromaze.indispensable import Family, check_histories, verify_family
from experiments.micromaze.installed_audit import (
    board, choose, extrema_failure, first_member, independent, original, refutation,
)


class InstalledTests(unittest.TestCase):
    def test_two_different_conjectures(self):
        example = extrema_failure()
        self.assertEqual((example["installed"], example["reduced"]), (26, 27))
        result = refutation()
        self.assertEqual(result["disposition"], "REFUTED")
        self.assertIn("killed at (10,)", result["detail"])

    def test_five_indispensable_sites(self):
        c, sites = board()
        maze = c.maze()
        self.assertEqual((maze.full, c.blind), (22, 30))
        for mask, time in ((31, 28), (30, 29), (29, 29), (27, 30), (23, 30), (15, 29)):
            layout = choose(sites, mask)
            answer = original(maze, layout, c.k, replay=True)
            cases = zip(product(c.arrivals, repeat=2), [t["actions"] for t in answer.traces])
            report = check_histories(c.rail, layout, cases)
            self.assertEqual((answer.horizon, report["horizon"]), (time, time))
            self.assertFalse(independent(c, layout, time-1))

    def test_dyadic_deadlines(self):
        self.assertEqual(first_member(), dict(all_sites=38, deletions=[39]*4))
        for r in (1, 2):
            result = verify_family(r)
            self.assertEqual(result["starts"], (5*2**r+3)**2)
            self.assertEqual(result["horizon"], result["blind"]-(2**r-1))
            self.assertEqual(len(result["sites"]), r+3)

    def test_early_intervals(self):
        for r in range(1, 13):
            f = Family(r)
            for u in range(f.q):
                self.assertTrue(any(u <= z <= 2*u for z in f.early))
            for i in range(r):
                u = 2**i-1
                hits = [x-f.k for x, y in f.sites if y == 0 and f.k+u <= x <= f.k+2*u]
                self.assertEqual(hits, [f.early[i]])

    def test_hidden_state_cannot_choose_a_command(self):
        f = Family(2)
        cases = [((2*f.k-u, f.k+1), f.word(u, 1)) for u in (0, f.q+1)]
        check_histories(f.board.rail, f.sites, cases)
        with self.assertRaisesRegex(AssertionError, "ambiguous history"):
            check_histories(f.board.rail, (), cases)


if __name__ == "__main__":
    unittest.main()
