"""A finite, first-order expression language. No host code in programs.

Free arguments are atoms, in caller order. The body (second child) of
filter/map sees the current element at index zero and enclosing variables
one slot further away. Collections are immutable bags, materialized in
source order. Pair orientation follows that order, so predicates on pair
projections need not be permutation-invariant for asymmetric relations.
"""
from dataclasses import dataclass, field
from itertools import combinations
import json
from typing import Callable, Optional


def _primitive(signature, semantics, rationale, example):
    return dict(type=signature, cost=1, semantics=semantics,
                rationale=rationale, example=example)


# A and B range over scalar sorts. Every node costs one, including references.
PRIMITIVES = {
    'items': _primitive('() -> bag[atom]', 'Enumerate the supplied carrier.',
                        'Provides the domain of iteration.', 'All products in a catalog.'),
    'pairs': _primitive('() -> bag[pair]', 'One representative per distinct unordered pair.',
                        'Compare two elements once.', 'Every pair of samples in a trial.'),
    'var': _primitive('index -> A', 'Read a lexically scoped slot.',
                      'Refer to inputs or bound elements.', 'Current sensor reading ID.'),
    'fst': _primitive('pair -> atom', 'Project the first member.',
                      'Access components.', 'Earlier entry of two catalog items.'),
    'snd': _primitive('pair -> atom', 'Project the second member.',
                      'Access components.', 'Later entry of two catalog items.'),
    'rel': _primitive('(atom, atom) -> bool', 'Test ordered membership in the raw relation.',
                      'Inspect supplied structure.', 'One task precedes another.'),
    'eq': _primitive('(A, A) -> bool', 'Test equality within one scalar sort.',
                     'Compare without ordering labels.', 'Two records refer to one author.'),
    'and': _primitive('(bool, bool) -> bool', 'Both predicates must hold.',
                      'Combine constraints.', 'A part fits two assemblies.'),
    'filter': _primitive('(bag[A], A -> bool) -> bag[A]', 'Keep each passing occurrence.',
                         'Restrict a collection.', 'Select compatible instruments.'),
    'map': _primitive('(bag[A], A -> B) -> bag[B]', 'Transform every occurrence.',
                      'Measure each element.', 'List shipment sizes per destination.'),
    'count': _primitive('bag[A] -> int', 'Return the number of occurrences, zero if empty.',
                        'Measure cardinality.', 'Count available components.'),
    'sum': _primitive('bag[int] -> int', 'Add occurrences, zero if empty.',
                      'Aggregate measurements.', 'Total shipments across destinations.'),
}


class LimitError(RuntimeError):
    """Interpreter couldn't finish within its work allowance."""


_MAX_ITEMS = 128
_MAX_NODES = 256
_MAX_DEPTH = 32


@dataclass(frozen=True)
class Relation:
    """One finite carrier with opaque labels and an arbitrary binary relation."""

    items: tuple[str, ...]
    relation: frozenset[tuple[str, str]]
    pairs: tuple[tuple[str, str], ...] = field(init=False, repr=False)
    _atoms: frozenset[str] = field(init=False, repr=False)

    def __post_init__(self):
        if (type(self.items) is not tuple or len(self.items) > _MAX_ITEMS or
                any(type(x) is not str or not 0 < len(x) <= 128 for x in self.items)):
            raise ValueError('invalid carrier')
        atoms = frozenset(self.items)
        if len(atoms) != len(self.items):
            raise ValueError('duplicate atom')
        if (type(self.relation) is not frozenset or len(self.relation) > len(atoms)**2 or
                any(type(p) is not tuple or len(p) != 2 or
                    any(type(x) is not str or x not in atoms for x in p)
                    for p in self.relation)):
            raise ValueError('invalid relation')
        object.__setattr__(self, '_atoms', atoms)
        object.__setattr__(self, 'pairs', tuple(combinations(self.items, 2)))

    @classmethod
    def from_data(cls, data: dict) -> 'Relation':
        if type(data) is not dict or data.keys() != {'items', 'relation'}:
            raise ValueError('expected only items and relation')
        items, rows = data['items'], data['relation']
        if (type(items) is not list or len(items) > _MAX_ITEMS or
                type(rows) is not list or len(rows) > len(items)**2 or
                any(type(p) is not list or len(p) != 2 or
                    any(type(x) is not str or len(x) > 128 for x in p) for p in rows)):
            raise ValueError('invalid relation encoding')
        relation = frozenset((a, b) for a, b in rows)
        if len(relation) != len(rows):
            raise ValueError('duplicate relation entry')
        return cls(tuple(items), relation)


