"""Learn short transition programs on variable-width integer tuples.

Each output slot reads a signed and translated input coordinate. A failed
bounds check can fall back to a second, total projection. All samples and
widths share the same program. Fit the additive constant as the mode of
target minus signed source, which minimizes the number of coordinate errors.
"""
from collections import Counter


_ANCHORS = ('current', 'first', 'last')
_MAX_OFFSET = 8
_MAX_WIDTH = 128
_MAX_BITS = 128
_MAX_CELLS = 262144

MODEL_REGISTRY = dict(
    type='tuple[int, ...] -> tuple[int, ...] of equal width',
    semantics='Read relative to current, first or last slot. Apply optional negation '
              'and shift. If the index is out of range, use the total fallback.',
    rationale='Share local rules and boundary behavior across sequence lengths.',
    example='Forecast simultaneous sensor readings from neighboring channels.',
    cost='One proxy unit per projection, nonzero index shift, negation, nonzero '
         'translation and fallback. Each nonzero integer literal also costs '
         '1 + bit_length(abs(value)) units.',
    fit='Modal residual per sign and projection. Minimize coordinate errors then '
        'description length. Count copy, all complete fitted programs and each '
        'guard pruned for empty support on either side.',
    bounds=dict(width=_MAX_WIDTH, bits=_MAX_BITS, cells=_MAX_CELLS,
                clauses=2, offset=_MAX_OFFSET),
)


def _check_values(values):
    if (type(values) is not tuple or not 1 <= len(values) <= _MAX_WIDTH or
            any(type(x) is not int or x.bit_length() > _MAX_BITS for x in values)):
        raise ValueError('expected a bounded nonempty tuple of integers')


def _clauses(model):
    if (type(model) is not dict or model.keys() != {'clauses'} or
            type(model['clauses']) is not list or not 1 <= len(model['clauses']) <= 2):
        raise ValueError('invalid coordinate program')
    clauses = model['clauses']
    for c in clauses:
        if (type(c) is not dict or c.keys() != {'anchor', 'offset', 'sign', 'bias'} or
                type(c['anchor']) is not str or c['anchor'] not in _ANCHORS or
                type(c['sign']) is not int or c['sign'] not in (-1, 1) or
                type(c['bias']) is not int or c['bias'].bit_length() > _MAX_BITS + 1 or
                type(c['offset']) is not int or abs(c['offset']) > _MAX_OFFSET or
                (c['anchor'] == 'first' and c['offset'] < 0) or
                (c['anchor'] == 'last' and c['offset'] > 0)):
            raise ValueError('invalid coordinate clause')
    if clauses[-1]['offset'] or (len(clauses) == 2 and not clauses[0]['offset']):
        raise ValueError('missing or unreachable fallback')
    return clauses


def model_cost(model: dict) -> dict:
    """Charge the same executable description for every observation."""
    clauses = _clauses(model)
    rule = len(clauses) - 1  # fallback operators
    constants = 0
    for c in clauses:
        rule += 1 + (c['sign'] == -1)
        for value in (c['offset'], c['bias']):
            if value:
                rule += 1
                constants += 1 + abs(value).bit_length()
    return dict(rule=rule, constants=constants)


def _index(anchor, i, width):
    if anchor == 'current':
        return i
    return 0 if anchor == 'first' else width - 1


def predict(model: dict, values: tuple[int, ...]) -> tuple[int, ...]:
    """Interpret a validated projection list without implicit index wrapping."""
    _check_values(values)
    clauses = _clauses(model)
    out = []
    for i in range(len(values)):
        for c in clauses:
            j = _index(c['anchor'], i, len(values)) + c['offset']
            if 0 <= j < len(values):
                out.append(c['sign'] * values[j] + c['bias'])
                break
    return tuple(out)


def _translations(samples, anchor, offset):
    for sign in (1, -1):
        counts = Counter(y - sign*x for x, y in samples)
        # Break equally frequent residuals by magnitude, then signed value.
        bias = min(counts, key=lambda b: (-counts[b], abs(b), b))
        yield len(samples) - counts[bias], dict(anchor=anchor, offset=offset,
                                                sign=sign, bias=bias)


def _total(cells):
    for anchor in _ANCHORS:
        samples = [(xs[_index(anchor, i, len(xs))], y) for xs, i, y in cells]
        yield from _translations(samples, anchor, 0)


def fit(pairs: list[tuple[tuple[int, ...], tuple[int, ...]]], max_offset: int = 2,
        *, charge=None) -> dict:
    """Search the complete one- and two-projection family at the given radius.

    The radius contributes at most four new guards per unit. Each viable
    guard combines two signs with six possible total fallbacks. This bounds
    the number of candidates by 7 + 48 * max_offset including raw copy.
    """
    if (type(max_offset) is not int or not 0 <= max_offset <= _MAX_OFFSET or
            type(pairs) is not list or not 1 <= len(pairs) <= _MAX_CELLS):
        raise ValueError('invalid projection search bounds or sample')
    cells = []
    for pair in pairs:
        if type(pair) is not tuple or len(pair) != 2:
            raise ValueError('expected pairs of tuples')
        xs, ys = pair
        _check_values(xs)
        _check_values(ys)
        if len(xs) != len(ys) or len(cells) + len(xs) > _MAX_CELLS:
            raise ValueError('unaligned tuples or sample too large')
        cells.extend((xs, i, y) for i, y in enumerate(ys))

    trials = []

    def consider(errors, *clauses):
        if charge is not None:
            charge()
        model = dict(clauses=list(clauses))
        trials.append((errors, sum(model_cost(model).values()), model))

    consider(sum(xs[i] != y for xs, i, y in cells),
             dict(anchor='current', offset=0, sign=1, bias=0))
    for errors, clause in _total(cells):
        consider(errors, clause)

    pruned = 0
    for distance in range(1, max_offset + 1):
        for anchor, offset in (('current', -distance), ('current', distance),
                               ('first', distance), ('last', -distance)):
            samples, tail = [], []
            for xs, i, y in cells:
                index = _index(anchor, i, len(xs)) + offset
                if 0 <= index < len(xs):
                    samples.append((xs[index], y))
                else:
                    tail.append((xs, i, y))
            if not samples or not tail:
                if charge is not None:
                    charge()
                pruned += 1
                continue
            fallbacks = list(_total(tail))
            for errors, clause in _translations(samples, anchor, offset):
                for misses, fallback in fallbacks:
                    consider(errors + misses, clause, fallback)

    # Preserve the copy control and best competitor of each description size.
    copy = trials[0][2]
    trials.sort(key=lambda trial: trial[:2])
    best = trials[0][2]
    alternatives = [] if best == copy else [copy]
    for count in (1, 2):
        other = next((m for _, _, m in trials if len(m['clauses']) == count
                      and m != best and m not in alternatives), None)
        if other is not None:
            alternatives.append(other)
    return dict(model=best, candidates=len(trials) + pruned, alternatives=alternatives)
