"""Eight detents, exact motion, at most one flipped reading over the run.

This independent finite-horizon search also allows a timed hold for an
additional reading. Every command depends only on the received bit string.
"""

import argparse
from functools import cache
import json


SLOTS = range(8)
ALL = 255
SHIFT = {d: [sum(1 << ((x + d) % 8) for x in SLOTS if s >> x & 1)
             for s in range(256)] for d in (-1, 0, 1)}
BALL = [sum(1 << x for x in SLOTS if min(x, 8 - x) <= t) for t in range(5)]


def controller(mask, ticks):
    """Return a prefix-to-move policy or None if the deadline is impossible."""
    @cache
    def plan(clean, spent, left):
        # Positions in clean have the error available, those in spent do not.
        if (clean | spent) & ~BALL[min(left, 4)]:
            return None
        if left == 0:
            return ()
        branches = []
        for bit, matching in enumerate((ALL ^ mask, mask)):
            a = clean & matching
            b = (spent & matching) | (clean & ~matching)
            if not (a | b):
                continue
            for move, shift in SHIFT.items():
                child = plan(shift[a], shift[b], left - 1)
                if child is not None:
                    branches.append((str(bit), move, child))
                    break
            else:
                return None
        return tuple(branches)

    tree = plan(ALL, 0, ticks)
    plan.cache_clear()
    if tree is None:
        return None
    policy = {}

    def expand(node, history):
        for bit, move, child in node:
            policy[history + bit] = move
            expand(child, history + bit)

    expand(tree, "")
    return policy


def replay(marks, ticks, policy):
    """Simulate each physical start with no flip and each possible flip time."""
    seen = set()
    for start in SLOTS:
        for flip in [None, *range(ticks)]:
            x, history = start, ""
            for t in range(ticks):
                history += str(int((x in marks) ^ (t == flip)))
                seen.add(history)
                move = policy[history]
                if move not in (-1, 0, 1):
                    raise ValueError(("bad command", history, move))
                x = (x + move) % 8
            if x != 0:
                raise ValueError(("missed home", start, flip, history, x))
    if seen != policy.keys():
        raise ValueError("unreachable policy entry")
    return 8 * (ticks + 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print both policies and counts")
    args = parser.parse_args()
    # A shorter guarantee could be padded with holds, ignoring new readings.
    optimal = []
    for mask in range(256):
        if controller(mask, 6) is not None:
            raise ValueError(("unexpected six-tick controller", mask))
        policy = controller(mask, 7)
        if policy is not None:
            marks = tuple(i for i in SLOTS if mask >> i & 1)
            replay(marks, 7, policy)
            optimal.append(marks)
    if len(optimal) != 12 or {len(marks) for marks in optimal} != {4}:
        raise ValueError(("unexpected seven-tick layouts", optimal))
    examples = []
    for marks, ticks in [((1, 3, 4), 8), ((0, 1, 2, 3), 7)]:
        mask = sum(1 << i for i in marks)
        policy = controller(mask, ticks)
        if policy is None or controller(mask, ticks - 1) is not None:
            raise ValueError(("incorrect minimum", marks, ticks))
        runs = replay(marks, ticks, policy)
        examples.append(dict(marks=marks, ticks=ticks, runs=runs, policy=policy))
    if args.json:
        print(json.dumps(dict(six_tick_failures=256, optimal=optimal, examples=examples),
                         indent=2))
    else:
        print("All 256 layouts fail at six ticks.")
        print("Exactly 12 layouts win in seven ticks, each with four marks.")
        for row in examples:
            print(f"marks={row['marks']}  minimum={row['ticks']}  runs={row['runs']}"
                  f"  prefixes={len(row['policy'])}")


if __name__ == "__main__":
    main()
