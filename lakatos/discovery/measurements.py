"""Bounded counts over combinations of atoms in carrier order.

Slots 0 through width - 1 bind a combination. A unary measurement appends
one external atom, which can also occur in the combination. The predicate
is a program in the ordinary expression language.
"""
from dataclasses import dataclass
from itertools import combinations, product
from math import comb
from typing import Callable, Iterator, Optional

from .language import Expr, LimitError, Relation, prepare, validate


COMBINATIONS = dict(
    type='(carrier, width, (atom^width -> bool)) -> bag[atom^width]',
    cost='1 + width',
    semantics='Bind each distinct subset once in carrier order and keep passing tuples.',
    rationale='Measure co-occurrence without counting permutations of a selection.',
    example='Select groups of samples that satisfy a compatibility condition.',
)


def _bounds(max_cost, max_depth):
    if (type(max_cost) is not int or not 1 <= max_cost <= 16 or
            type(max_depth) is not int or not 1 <= max_depth <= 16):
        raise ValueError('invalid measurement bounds')


def _tests(node):
    if node.op == 'and':
        for child in node.args:
            yield from _tests(child)
    elif node.op == 'rel' and all(arg.op == 'var' for arg in node.args):
        yield tuple(arg.index for arg in node.args)
    else:
        raise ValueError('expected a conjunction of relation tests')


@dataclass(frozen=True)
class Measurement:
    arity: int
    width: int
    predicate: Optional[Expr]

    def __post_init__(self):
        if (type(self.arity) is not int or self.arity not in (0, 1) or
                type(self.width) is not int or self.width < 1):
            raise ValueError('invalid measurement signature')
        if self.predicate is None:
            # count(items) is the only unrestricted baseline. Other widths
            # would just give functions of that same carrier cardinality.
            if self.arity or self.width != 1:
                raise ValueError('invalid unrestricted count')
            return
        slots = self.width + self.arity
        validate(self.predicate, slots, max_cost=16 - 2 - self.width, max_depth=14)
        tests = tuple(_tests(self.predicate))
        if len(set(tests)) != len(tests):
            raise ValueError('repeated relation test')
        if {i for test in tests for i in test} != set(range(slots)):
            raise ValueError('unused slot')

    @property
    def cost(self) -> int:
        # count + restricted combinations (including slots) + predicate.
        return 2 if self.predicate is None else 2 + self.width + self.predicate.cost

    @property
    def depth(self) -> int:
        return 2 if self.predicate is None else 2 + self.predicate.depth

    def data(self) -> dict:
        return dict(arity=self.arity, width=self.width,
                    predicate=None if self.predicate is None else self.predicate.data())


def parse_measurement(data: dict, max_cost: int = 16, max_depth: int = 8) -> Measurement:
    """Rebuild the bounded AST directly from JSON data, checking every slot."""
    _bounds(max_cost, max_depth)
    if type(data) is not dict or data.keys() != {'arity', 'width', 'predicate'}:
        raise ValueError('invalid measurement fields')
    remaining = max_cost - 2

    def decode(node, depth):
        nonlocal remaining
        remaining -= 1
        if (remaining < 0 or depth > max_depth or type(node) is not list or
                len(node) not in (2, 3) or type(node[0]) is not str):
            raise ValueError('invalid or oversized predicate')
        if len(node) == 2 and node[0] == 'var':
            return Expr('var', index=node[1])
        if len(node) == 3 and node[0] in ('rel', 'and'):
            return Expr(node[0], tuple(decode(arg, depth + 1) for arg in node[1:]))
        raise ValueError('invalid predicate node')

    raw = data['predicate']
    m = Measurement(data['arity'], data['width'], None if raw is None else decode(raw, 3))
    if m.cost > max_cost or m.depth > max_depth:
        raise ValueError('measurement exceeds limits')
    return m


def enumerate_measurements(max_cost: int = 16, max_depth: int = 8) -> Iterator[Measurement]:
    """One left fold per set of distinct tests, in increasing cost layers.

    Each relation test costs three nodes. Joining k tests uses k-1 more,
    so the full cost is 1 + width + 4*k. At most 2*k slots can be used.
    """
    _bounds(max_cost, max_depth)
    if min(max_cost, max_depth) >= 2:
        yield Measurement(0, 1, None)
    for cost in range(6, max_cost + 1):
        for count in range(1, (cost - 2) // 4 + 1):
            width = cost - 1 - 4 * count
            if count + 3 > max_depth:
                continue
            for arity in (0, 1):
                slots = width + arity
                if slots > 2 * count:
                    continue
                variables = tuple(Expr('var', index=i) for i in range(slots))
                for tests in combinations(product(variables, repeat=2), count):
                    if len({arg for pair in tests for arg in pair}) != slots:
                        continue
                    predicate = Expr('rel', tests[0])
                    for pair in tests[1:]:
                        predicate = Expr('and', (predicate, Expr('rel', pair)))
                    yield Measurement(arity, width, predicate)


def prepare_measurement(m: Measurement, max_steps: int = 100000) -> Callable:
    """Reserve worst-case work for the whole output, including all free atoms.

    Charge two collection/count nodes per output, plus every local binding
    and predicate node per combination, even when conjunction short-circuits.
    """
    if type(m) is not Measurement or type(max_steps) is not int or max_steps < 1:
        raise ValueError('invalid measurement or step budget')
    test = None if m.predicate is None else prepare(
        m.predicate, m.width + m.arity, max_steps=max_steps)

    def apply(state: Relation) -> tuple[int, ...]:
        if type(state) is not Relation:
            raise ValueError('expected a relation')
        size = len(state.items)
        attempts = 0 if test is None else comb(size, m.width)
        work = (size if m.arity else 1) * (2 + attempts * (m.cost - 2))
        if work > max_steps:
            raise LimitError('measurement step limit')
        if test is None:
            return (size,)
        return tuple(sum(test(state, group + free)
                         for group in combinations(state.items, m.width))
                     for free in product(state.items, repeat=m.arity))

    return apply
