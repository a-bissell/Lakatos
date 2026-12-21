"""Public packet experiments. The CLI emits ordered development pairs only.

The main family deliberately uses powers of the number of piles. We hold
out both shorter and longer packets and test an off-family length separately.
Opaque tokens identify the same card across a step. Index zero is the top.
"""
import argparse
import json
from pathlib import Path
from random import Random
import sys

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from deck_sim import deal_into_piles, gather_order


PILES = {'two': 2, 'three': 3, 'two-renamed': 2, 'three-renamed': 3}
CASES = tuple(PILES)
TRAIN_WIDTHS = (3, 4, 5)
VALIDATION_WIDTHS = (2, 6)


def step(case: str, before: list[str]) -> list[str]:
    """Deal face down, then stack whole piles in deal order."""
    piles = deal_into_piles(before, PILES[case])
    return gather_order(piles, range(len(piles)))


def negative(before: list[str]) -> list[str]:
    """A new operation for the scorer. Swap only the top two cards."""
    if len(before) < 2:
        raise ValueError('swap requires two cards')
    return [before[1], before[0], *before[2:]]


def _rows(case, seed, split, sizes):
    rng = Random(f'{seed}/{case}/{split}')
    labels = iter(rng.sample(range(1 << 48), sum(sizes)))
    rows = []
    for size in sizes:
        before = [f'{next(labels):012x}' for _ in range(size)]
        rows.append(dict(before=before, after=step(case, before)))
    # Change the enumeration order only. Packet order carries meaning.
    return rows[::-1] if case.endswith('-renamed') else rows


def development(case: str, seed: int) -> list[dict]:
    return _rows(case, seed, 'development', [PILES[case]**k for k in TRAIN_WIDTHS])


def validation(case: str, seed: int) -> list[dict]:
    return _rows(case, seed, 'validation', [PILES[case]**k for k in VALIDATION_WIDTHS])


def stress_size(case: str) -> int:
    return PILES[case]**3 + 1


def stress(case: str, seed: int) -> list[dict]:
    return _rows(case, seed, 'stress', [stress_size(case)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=CASES)
    parser.add_argument('seed', type=int)
    args = parser.parse_args()
    print(json.dumps(development(args.case, args.seed), separators=(',', ':')))
