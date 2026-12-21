"""Reproduce the computational statements. Run from any directory, Python 3.9+.

Only the standard library and the checkout are required. This script does not
compile Lean, TeX, or C. Those commands are listed separately in README.md.
"""
import json
from itertools import combinations
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from domains.rotary import horizon
from domains.rotary.campaign import campaign
from domains.rotary.design import arc_horizon, sparse_layout
from check import audit
from check_budget import at_diameter, main as budget_audit


def check_arcs():
    count = 0
    for n in range(3, 18):
        for width in range(1, n):
            for start in range(n):
                marks = tuple((start + i) % n for i in range(width))
                for delay in (None, *range(2*n)):
                    got = horizon(n, marks, delay)
                    expected = arc_horizon(n, marks, delay)
                    if got != expected:
                        raise ValueError(("arc mismatch", n, marks, delay, got, expected))
                    count += 1
    print("Two runs, including wrapped arcs:", count, "costs checked")


def check_construction():
    small = triples = 0
    for n in range(4, 128):
        if n in (5, 7, 9):
            continue
        m = n // 2
        eps = 1 - n % 2
        marks = sparse_layout(n)
        if tuple(sorted(set(marks))) != marks or not set(marks) <= set(range(n)):
            raise ValueError(("bad marking", n, marks))
        if len(marks) > m.bit_length() + 2 - eps or not at_diameter(n, marks):
            raise ValueError(("construction failed", n, marks))
        if m <= 20:
            small += 1
            continue
        radii = [m - x for x in reversed(marks)]
        gaps = [b - a for a, b in zip(radii, radii[1:])]
        if radii[0] != eps or radii[-1] != m or len(set(gaps)) != len(gaps):
            raise ValueError(("bad radii", n, radii))
        if any(3*p > m+1 or p > r+1 for p, r in zip(gaps, radii)):
            raise ValueError(("bad spacing", n, radii))
        triples += 1
    if (small, triples) != (35, 86):
        raise ValueError(("incomplete base", small, triples))
    print("Sparse constructions independently replayed:", small, "base cases and", triples, "triples")


def check_results():
    recorded = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    # Normalize tuples to JSON arrays before exact comparison.
    if json.loads(json.dumps(campaign())) != recorded:
        raise ValueError("results.json differs from the Lakatos replay")
    rows = recorded["minimum_at_diameter"]
    if [row["n"] for row in rows] != list(range(3, 42)):
        raise ValueError("missing size in budget table")
    for row in rows:
        n, witness = row["n"], row["marks"]
        if witness is None:
            if n not in (3, 5, 7, 9):
                raise ValueError(("unexpected missing witness", n))
            continue
        if len(witness) != row["minimum"] or not at_diameter(n, witness):
            raise ValueError(("bad witness", row))
        if n <= 32 and n % 2 == 0:
            expected = (n - 1).bit_length()
            if row["minimum"] != expected:
                raise ValueError(("log prediction", n, row))
            for k in range(expected):
                for marks in combinations(range(n), k):
                    if at_diameter(n, marks):
                        raise ValueError(("smaller solution", n, marks))
    print("Lakatos replay matched. Smaller budgets excluded independently for even n through 32.")


def main():
    audit(horizon)
    check_arcs()
    check_construction()
    check_results()
    budget_audit()
    for name in ("generate.py", "one_error.py"):
        subprocess.run([sys.executable, "-B", "-S", str(HERE / "bench" / name)], check=True)
    subprocess.run([sys.executable, "-B", "-S", str(HERE / "bench" / "bench.py"),
                    "--self-test"], check=True)
    print("PASS  rotary Python verification")


if __name__ == "__main__":
    main()
