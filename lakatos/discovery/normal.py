"""Exact keys for total first-order measurements, independent of observations."""
from typing import Tuple

from .language import Expr, validate


def normal_key(expr: Expr, arity: int) -> Tuple[int, Expr]:
    """The language already alpha-normalizes at construction via de Bruijn
    indices. Never permute external slots or move an operand across a binder.
    Equality is symmetric. Conjunction of total pure predicates commutes.
    Ordered relation membership and pair projections remain directional.
    """
    validate(expr, arity, max_cost=256, max_depth=32)

    def visit(node):
        if not node.args:
            return node
        args = tuple(map(visit, node.args))
        if node.op in ('and', 'eq'):
            args = tuple(sorted(args, key=Expr.dumps))
        return Expr(node.op, args)

    return arity, visit(expr)


def fuel_bound(expr: Expr, items: int) -> int:
    """Worst-case node and addition charges for either order of a conjunction.

    A cache hit must never hide exhaustion in a differently ordered program.
    Use full input lengths even for filtered sources and both branches of and.
    """
    def bound(node):
        if node.op == 'items':
            return 1, items
        if node.op == 'pairs':
            return 1, items * (items - 1) // 2
        if node.op in ('filter', 'map'):
            source, length = bound(node.args[0])
            body, _ = bound(node.args[1])
            return 1 + source + length * body, length
        if node.op == 'sum':
            source, length = bound(node.args[0])
            return 1 + source + length, 0
        return 1 + sum(bound(a)[0] for a in node.args), 0

    return bound(expr)[0]
