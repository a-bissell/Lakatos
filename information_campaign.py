"""Exact fixed-horizon comparison of full positions and ordered pile reports."""
import csv
import sys
from collections import Counter, defaultdict
from itertools import permutations

from deck_sim import deal_into_piles, gather_order


def campaign(n, b, cap=24):
    """Compute all ordered targets together. Bit x*n+y denotes target (x,y)."""
    if not 2 <= b <= n or cap < 1:
        raise ValueError("Need 2 <= b <= n and a positive depth cap")
    piles = deal_into_piles(list(range(n)), b)
    moves = []
    for order in permutations(range(b)):
        deck = gather_order(piles, order)
        moves.append([deck.index(x) for x in range(n)])
    pairs = list(permutations(range(n), 2))
    # Intern all reachable uncertainty sets and singleton (full-information) states.
    states = [((x, y),) for x, y in pairs] + [tuple(pairs)]
    index = {s: i for i, s in enumerate(states)}
    root = len(pairs)
    edges = []
    for state in states:  # newly interned states are visited in this same loop
        groups = defaultdict(list)
        for x, y in state:
            groups[x % b, y % b].append((x, y))
        branches = []
        for group in groups.values():
            choices = set()
            for move in moves:
                child = tuple(sorted((move[x], move[y]) for x, y in group))
                if child not in index:
                    index[child] = len(states)
                    states.append(child)
                choices.add(index[child])
            branches.append(tuple(choices))
        edges.append(branches)

    bits = [1 << (x*n + y) for x, y in pairs]
    universe = sum(bits)
    wins = bits + [0] * (len(states) - root)
    full, reports = {}, {}
    for depth in range(1, cap+1):
        new = []
        for branches in edges:
            common = universe
            for choices in branches:
                possible = 0
                for child in choices:
                    possible |= wins[child]
                common &= possible
                if not common:
                    break
            new.append(common)
        all_starts = universe
        for mask in new[:root]:
            all_starts &= mask
        assert not (new[root] & ~all_starts)
        for pair, bit in zip(pairs, bits):
            if all_starts & bit:
                full.setdefault(pair, depth)
            if new[root] & bit:
                reports.setdefault(pair, depth)
        if new == wins or new[root] == universe:
            break
        wins = new
    return full, reports


def sweep(out):
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["cards", "piles", "ordered_targets", "full_found", "reports_found",
                     "gap0", "gap1", "gap2", "gap3", "top_bottom_full",
                     "top_bottom_reports", "max_gap_A", "max_gap_B", "full", "reports"])
    for n in range(2, 101):
        for b in (range(2, min(5, n)+1) if n <= 32 else [3]):
            f, r = campaign(n, b)
            assert all(m[y, x] == d for m in (f, r) for (x, y), d in m.items())
            gaps = Counter(r[t]-f[t] for t in r)
            if set(gaps) - {0, 1, 2, 3}:
                raise ValueError(f"Extend CSV for new gap at {n}, {b}: {gaps}")
            witness = []
            if r:
                t = min(r, key=lambda t: (f[t]-r[t], t))
                witness = [t[0]+1, t[1]+1, f[t], r[t]]
            writer.writerow([n, b, n*(n-1), len(f), len(r),
                             *(gaps[i] for i in range(4)), f.get((0, n-1)),
                             r.get((0, n-1)), *(witness or [None]*4)])


if __name__ == "__main__":
    sweep(sys.stdout)
