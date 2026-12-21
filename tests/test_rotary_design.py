"""Independent checks of the analytical formulas and design family."""
from itertools import combinations
import unittest

from domains.rotary import horizon, solve
from domains.rotary.campaign import campaign
from domains.rotary.design import arc_horizon, lower_bound, minimum_layout, sparse_layout


class DesignTests(unittest.TestCase):
    def test_arc_formula(self):
        for n in range(3, 11):
            for a in range(1, n):
                for i in range(n):
                    marks = tuple((i+j) % n for j in range(a))
                    for r in (None, *range(2*n)):
                        self.assertEqual(arc_horizon(n, marks, r), horizon(n, marks, r),
                                         (n, marks, r))
        for marks in ((), (0, 2), tuple(range(8))):
            with self.assertRaises(ValueError):
                arc_horizon(8, marks)

    def test_search_against_all_layouts(self):
        for n in range(3, 12):
            best = next((k for k in range(n+1) for s in combinations(range(n), k)
                         if horizon(n, s) == n//2), None)
            witness = minimum_layout(n)
            self.assertEqual(None if witness is None else len(witness), best)

    def test_construction(self):
        for n in range(3, 261):
            marks = sparse_layout(n)
            if n in (3, 5, 7, 9):
                self.assertIsNone(marks)
                continue
            self.assertIn(len(marks), (lower_bound(n), lower_bound(n)+1))
            self.assertEqual(horizon(n, marks), n//2)
            if n < 42:
                self.assertEqual(len(solve(n, marks).replay()), n)
        for j in range(5, 65):
            for n in ((1 << j) - 1, 1 << j, (1 << j) + 1, (1 << j) + 7):
                marks = sparse_layout(n)
                self.assertEqual(marks, tuple(sorted(set(marks))))
                self.assertLessEqual(len(marks), lower_bound(n) + 1)

    def test_counterexamples(self):
        result = campaign()
        self.assertEqual([row["disposition"] for row in result["refutations"]],
                         ["REFUTED", "REFUTED"])
        table = {row["n"]: row["minimum"] for row in result["minimum_at_diameter"]}
        for n in range(4, 33, 2):
            self.assertEqual(table[n], (n-1).bit_length())
        self.assertEqual([table[n] for n in (34, 36, 38, 40)], [5, 5, 6, 5])
        self.assertEqual([n for n in table if table[n] is None], [3, 5, 7, 9])