@dataclass(frozen=True)
class Expr:
    op: str
    args: tuple['Expr', ...] = ()
    index: Optional[int] = None
    cost: int = field(init=False, compare=False, repr=False)
    depth: int = field(init=False, compare=False, repr=False)

    def __post_init__(self):
        if (type(self.op) is not str or self.op not in PRIMITIVES or
                type(self.args) is not tuple or len(self.args) > 2 or
                any(type(a) is not Expr for a in self.args)):
            raise ValueError('invalid expression')
        if self.op == 'var':
            if self.args or type(self.index) is not int or self.index < 0:
                raise ValueError('invalid variable')
        elif self.index is not None:
            raise ValueError('only variables have indices')
        cost = 1 + sum(a.cost for a in self.args)
        depth = 1 + max((a.depth for a in self.args), default=0)
        if cost > _MAX_NODES or depth > _MAX_DEPTH:
            raise ValueError('oversized expression')
        object.__setattr__(self, 'cost', cost)
        object.__setattr__(self, 'depth', depth)

    def data(self) -> list:
        if self.op == 'var':
            return [self.op, self.index]
        return [self.op, *(a.data() for a in self.args)]

    def dumps(self) -> str:
        return json.dumps(self.data(), separators=(',', ':'))


def validate(e: Expr, arity: int, max_cost: int = 64, max_depth: int = 16) -> str:
    """Check the entire tree, including unreachable bodies, and return its sort."""
    if (type(e) is not Expr or type(arity) is not int or not 0 <= arity <= _MAX_NODES or
            type(max_cost) is not int or type(max_depth) is not int or
            e.cost > max_cost or e.depth > max_depth):
        raise ValueError('invalid arity or AST outside bounds')

    def infer(node, env):
        op, args = node.op, node.args
        if op == 'var':
            if node.index >= len(env):
                raise ValueError('unbound variable')
            return env[node.index]
        if op in ('items', 'pairs') and not args:
            return 'bag[atom]' if op == 'items' else 'bag[pair]'
        if not args:
            raise ValueError('missing operand')
        left = infer(args[0], env)
        if len(args) == 1:
            if op in ('fst', 'snd') and left == 'pair':
                return 'atom'
            if ((op == 'count' and left.startswith('bag[')) or
                    (op == 'sum' and left == 'bag[int]')):
                return 'int'
        elif op in ('map', 'filter') and left.startswith('bag['):
            body = infer(args[1], (left[4:-1],) + env)
            if op == 'filter' and body == 'bool':
                return left
            if op == 'map' and not body.startswith('bag['):
                return f'bag[{body}]'
        elif op in ('eq', 'rel', 'and') and infer(args[1], env) == left:
            if ((op == 'eq' and not left.startswith('bag[')) or
                    (op == 'rel' and left == 'atom') or (op == 'and' and left == 'bool')):
                return 'bool'
        raise ValueError(f'invalid operands for {op}')

    return infer(e, ('atom',) * arity)


