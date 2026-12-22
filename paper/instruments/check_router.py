"""Check the immediate-readout predictions printed in the instruments note."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from experiments.micromaze.twins import Comb


def check(gap):
    comb = Comb(4, gap, 1)
    maze = comb.maze()
    # Maze indices include the row containing the two pockets.
    first = maze.w + 12
    if len(maze.starts) != 16:
        raise AssertionError("The bench design assumes 16 hidden start pairs")

    def deadline(sites):
        mode = "binary" if sites else "blind"
        policy = maze.controller(mode, sites).solve(2)
        if policy is None:
            raise AssertionError((gap, sites, "no solution by pulse 12"))
        return policy.horizon

    fixed = deadline([first])
    if fixed != min(deadline([cell]) for cell in maze.cells):
        raise AssertionError((gap, "first turn is suboptimal"))
    return gap, maze.full, fixed, deadline([first, first + gap]), deadline([])


def main():
    lines = (HERE / "README.md").read_text(encoding="utf-8").splitlines()
    for gap in (5, 6, 7, 8):
        row = "| " + " | ".join(map(str, check(gap))) + " |"
        if lines.count(row) != 1:
            raise AssertionError("Expected one row in README.md matching " + row)
        print(row)


if __name__ == "__main__":
    main()
