"""Small exact searches over integer observations indexed by two coordinates."""
from itertools import product
from math import comb, perm
from operator import add, sub, mul

from .fitter import FeatureBasis, exact_fit

BASIS = FeatureBasis(('N',), lambda n: {'N': n})
OPS = {'+': add, '-': sub, '*': mul, 'min': min, 'max': max, '**': pow,
       'choose': comb, 'falling': perm}


def stencil(data):
    """Fit a polynomial boundary and sparse linear local relations."""
    ns = sorted({n for n, _ in data})
    low = min(k for _, k in data)
    coeffs = exact_fit(BASIS, ns, [data[n, low] for n in ns])
    if coeffs is None:
        raise ValueError('No exact boundary polynomial')
    cells = sorted((n, k) for n, k in data if n > ns[0] and k > low)
    if not cells:
        raise ValueError('No interior cells')
    table = dict(data)
    offsets = []
    for i, j in product(range(3), repeat=2):
        if (i or j) and all(k-j > n-i or (n-i, k-j) in data for n, k in cells):
            offsets.append((i, j))
    rows = [[1] + [table.get((n-i, k-j), 0) for i,j in offsets] for n,k in cells]
    matches = []
    for weights in product(range(-2, 3), repeat=len(offsets)+1):
        if all(sum(a*b for a,b in zip(weights, row)) == data[key]
               for row, key in zip(rows, cells)):
            matches.append(weights)
    size = min((sum(x != 0 for x in w) for w in matches), default=None)
    return dict(boundary=list(map(str, coeffs)), first_column=low, first_row=ns[0],
                seed=[data[ns[0], k] for k in range(low, ns[0]+1)],
                offsets=offsets, interior=cells, total_matches=len(matches),
                shortest=[w for w in matches if sum(x != 0 for x in w) == size])


def apply(op, a, b):
    if op in ('choose', 'falling') and min(a, b) < 0:
        raise ValueError('Undefined combinatorial argument')
    if op == '**' and b < 0:
        raise ValueError('Non-integer power outside grammar')
    return OPS[op](a, b)


def evaluate(expr, n, k):
    if isinstance(expr, int):
        return expr
    if isinstance(expr, str):
        return {'N': n, 'k': k}[expr]
    op, a, b = expr
    return apply(op, evaluate(a, n, k), evaluate(b, n, k))


def expressions(data, operations):
    """Enumerate depth-two trees, testing the root against data incrementally."""
    cells = sorted(data)
    leaves = ['N', 'k', *range(max(n for n, _ in cells)+1)]
    base = [(x, [evaluate(x, *cell) for cell in cells]) for x in leaves]
    target = [data[cell] for cell in cells]
    layers = [base, []]
    counts, hits = [], []
    for size in range(4):
        tested = 0
        if not size:
            tested = len(base)
            hits = [x for x, vals in base if vals == target]
        else:
            for left, right in product(range(2), repeat=2):
                if left + right + 1 != size:
                    continue
                for op in operations:
                    for (x, xs), (y, ys) in product(layers[left], layers[right]):
                        if op in ('+', '*', 'min', 'max') and repr(x) > repr(y):
                            continue
                        tested += 1
                        try:
                            if size == 1:
                                vals = [apply(op, a, b) for a,b in zip(xs, ys)]
                                layers[1].append(((op, x, y), vals))
                                match = vals == target
                            else:
                                # Avoid materializing large rejected powers.
                                match = all(same_value(op, a, b, z)
                                            for a,b,z in zip(xs, ys, target))
                        except ValueError:
                            continue
                        if match:
                            hits.append((op, x, y))
        counts.append(tested)
        if hits:
            break
    return dict(tested=counts, shortest=hits)


def same_value(op, a, b, z):
    # Exact rejections for nonnegative targets, before expensive arithmetic.
    if op == '**' and abs(a) >= 2 and b >= abs(z).bit_length():
        return False
    if op in ('choose', 'falling'):
        if min(a,b) < 0:
            raise ValueError('Undefined combinatorial argument')
        if b > a:
            return z == 0
        if (op == 'falling' and b > 0 or 0 < b < a) and a > z:
            return False
    return apply(op, a, b) == z