def parse(text: str, arity: int, max_cost: int = 64, max_depth: int = 16) -> Expr:
    """Decode only nested JSON arrays. Variable indices are the only literals."""
    # No valid operator contains "[" or "{". Cap the JSON decoder's own
    # nesting before invoking it, independently of Python's recursion limit.
    if (type(text) is not str or len(text) > 32768 or
            text.count('[') > _MAX_NODES or '{' in text):
        raise ValueError('invalid program text')

    def decode(data, depth):
        if type(data) is not list or not 1 <= len(data) <= 3 or depth > _MAX_DEPTH:
            raise ValueError('invalid AST encoding')
        if data[0] == 'var' and len(data) == 2:
            return Expr('var', index=data[1])
        return Expr(data[0], tuple(decode(a, depth + 1) for a in data[1:]))

    try:
        result = decode(json.loads(text), 1)
    except RecursionError as exc:
        raise ValueError('excessive nesting') from exc
    validate(result, arity, max_cost, max_depth)
    return result


def substitute(e: Expr, index: int, replacement: Expr) -> Expr:
    """Replace a free slot without removing it. Validate in the resulting scope."""
    if type(e) is not Expr or type(replacement) is not Expr or type(index) is not int or index < 0:
        raise ValueError('invalid substitution')

    def walk(node, bound, shift=None):
        if node.op == 'var':
            if shift is not None and node.index >= bound:
                return Expr('var', index=node.index + shift)
            if shift is None and node.index == index + bound:
                return walk(replacement, 0, bound)
            return node
        binder = node.op in ('filter', 'map')
        args = tuple(walk(a, bound + int(binder and i == 1), shift)
                     for i, a in enumerate(node.args))
        return Expr(node.op, args)

    return walk(e, 0)


def prepare(e: Expr, arity: int, max_cost: int = 64, max_depth: int = 16,
            max_steps: int = 100000, *, _unary_site: Optional[Expr] = None) -> Callable:
    """Validate once. Each invocation gets fresh fuel for nodes and sum terms."""
    validate(e, arity, max_cost, max_depth)
    if type(max_steps) is not int or max_steps < 1:
        raise ValueError('invalid step budget')
    if _unary_site is not None:
        # The macro compiler marks one verified subtree by object identity.
        # A fresh root prevents recursion. All calls share the caller's fuel.
        validate(_unary_site, 1, max_cost, max_depth)
        definition = Expr(_unary_site.op, _unary_site.args, _unary_site.index)

    def apply(universe: Relation, arguments: tuple = ()):
        if (type(universe) is not Relation or type(arguments) is not tuple or
                len(arguments) != arity or
                any(type(x) is not str or x not in universe._atoms for x in arguments)):
            raise ValueError('invalid universe or arguments')
        steps = max_steps

        def run(node, env):
            nonlocal steps
            steps -= 1
            if steps < 0:
                raise LimitError('interpreter step limit')
            if node is _unary_site:
                if not env or type(env[0]) is not str:
                    raise ValueError('invalid unary argument')
                # One call reference and one variable read, then the body.
                steps -= 1
                return run(definition, (env[0],))
            op, args = node.op, node.args
            if op == 'var':
                return env[node.index]
            if op == 'items':
                return universe.items
            if op == 'pairs':
                return universe.pairs
            left = run(args[0], env)
            if op == 'rel':
                return (left, run(args[1], env)) in universe.relation
            if op == 'eq':
                return left == run(args[1], env)
            if op == 'and':
                return left and run(args[1], env)
            if op == 'filter':
                return tuple(x for x in left if run(args[1], (x,) + env))
            if op == 'map':
                return tuple(run(args[1], (x,) + env) for x in left)
            if op == 'count':
                return len(left)
            if op == 'sum':
                steps -= len(left)
                if steps < 0:
                    raise LimitError('interpreter step limit')
                return sum(left)
            if op == 'fst':
                return left[0]
            if op == 'snd':
                return left[1]
            raise ValueError('unknown operation')

        return run(e, arguments)

    return apply


def evaluate(e: Expr, universe: Relation, arguments: tuple = (), *,
             max_steps: int = 100000):
    if type(arguments) is not tuple:
        raise ValueError('expected argument tuple')
    return prepare(e, len(arguments), max_steps=max_steps)(universe, arguments)
