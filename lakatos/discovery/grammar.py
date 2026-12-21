"""A small first-order grammar of integer measurements, in exact node-cost layers.

Inputs are bound by position, never by a name suggested by a fixture. Every
production here is compositional. The interpreter accepts a larger language,
including map results that aren't immediately reduced.
"""
from itertools import product
from typing import Iterator, Optional, Tuple

from .language import Expr

Scope = Tuple[str, ...]


def _terms(scope: Scope) -> Iterator[Tuple[str, Expr]]:
    for index, sort in enumerate(scope):
        variable = Expr('var', index=index)
        yield sort, variable
        if sort == 'pair':
            for op in ('fst', 'snd'):
                yield 'atom', Expr(op, (variable,))


def _operands(scope: Scope, cost: int, counters: Optional[dict]):
    """The reference visits the Cartesian product. The index joins compatible
    sorts and complementary costs in exactly the same generation order.
    """
    terms = tuple(_terms(scope))
    if counters is None:
        for (s, x), (t, y) in product(terms, repeat=2):
            if s == t and x.cost + y.cost + 1 == cost:
                yield s, x, y
        return
    buckets, sizes = {}, {}
    for sort, term in terms:
        buckets.setdefault((sort, term.cost), []).append(term)
        sizes[sort] = sizes.get(sort, 0) + 1
    for sort, x in terms:
        compatible = buckets.get((sort, cost - x.cost - 1), ())
        counters['type_pruned'] += len(terms) - sizes[sort]
        counters['cost_pruned'] += sizes[sort] - len(compatible)
        for y in compatible:
            yield sort, x, y


def _predicates(scope: Scope, cost: int, counters: Optional[dict]) -> Iterator[Expr]:
    # Atomic comparisons of terms, or any binary conjunction. A comparison
    # needs at least three nodes. Keep both operand orders in this baseline.
    for sort, x, y in _operands(scope, cost, counters):
        yield Expr('eq', (x, y))
        if sort == 'atom':
            yield Expr('rel', (x, y))
    for left in range(3, cost - 3):
        for x in _predicates(scope, left, counters):
            for y in _predicates(scope, cost - left - 1, counters):
                yield Expr('and', (x, y))


def _collections(scope: Scope, cost: int, pairs: bool,
                 counters: Optional[dict]) -> Iterator[Tuple[str, Expr]]:
    for source, sort in (('items', 'atom'), ('pairs', 'pair')):
        if source == 'pairs' and not pairs:
            continue
        values = Expr(source)
        if cost == 1:
            yield sort, values
        elif cost >= 5:
            for pred in _predicates((sort,) + scope, cost - 2, counters):
                yield sort, Expr('filter', (values, pred))


def _integers(scope: Scope, cost: int, pairs: bool, counters: Optional[dict]) -> Iterator[Expr]:
    for _, values in _collections(scope, cost - 1, pairs, counters):
        yield Expr('count', (values,))
    # sum and map use two nodes, leaving a nonempty source and integer body.
    for size in range(1, cost - 3):
        for sort, values in _collections(scope, size, pairs, counters):
            for body in _integers((sort,) + scope, cost - size - 2, pairs, counters):
                yield Expr('sum', (Expr('map', (values, body)),))


def enumerate_integers(max_cost: int, pairs: bool, *,
                       counters: Optional[dict] = None) -> Iterator[Tuple[int, Expr]]:
    """Nullary, unary and binary measurements over a binary signature."""
    if type(max_cost) is not int or not 1 <= max_cost <= 16 or type(pairs) is not bool:
        raise ValueError('invalid search bounds')
    if counters is not None:
        counters.update(type_pruned=0, cost_pruned=0)
    for cost in range(1, max_cost + 1):
        for arity in range(3):
            for expr in _integers(('atom',) * arity, cost, pairs, counters):
                yield arity, expr


def uses_inputs(expr: Expr, arity: int) -> bool:
    """Require every external argument and every local binder to occur."""
    def indices(node: Expr) -> set:
        if node.op == 'var':
            return {node.index}
        if node.op in ('map', 'filter'):
            source, body = node.args
            local = indices(body)
            if 0 not in local:
                raise ValueError('unused binding')
            return indices(source) | {i - 1 for i in local if i}
        return set().union(*(indices(arg) for arg in node.args))

    try:
        return indices(expr) == set(range(arity))
    except ValueError:
        return False
