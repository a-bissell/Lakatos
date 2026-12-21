"""Typed, bounded data programs for integer coordinates and their inverses."""
import operator

from .coordinate_model import model_cost


OPS = dict(add=operator.add, sub=operator.sub, mul=operator.mul,
           quot=operator.floordiv, rem=operator.mod)


def _op(signature, semantics, rationale, example):
    return dict(type=signature, semantics=semantics, rationale=rationale, example=example,
                cost='one per node plus 1 + bit_length(abs(c)) per literal or index')


PRIMITIVES = {
    'x': _op('int -> int', 'Read the current input.', 'Expose the observed rank.', 'Time index.'),
    'lit': _op('() -> int', 'Read a bounded integer.', 'Share a scale.', 'Batch size.'),
    'tuple': _op('int... -> vector', 'Collect outputs in order.', 'Combine features.', 'RGB channels.'),
    'at': _op('vector -> int', 'Read a fixed component.', 'Select a feature.', 'Blue channel.'),
    'repeat': _op('(int -> int, int -> int) -> vector',
                  'Emit the second expression, then apply the first to both input and '
                  'upper bound until the bound reaches zero. Require strict progress.',
                  'Share a computation across resolutions.', 'Successive pooling levels.'),
    'fold': _op('((int, int) -> int, vector) -> int',
                'From zero, combine the accumulator and items in reverse order.',
                'Compose a summary.', 'Evaluate a polynomial from coefficients.'),
    'acc': _op('(int, int) -> int', 'Read the accumulator.', 'Carry state.', 'Running total.'),
    'item': _op('(int, int) -> int', 'Read the current item.', 'Inspect a sequence.', 'Sample.'),
    'pos': _op('(int, int) -> vector', 'Supplied low-first positional form padded to input width.',
               'Compare to a provided representation.', 'Clock subdivisions.'),
    'unpos': _op('(vector, int) -> int', 'Supplied positional inverse.',
                 'Check reconstruction.', 'Reassemble a timestamp.'),
}
for _name, _meaning in zip(OPS, ('Addition', 'Subtraction', 'Multiplication',
                                'Floor quotient', 'Remainder')):
    PRIMITIVES[_name] = _op('(int, int) -> int', _meaning,
                            'Compose integer features.', 'Measure intervals on a grid.')


def _bounded(x):
    if type(x) is not int or x.bit_length() > 128:
        raise ValueError('expected a bounded integer')
    return x


def _check(program, role, limits):
    """Check types, bound nesting before descent and price each occurrence."""
    nodes = constants = 0

    def literal(value, lo, hi):
        nonlocal constants
        if type(value) is not int or not lo <= value <= hi:
            raise ValueError('invalid literal or index')
        constants += 1 + abs(value).bit_length()

    def visit(p, context, depth):
        nonlocal nodes
        nodes += 1
        if (nodes > min(limits['cost'], 256) or depth > min(limits['depth'], 16)
                or type(p) is not list or not 1 <= len(p) <= 3 or type(p[0]) is not str):
            raise ValueError('ill-formed or oversized program')
        op = p[0]
        if context == 'encoder':
            if op == 'tuple' and len(p) > 1 or op == 'repeat' and len(p) == 3:
                for arg in p[1:]:
                    visit(arg, 'input', depth+1)
                return
            if op == 'pos' and len(p) == 2:
                return literal(p[1], 2, limits['max_literal'])
        elif context == 'decoder' and op == 'unpos' and len(p) == 2:
            return literal(p[1], 2, limits['max_literal'])
        elif context == 'decoder' and op == 'fold' and len(p) == 2:
            return visit(p[1], 'step', depth+1)
        elif context in ('decoder', 'input', 'step', 'projection'):
            if op == 'at' and context in ('projection', 'decoder') and len(p) == 2:
                return literal(p[1], 0, limits['max_iterations']-1)
            if op == 'lit' and len(p) == 2:
                return literal(p[1], 2, limits['max_literal'])
            if len(p) == 1 and ((op == 'x' and context == 'input') or
                                (context == 'step' and op in ('acc', 'item'))):
                return
            if op in OPS and len(p) == 3:
                for arg in p[1:]:
                    visit(arg, 'projection' if context == 'decoder' else context, depth+1)
                return
        raise ValueError('unexpected operation for ' + context)

    visit(program, role, 1)
    if nodes + constants > limits['cost']:
        raise ValueError('program cost')
    return nodes, constants


def _expr(p, xs):
    op = p[0]
    if op == 'lit':
        return p[1]
    if op == 'at':
        if p[1] >= len(xs):
            raise ValueError('missing coordinate')
        return xs[p[1]]
    if op in ('x', 'acc', 'item'):
        return xs[int(op == 'item')]
    a, b = _expr(p[1], xs), _expr(p[2], xs)
    if op in ('quot', 'rem') and not b:
        raise ValueError('zero divisor')
    return _bounded(OPS[op](a, b))


def prepare_encoder(program, limits):
    nodes, _ = _check(program, 'encoder', limits)
    op = program[0]

    def apply(x, n):
        if not 0 <= _bounded(x) < _bounded(n):
            raise ValueError('rank outside carrier')
        if op == 'tuple':
            if nodes > limits['steps']:
                raise ValueError('step budget')
            return tuple(_expr(p, (x,)) for p in program[1:])
        result, bound = [], n-1
        for i in range(limits['max_iterations']):
            if 2*nodes*(i+1) > limits['steps']:
                raise ValueError('step budget')
            if op == 'pos':
                x, item = divmod(x, program[1])
                next_bound = bound // program[1]
            else:
                item = _expr(program[2], (x,))
                x = _expr(program[1], (x,))
                next_bound = _expr(program[1], (bound,))
            result.append(item)
            if not 0 <= x <= next_bound or (bound and next_bound >= bound):
                raise ValueError('noncontracting update')
            if not next_bound:
                return tuple(result)
            bound = next_bound
        raise ValueError('iteration budget')

    return apply


def prepare_decoder(program, limits):
    nodes, _ = _check(program, 'decoder', limits)
    op = program[0]

    def apply(values):
        if (type(values) is not tuple or not 1 <= len(values) <= limits['max_iterations']
                or nodes * len(values) > limits['steps']):
            raise ValueError('invalid or oversized coordinates')
        for v in values:
            _bounded(v)
        if op not in ('fold', 'unpos'):
            return _expr(program, values)
        acc = 0
        for v in reversed(values):
            if op == 'fold':
                acc = _expr(program[1], (acc, v))
            else:
                if not 0 <= v < program[1]:
                    raise ValueError('noncanonical positional coordinate')
                acc = _bounded(program[1]*acc + v)
        return acc

    return apply


def encode(encoder, x: int, n: int, limits: dict) -> tuple[int, ...]:
    return prepare_encoder(encoder, limits)(x, n)


def decode(decoder, values: tuple[int, ...], limits: dict) -> int:
    return prepare_decoder(decoder, limits)(values)


def structural_cost(encoder, decoder, model, limits):
    enc, a = _check(encoder, 'encoder', limits)
    dec, b = (0, 0) if decoder is None else _check(decoder, 'decoder', limits)
    if enc + dec + a + b > limits['cost']:
        raise ValueError('combined representation cost')
    cost = model_cost(model)
    if any(abs(c['offset']) > limits['max_offset'] for c in model['clauses']):
        raise ValueError('offset budget')
    return dict(encoder=enc, decoder=dec, rule=cost['rule'], constants=a+b+cost['constants'])
