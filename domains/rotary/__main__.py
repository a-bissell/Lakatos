"""Run 'python -m domains.rotary --n 8 --marks 1 3 4' from the checkout."""

import argparse
from dataclasses import asdict
import json
from math import inf

from .solver import period, solve


def main(argv=None):
    parser = argparse.ArgumentParser(description="Find a shortest guaranteed homing policy.")
    parser.add_argument("--n", type=int, default=8, help="number of detents (default 8)")
    parser.add_argument("--marks", type=int, nargs="*", default=(0,), metavar="I",
                        help="zero-based marked positions (default 0), omit values for no marks")
    parser.add_argument("--delay", type=int, metavar="R",
                        help="reveal position after R ticks (default never)")
    parser.add_argument("--json", action="store_true",
                        help="include policy and traces in JSON, null horizon if impossible")
    args = parser.parse_args(argv)
    try:
        result = solve(args.n, args.marks, args.delay)
    except ValueError as exc:
        parser.error(str(exc))

    traces = result.replay()
    p = period(result.n, result.marks)
    if args.json:
        data = asdict(result)
        data["period"] = p
        data["traces"] = [asdict(row) for row in traces]
        if result.horizon == inf:
            data["horizon"] = None
        print(json.dumps(data, allow_nan=False, sort_keys=True))
        return

    delay = "never" if result.delay is None else result.delay
    print(f"n={result.n} marks={list(result.marks)} period={p} delay={delay}")
    if result.horizon == inf:
        print(f"Impossible. Starts 0 and {p} remain indistinguishable.")
        return
    print(f"Minimum ticks={result.horizon}  full information={result.n // 2}"
          f"  penalty={result.horizon - result.n // 2}")
    readings = max(8, result.horizon)
    moves = max(13, result.horizon)
    print(f"Start  {'Readings':<{readings}}  Disclosure  {'Moves (-/+/.)':<{moves}}"
          "  Positions including start")
    for row in traces:
        actions = "".join({-1: "-", 0: ".", 1: "+"}[d] for d in row.actions)
        known = "-" if row.disclosed is None else str(row.disclosed)
        path = " ".join(map(str, row.positions))
        print(f"{row.start:5}  {row.observations:<{readings}}  {known:>10}"
              f"  {actions:<{moves}}  {path}")


if __name__ == "__main__":
    main()
