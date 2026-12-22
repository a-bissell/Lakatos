"""Run from the repository root with python -m domains.micromaze."""
import argparse
import json
from math import inf
from .cases import examples, label


def main():
    choices = {key: (m, mode, spot) for key, _, m, mode, spot in examples()}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--maze", choices=choices, default="crossing")
    parser.add_argument("--mode", choices=("full", "blind", "tagged", "binary", "A", "B"))
    parser.add_argument("--spots", nargs="+", help="one or more sensor cells, such as D4")
    parser.add_argument("--extra", type=int, default=10, help="maximum pulses above the full optimum")
    parser.add_argument("--json", action="store_true", help="include all ordered trajectories")
    args = parser.parse_args()
    maze, default, spot = choices[args.maze]
    mode = args.mode or default
    if mode in ("full", "blind") and args.spots:
        parser.error("full and blind use no spots")
    by_label = {label(maze, x): x for x in maze.cells}
    try:
        spots = ([by_label[s.upper()] for s in args.spots] if args.spots else
                 [] if mode in ("full", "blind") else [spot])
        result = maze.controller(mode, spots).solve(args.extra)
    except (KeyError, ValueError) as e:
        parser.error(f"invalid cell or argument {e}")
    if result is None:
        parser.exit(2, f"no policy within {maze.full+args.extra} pulses, larger deadlines unresolved\n")
    status = "impossible" if result.horizon == inf else "optimal"
    if args.json:
        print(json.dumps(dict(rows=maze.rows, goals=maze.goals, mode=mode, spots=spots,
                              full=maze.full, status=status, pointwise=result.pointwise,
                              limited=result.horizon if status == "optimal" else None,
                              traces=result.traces), allow_nan=False))
        return
    print(f"{args.maze}  starts={len(maze.starts)}  mode={mode}  "
          f"spots={[label(maze, x) for x in spots]}  full={maze.full}  "
          f"limited={result.horizon}  every_start={result.pointwise}")
    if status == "impossible":
        print("Exchanged labels are indistinguishable under this sensor.")
    for i, trace in zip(maze.initial, result.traces):
        a, b = maze.states[i]
        actions = trace["actions"]
        print(f"A={label(maze,a)} B={label(maze,b)}   {maze.dist[i]:2d} vs {len(actions):2d}   {actions}")


if __name__ == "__main__":
    main()
