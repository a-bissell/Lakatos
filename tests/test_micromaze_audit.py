"""Cross-check the optimized solver against a finite independent search."""
from itertools import permutations, product
import unittest

from domains.micromaze.solver import Maze
from experiments.micromaze.audit import check, step


def small_mazes():
    """All 57 two-by-three masks with at least two open cells."""
    for flat in product(".#", repeat=6):
        cells = tuple(i for i, symbol in enumerate(flat) if symbol == ".")
        if len(cells) >= 2:
            yield ("".join(flat[:3]), "".join(flat[3:])), cells


class IndependentMazeTests(unittest.TestCase):
    def test_transitions(self):
        count = 0
        for rows, cells in small_mazes():
            maze = Maze(rows, (cells[0], cells[-1]))
            for state in permutations(cells, 2):
                for pulse in "URDL":
                    self.assertEqual(maze.step(state, pulse), step(rows, state, pulse),
                                     (rows, state, pulse))
                    count += 1
        self.assertEqual(count, 1920)

    def test_deadlines(self):
        # Include exchanged identities, asymmetric uncertainty, and a known
        # goal. Vary deadline order to exercise reuse of successes and failures.
        count = 0
        for rows, cells in small_mazes():
            goals = (cells[0], cells[-1])
            pairs = tuple(permutations(cells, 2))
            restricted = tuple((cells[0], b) for b in cells[1:])
            for starts in (pairs, restricted, (goals,)):
                maze = Maze(rows, goals, starts)
                for mode in ("full", "blind", "tagged", "binary", "A", "B"):
                    spots = () if mode in ("full", "blind") else cells[1::2][:2]
                    control = maze.controller(mode, spots)
                    for bound in (0, 4, 2, 6, 1, 5, 3):
                        expected = check(rows, goals, starts, spots, mode, bound)
                        self.assertEqual(control.possible(bound), expected,
                                         (rows, goals, starts, mode, spots, bound))
                        count += 1
        self.assertEqual(count, 7182)

    def test_identity_sensitive_spot(self):
        rows = ("...", ".#.", "...")
        goals = (2, 8)
        starts = ((2, 7), (3, 7), (6, 2), (1, 3))
        maze = Maze(rows, goals, starts)
        for mode, optimum in (("A", 7), ("B", 8), ("binary", 7), ("tagged", 6)):
            with self.subTest(mode=mode):
                self.assertFalse(check(rows, goals, starts, (0,), mode, optimum - 1))
                self.assertTrue(check(rows, goals, starts, (0,), mode, optimum))
                self.assertEqual(maze.controller(mode, (0,)).solve().horizon, optimum)

    def test_nine_hidden_starts(self):
        rows = ("..#..", "..#..", ".....", "..##.")
        goals = (12, 14)
        starts = tuple(product((1, 5, 6), (11, 15, 16)))
        maze = Maze(rows, goals, starts)
        for mode, spots, optimum in (("full", (), 7), ("blind", (), 9),
                                     ("binary", (11,), 7)):
            with self.subTest(mode=mode):
                self.assertFalse(check(rows, goals, starts, spots, mode, optimum - 1))
                self.assertTrue(check(rows, goals, starts, spots, mode, optimum))
                self.assertEqual(maze.controller(mode, spots).solve().horizon, optimum)
