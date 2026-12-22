"""Small-integer affine hypotheses for observations with bounded residuals.

Training only. A consensus describes a sample. It never earns a proof grade.
All features are integer-valued. Responses and tolerance use the same fixed
point unit, with 'unit' ticks per physical unit.
"""
from collections import defaultdict
from dataclasses import dataclass
from itertools import product
from typing import Optional, Tuple


@dataclass(frozen=True)
class Affine:
    weights: Tuple[int, ...]
    offset: int

    def __call__(self, features):
        if len(features) != len(self.weights):
            raise ValueError("wrong feature count")
        return self.offset + sum(a * x for a, x in zip(self.weights, features))


@dataclass(frozen=True)
class Search:
    model: Optional[Affine]
    support: int
    candidates: int
    tied: int
    reason: str


def consensus(observations, *, unit, tolerance, max_weight=3, max_offset=64):
    """Count in-band rows, breaking ties by total absolute error.

    Refuse weak or ambiguous fits. Offsets, including zero, are in whole
    physical units. The search includes the entire constant family.
    """
    for bound in (unit, tolerance, max_weight, max_offset):
        if type(bound) is not int or bound < 0:
            raise ValueError("expected nonnegative integer parameters")
    points = list(observations)
    if not points or unit == 0 or not points[0][0]:
        raise ValueError("expected data, features and a positive unit")
    width = len(points[0][0])
    for x, y in points:
        if len(x) != width or any(type(v) is not int for v in (*x, y)):
            raise ValueError("expected equally wide integer observations")

    best, winner = None, None
    count = ties = 0
    for weights in product(range(-max_weight, max_weight + 1), repeat=width):
        slope = Affine(weights, 0)
        residuals = [y - unit * slope(x) for x, y in points]
        # Each row votes for the whole offsets inside its tolerance interval.
        # Rank all offsets, including zero-vote ones if no line has any votes.
        votes = defaultdict(int)
        for r in residuals:
            lo = max(-max_offset, -((tolerance - r) // unit))
            hi = min(max_offset, (r + tolerance) // unit)
            for b in range(lo, hi + 1):
                votes[b] += 1
        count += 2 * max_offset + 1
        peak = max(votes.values(), default=0)
        if best is not None and peak < best[0]:
            continue
        offsets = votes if peak else range(-max_offset, max_offset + 1)
        for b in offsets:
            if votes[b] != peak:
                continue
            score = peak, -sum(abs(r - unit * b) for r in residuals)
            if best is None or score > best:
                best, winner, ties = score, Affine(weights, b), 1
            elif score == best:
                ties += 1
    support = best[0]
    if support * 2 <= len(points):
        return Search(None, support, count, ties, "no majority")
    if ties != 1:
        return Search(None, support, count, ties, "ambiguous")
    return Search(winner, support, count, ties, "unique majority")
