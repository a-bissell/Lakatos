"""Public action adapters. The command line emits only sampled development data.

Each action is the list of ordered pairs to toggle. Undirected edges contribute
both orientations, loops only one. Applying the same action again is the inverse.
"""
import argparse
from itertools import combinations, permutations
import json
from random import Random
from typing import Iterator


CASES = ('switch', 'renamed', 'synthetic', 'null')
LABELS = ('tu', 'ra', 've', 'li', 'zo', 'pa')
ALIASES = ('mi', 'se', 'ka', 'ob', 'yu', 'da')
SWITCH_ORDERS = range(1, 6)
SYNTHETIC_ORDER = 3
NULL_ORDER = 3
VALIDATION_COUNTS = {'switch': 1944, 'renamed': 1944, 'synthetic': 36, 'null': 1}


def _transition(names, before, after, reverse=False):
    def rows(edges):
        directed = edges | {(v, u) for u, v in edges}
        return [[names[x], names[y]] for x, y in sorted(directed, reverse=reverse)]

    def state(edges):
        return dict(items=list(reversed(names) if reverse else names), relation=rows(edges))

    return dict(before=state(before), action=rows(before ^ after), after=state(after))


def _subset(pairs, mask):
    return {pair for i, pair in enumerate(pairs) if mask & (1 << i)}


def _switches(n, renamed, rng=None):
    """Rank by support, ordered pair of matchings and unchanged-edge mask.

    Every directed switch has a unique rank. Sampling ranks avoids bias toward
    graphs with fewer legal actions, without building all the development rows.
    """
    if n < 4:
        return
    names = (ALIASES if renamed else LABELS)[:n]
    pairs = tuple(combinations(range(n), 2))
    supports = tuple(combinations(range(n), 4))
    choices = tuple(permutations(range(3), 2))
    masks = 1 << (len(pairs) - 4)
    ranks = range(len(supports) * len(choices) * masks)
    for rank in ranks if rng is None else rng.sample(ranks, 64):
        index, mask = divmod(rank, masks)
        support, choice = divmod(index, len(choices))
        a, b, c, d = supports[support]
        matchings = ({(a, b), (c, d)}, {(a, c), (b, d)}, {(a, d), (b, c)})
        i, j = choices[choice]
        old, new = matchings[i], matchings[j]
        rest = _subset([p for p in pairs if p not in old and p not in new], mask)
        yield _transition(names, rest | old, rest | new, renamed)


def _synthetic(n, marked):
    """Move an edge to a vacancy, or toggle one clear of a single marked atom."""
    pairs = tuple(combinations(range(n), 2))
    for mask in range(1 << len(pairs)):
        present = _subset(pairs, mask)
        if marked:
            for i in range(n):
                source = present | {(i, i)}
                for pair in pairs:
                    if i not in pair:
                        yield _transition(LABELS[:n], source, source ^ {pair})
        else:
            for old, new in permutations(pairs, 2):
                if old in present and new not in present:
                    yield _transition(LABELS[:n], present, present ^ {old, new})


def development(case: str, seed: int) -> list[dict]:
    """Use different carrier sizes from validation in all four cases."""
    rng = Random(seed)
    if case in ('switch', 'renamed'):
        rows = list(_switches(6, case == 'renamed', rng))
        return rows[::-1] if case == 'renamed' else rows
    if case == 'synthetic':
        rows = [row for mark in (False, True)
                for row in rng.sample(list(_synthetic(4, mark)), 32)]
        rng.shuffle(rows)
        return rows
    if case == 'null':
        return [_transition(names, set(), set())
                for names in rng.sample(list(permutations(LABELS)), 64)]
    raise ValueError('unknown case')


def validation(case: str) -> Iterator[dict]:
    if case in ('switch', 'renamed'):
        for n in SWITCH_ORDERS:
            yield from _switches(n, case == 'renamed')
    elif case == 'synthetic':
        for mark in (False, True):
            yield from _synthetic(SYNTHETIC_ORDER, mark)
    elif case == 'null':
        yield _transition(LABELS[:NULL_ORDER], set(), set())
    else:
        raise ValueError('unknown case')


def _expected(case):
    """Independent cover by source graph. Compare unordered edges as bit masks."""
    if case == 'null':
        yield NULL_ORDER, 0, 0
        return
    for n in (SYNTHETIC_ORDER,) if case == 'synthetic' else SWITCH_ORDERS:
        pairs = tuple(combinations(range(n), 2))
        for source in range(1 << len(pairs)):
            present = [i for i in range(len(pairs)) if source & (1 << i)]
            absent = [i for i in range(len(pairs)) if i not in present]
            if case == 'synthetic':
                for old in present:
                    for new in absent:
                        yield n, source, source ^ (1 << old) ^ (1 << new)
                for j, pair in enumerate(pairs):
                    for atom in set(range(n)) - set(pair):
                        marked = source | (1 << (len(pairs) + atom))
                        yield n, marked, marked ^ (1 << j)
            else:
                for a, b in combinations(present, 2):
                    atoms = set(pairs[a] + pairs[b])
                    if len(atoms) == 4:
                        for c, d in combinations(absent, 2):
                            if set(pairs[c] + pairs[d]) == atoms:
                                yield n, source, source ^ (1 << a) ^ (1 << b) ^ (1 << c) ^ (1 << d)


def _relation(rows, names):
    if type(rows) is not list or any(type(p) is not list or len(p) != 2 for p in rows):
        raise ValueError('malformed ordered pairs')
    pairs = set(map(tuple, rows))
    if len(rows) != len(pairs) or any(x not in names or (y, x) not in pairs for x, y in pairs):
        raise ValueError('not a symmetric relation on the given carrier')
    return pairs


def validate_coverage(case: str, rows) -> bool:
    """Check replay, labels and exact equality to the independent finite cover."""
    if case not in CASES:
        return False
    try:
        rows = list(rows)
        if len(rows) != VALIDATION_COUNTS[case]:
            return False
        missing = set(_expected(case))
        for row in rows:
            if type(row) is not dict or row.keys() != {'before', 'after', 'action'}:
                return False
            before, after = row['before'], row['after']
            n = len(before['items'])
            names = (ALIASES if case == 'renamed' else LABELS)[:n]
            for state in (before, after):
                if (type(state) is not dict or state.keys() != {'items', 'relation'} or
                        type(state['items']) is not list or len(state['items']) != len(names) or
                        set(state['items']) != set(names)):
                    return False
            left = _relation(before['relation'], names)
            right = _relation(after['relation'], names)
            if _relation(row['action'], names) != left ^ right:
                return False
            pairs = tuple(combinations(names, 2)) + tuple((x, x) for x in names)
            masks = [sum(1 << i for i, p in enumerate(pairs) if p in rel) for rel in (left, right)]
            missing.remove((n, *masks))
    except (KeyError, TypeError, ValueError):
        return False
    return not missing


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=CASES)
    parser.add_argument('seed', type=int)
    args = parser.parse_args()
    print(json.dumps(development(args.case, args.seed), separators=(',', ':')))
