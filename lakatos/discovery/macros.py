"""Factor measured unary expressions out of closed generated programs.

Keep the nearest closed binding context and the whole enclosing expression.
Both references invoke the same call-free definition on local slot zero.
Every reference and argument costs a node. Charge the definition once.
"""
import json
from typing import Optional

from .grammar import uses_inputs
from .language import Expr, Relation, parse, prepare, validate


def _read(data, arity, cost, depth):
    return parse(json.dumps(data, separators=(',', ':')), arity, cost, depth)


def _sites(root):
    """Yield replaceable subtrees beneath a closed atom binder, with paths.

    A variable in slot zero of a measured unary body refers to the nearest
    binding. Entering another body always changes that binding. Only a closed
    enclosing program can be replayed independently as the first consumer.
    """
    def walk(node, path, binder):
        if binder:
            yield node, binder, path
        for i, child in enumerate(node.args):
            owner = binder
            if i == 1 and node.op in ('map', 'filter'):
                owner = None
                try:
                    if path and validate(node.args[0], 0) == 'bag[atom]':
                        validate(node, 0)
                        owner = path
                except ValueError:
                    pass  # An outer binding is needed, so it is not closed.
            yield from walk(child, path + (i,), owner)

    yield from walk(root, (), None)


def _at(expr, path):
    for i in path:
        expr = expr.args[i]
    return expr


def _record(source_id, body, consumer_id, consumer):
    if (type(source_id) is not int or type(consumer_id) is not int
            or min(source_id, consumer_id) < 0 or source_id == consumer_id):
        raise ValueError('invalid macro provenance')
    if (validate(body, 1) != 'int' or not uses_inputs(body, 1)
            or validate(consumer, 0) != 'int'):
        raise ValueError('incompatible measurement')
    site = next(((owner, path) for node, owner, path in _sites(consumer) if node == body), None)
    if not site:
        raise ValueError('no closed binding context for measurement')
    owner, path = site
    programs = []
    for prefix in (owner, ()):
        context = _at(consumer, prefix)
        compact = context.data()
        # JSON child indices start at 1 because slot 0 stores the operator.
        parent = compact
        for i in path[len(prefix):-1]:
            parent = parent[i + 1]
        parent[path[-1] + 1] = ['call', source_id, ['var', 0]]
        programs.append(dict(arity=0, type=validate(context, 0), program=compact,
                             site=list(path[len(prefix):]), expanded=context.data(),
                             cost=context.cost - body.cost + 2, expanded_cost=context.cost))
    return dict(source_id=source_id, definition=body.data(), definition_cost=body.cost,
                provenance=dict(origin='runtime search', parents=[source_id, consumer_id],
                                dependencies=[], scope='training observations only'),
                programs=programs, total_cost=body.cost + sum(p['cost'] for p in programs),
                expanded_total_cost=sum(p['expanded_cost'] for p in programs))


def promote(concepts: list, max_cost: int, max_depth: int) -> Optional[dict]:
    """Select by definition cost, consumer cost, then structural serialization."""
    measured, consumers = {}, []
    for row in concepts:
        arity = row['arity']
        if arity == 1 and len(set(row['values'])) > 1:
            body = _read(row['ast'], arity, max_cost, max_depth)
            if validate(body, 1) == 'int' and uses_inputs(body, 1):
                measured[body] = row['id']
        elif arity == 0:
            consumers.append((row['id'], _read(row['ast'], arity, max_cost, max_depth)))
    choices = ((body, cid, expr) for cid, expr in consumers
               for body, _, _ in _sites(expr) if body in measured)
    best = min(choices, default=None, key=lambda x: (x[0].cost, x[2].cost,
                                                   x[0].dumps(), x[2].dumps()))
    if best is None:
        return None
    body, cid, consumer = best
    return _record(measured[body], body, cid, consumer)


def _expand(record, index, body, max_cost, max_depth):
    row = record['programs'][index]
    path = row['site']
    if not isinstance(path, list) or not 0 < len(path) < max_depth:
        raise ValueError('invalid call path')
    compact = json.loads(json.dumps(row['program']))
    parent = compact
    for i in path[:-1]:
        parent = parent[i + 1]
    if parent[path[-1] + 1] != ['call', record['source_id'], ['var', 0]]:
        raise ValueError('invalid macro call')
    parent[path[-1] + 1] = body.data()
    return _read(compact, 0, max_cost, max_depth)


def _checked(record, max_cost, max_depth):
    """No definition can contain calls. Reconstruct the entire provenance DAG."""
    try:
        body = _read(record['definition'], 1, max_cost, max_depth)
        scalar = _expand(record, 1, body, max_cost, max_depth)
        expected = _record(record['source_id'], body, record['provenance']['parents'][1], scalar)
        if json.dumps(record, sort_keys=True) != json.dumps(expected, sort_keys=True):
            raise ValueError('inconsistent macro record')
    except (TypeError, IndexError, KeyError, RecursionError) as exc:
        raise ValueError('malformed macro record') from exc
    return body, scalar


def expand_program(record: dict, index: int, max_cost: int = 64, max_depth: int = 16) -> Expr:
    """Inline the sole permitted call, M(slot 0), in one of the two programs."""
    if type(index) is not int or index not in (0, 1):
        raise ValueError('invalid macro program')
    body, _ = _checked(record, max_cost, max_depth)
    return _expand(record, index, body, max_cost, max_depth)


def _runner(record, index, max_cost, max_depth, max_steps):
    expanded = expand_program(record, index, max_cost, max_depth)
    site = _at(expanded, record['programs'][index]['site'])
    inline = prepare(expanded, 0, max_cost, max_depth, max_steps)
    compact = prepare(expanded, 0, max_cost, max_depth, max_steps, _unary_site=site)

    def run(state):
        result = compact(state)
        if result != inline(state):
            raise ValueError('macro disagrees with expansion')
        return result

    return run


def execute_program(record: dict, index: int, state: Relation, max_cost: int = 64,
                    max_depth: int = 16, max_steps: int = 100_000):
    """Execute the lifted calls and cross-check the full expansion."""
    return _runner(record, index, max_cost, max_depth, max_steps)(state)


def verify_promotion(record: dict, concepts: list, states: list, max_cost: int,
                     max_depth: int, max_steps: int) -> int:
    """Authenticate both parents against the frozen concepts and replay all uses."""
    body, scalar = _checked(record, max_cost, max_depth)
    for cid, arity, expr in zip(record['provenance']['parents'], (1, 0), (body, scalar)):
        rows = [r for r in concepts if type(r['id']) is int and r['id'] == cid]
        if (len(rows) != 1 or type(rows[0]['arity']) is not int or rows[0]['arity'] != arity
                or _read(rows[0]['ast'], arity, max_cost, max_depth) != expr):
            raise ValueError('missing or inconsistent macro parent')
        if arity and 'values' in rows[0] and len(set(rows[0]['values'])) < 2:
            raise ValueError('constant measurement')
    runners = [_runner(record, i, max_cost, max_depth, max_steps) for i in range(2)]
    checks = 0
    for state in states:
        for run in runners:
            run(state)
            checks += 1
    if not checks:
        raise ValueError('no macro replay cases')
    return checks
