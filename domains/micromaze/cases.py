"""Finite experiment families, with row-major cell numbers including walls."""
from itertools import product

from .solver import Maze


def geometry(mask=7):
    """Four independently removable obstacles in a 5 by 6 workspace."""
    if type(mask) is not int or not 0 <= mask <= 15:
        raise ValueError("mask must lie in 0..15")
    walls = {x for k, x in enumerate((4, 9, 16, 15)) if (mask >> k) & 1}
    rows = tuple("".join("#" if 6*r+c in walls else "." for c in range(6)) for r in range(5))
    return Maze(rows, (5, 0), product((7, 13, 14, 20), (18, 24, 25, 26)))


def examples():
    # name, display name, maze, sensing mode, default detector
    return [
        ("crossing", "Crossing · 16 starts", geometry(), "binary", 21),
        ("pocket", "Pocket · 9 starts",
         Maze(("..#..", "..#..", ".....", "..##."), (12, 14),
              product((1, 5, 6), (11, 15, 16))), "binary", 11),
        ("unknown", "All positions · 156 starts",
         Maze(("...##", ".#.#.", "...#.", "##..."), (1, 0)), "B", 5),
        ("single", "One wall · 16 starts", geometry(4), "binary", 21),
    ]


def label(maze, cell):
    return chr(65+cell % maze.w) + str(1+cell//maze.w)
