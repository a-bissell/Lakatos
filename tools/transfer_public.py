"""Public development universes for the transfer harness.

Each seed defines a finite successor table. Exchange moves a mark from a
marked atom to an unmarked one and perturbs the links. Rotation moves all
links around a ring of unordered pairs by a distance set by the marks and
perturbs the marks. Null draws a uniform nonidentity successor independently
for each state, without rejecting incidental patterns.

Four-atom training batches start with eight misleading observations in
both positive families. Validation covers all three-atom states, including
all loop patterns. Neither family nor any of these seeds is withheld.
"""
from itertools import combinations
from random import Random

from tools.action_universes import LABELS, _subset, _transition


SEED = 601


def _table(n, family, rng):
    marks = [(i, i) for i in range(n)]
    links = list(combinations(range(n), 2))
    rng.shuffle(links)
    slots = marks + links

    def perturb(options):
        # A nonempty toggle guarantees a successor even on a constant ring.
        return _subset(options, rng.randrange(1, 1 << len(options)))

    for mask in range(1 << len(slots)):
        before = _subset(slots, mask)
        if family == 'exchange':
            occupied = [m for m in marks if m in before]
            free = [m for m in marks if m not in before]
            after = before ^ perturb(links)
            if occupied and free:
                after ^= {rng.choice(occupied), rng.choice(free)}
        elif family == 'rotation':
            present = before.intersection(marks)
            step = 1 + len(present) % (len(links) - 1)
            rotated = {links[(i + step) % len(links)]
                       for i, link in enumerate(links) if link in before}
            after = rotated | (present ^ perturb(marks))
        else:
            after = before ^ perturb(slots)
        yield before, after


def _training(family, rng):
    table = list(_table(4, family, rng))
    rng.shuffle(table)
    if family != 'null':
        # The planted count is constant across each transition. Preserving
        # the total number of occupied slots also preserves the other count.
        pilot = [pair for pair in table if len(pair[0]) == len(pair[1])][:8]
        if len(pilot) != 8:
            raise ValueError('insufficient misleading observations')
        table = pilot + [pair for pair in table if pair not in pilot]
    return [_transition(LABELS[:4], a, b) for a, b in table[:64]]


def _key(family, rng):
    table = list(_table(3, family, rng))
    rows = [_transition(LABELS[:3], a, b) for a, b in table]
    target = None
    if family != 'null':
        diagonal = family == 'exchange'
        width = 1 if diagonal else 2
        measurement = dict(arity=0, width=width,
                           predicate=['rel', ['var', 0], ['var', width - 1]])

        def count(state):
            # Each undirected link occupies just one slot in the table.
            return sum((x == y) == diagonal for x, y in state)

        target = dict(measurement=measurement,
                      values=[[count(a), count(b)] for a, b in table])
    return dict(family=family, rows=rows, target=target)


def generate() -> list[tuple[list[dict], dict]]:
    """Return (raw training batch, evaluator key) pairs for development only."""
    cases = []
    for family in ('exchange', 'rotation', 'null'):
        for _ in range(5):
            seed = SEED + len(cases)
            cases.append((_training(family, Random(2 * seed)),
                          _key(family, Random(2 * seed + 1))))
    return cases
