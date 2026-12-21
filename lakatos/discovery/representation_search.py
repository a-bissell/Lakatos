"""Fit shared representation programs from opaque ordered pairs of sequences."""
from itertools import combinations
import json
import sys

from .coordinate_model import MODEL_REGISTRY, fit, predict
from .representations import (OPS, PRIMITIVES, prepare_decoder, prepare_encoder,
                              structural_cost)


REGISTRY = dict(
    primitives=PRIMITIVES, transition=MODEL_REGISTRY,
    grammar='Integer operations on input and each literal from 2 to max_literal. '
            'Try singletons, unordered pairs and ordered update/emission products. '
            'Search inverses with up to two binary arithmetic operations.',
    objective='Minimize total proxy units over all observed positions. '
              'Lossy singletons predict the entire next coordinate tuple only.',
    cost='Sum encoder, decoder, rule and constants. Charge one per exception plus '
         '1 + bit_length(abs(error)) per residual (absolute target on invalid output).',
    question='First simultaneous return under a strictly cheaper, exact composed transition.',
    ablations='Filter independent program fits before selection. no_division disables explicit '
              'quot and rem. no_supplied disables positional primitives. neither disables both.')


def _observations(rows, limit):
    """Forget token identities and enumeration order. Keep within-sequence order."""
    if type(rows) is not list or not rows:
        raise ValueError('empty input')
    observed, used = [], 0
    for row in rows:
        if type(row) is not dict or row.keys() != {'before', 'after'}:
            raise ValueError('unexpected input fields')
        before, after = row['before'], row['after']
        if (type(before) is not list or type(after) is not list or not before or
                len(before) != len(after) or len(before) + used > limit):
            raise ValueError('queries or length')
        if any(type(x) is not str or not 0 < len(x) <= 128 for x in before + after):
            raise ValueError('invalid token')
        dest = {x: i for i, x in enumerate(after)}
        if len(set(before)) != len(after) or set(before) != dest.keys():
            raise ValueError('requires a permutation of distinct tokens')
        observed.append(tuple(dest[x] for x in before))
        used += len(before)
    return sorted(observed, key=lambda r: (len(r), r))


def _binary(a, b):
    # One ordering for commutative operations, both for the others.
    yield ['add', a, b]
    yield ['mul', a, b]
    yield ['sub', a, b]
    yield ['sub', b, a]


def _combine(a, b, literals):
    """Every binary tree over two different input leaves and up to one literal."""
    yield from _binary(a, b)
    for c in literals:
        leaves = [a, b, ['lit', c]]
        for i in range(len(leaves)):
            for inner in _binary(*(leaves[:i] + leaves[i+1:])):
                yield from _binary(inner, leaves[i])


def _catalog(literals, spend):
    def single():
        yield ['at', 0]
        for c in literals:
            yield from _binary(['at', 0], ['lit', c])

    def collect(programs):
        result = []
        for program in programs:
            spend()
            result.append(program)
        return result

    return dict(single=collect(single()),
                pair=collect(_combine(['at', 0], ['at', 1], literals)),
                repeat=collect(['fold', e] for e in _combine(['acc'], ['item'], literals)))


def _encoders(literals, supplied=True, division=True):
    yield 'identity', ['tuple', ['x']], 'single'
    if supplied:
        for c in literals:
            yield 'supplied', ['pos', c], 'native'
    operations = [op for op in OPS if division or op not in ('quot', 'rem')]
    atoms = [['x']] + [[op, ['x'], ['lit', c]] for op in operations for c in literals]
    for a in atoms[1:]:
        yield 'composed', ['tuple', a], 'single'
    for a, b in combinations(atoms, 2):
        yield 'composed', ['tuple', a, b], 'pair'
    for update in atoms:
        for emit in atoms:
            yield 'composed', ['repeat', update, emit], 'repeat'


def _explicit_division(p):
    return p[0] in ('quot', 'rem') or any(
        _explicit_division(child) for child in p[1:] if type(child) is list)


def _loss(values, actual, decoder, outputs):
    errors = residuals = 0
    witness = None
    for i, (predicted, expected) in enumerate(zip(values, actual)):
        if predicted == expected:
            continue
        errors += 1
        if decoder is None:
            residuals += sum(1 + abs(a-b).bit_length() for a, b in zip(predicted, expected)
                             if a != b)
        else:
            try:
                destination = decoder(predicted)
            except ValueError:
                destination = None
            if outputs.get(destination) != predicted:
                destination = 0  # absolute target residual for a noncanonical prediction
            residuals += 1 + abs(destination-decoder(expected)).bit_length()
        if witness is None:
            witness = dict(position=i, expected=list(expected), predicted=list(predicted))
    return errors, residuals, witness


def _performance(columns, model, decoder):
    errors = residuals = 0
    witness = None
    for xs, ys in columns:
        predicted = [predict(model, x) for x in xs]
        misses, cost, example = _loss(predicted, ys, decoder, dict(enumerate(xs)))
        errors += misses
        residuals += cost
        if example and witness is None:
            witness = dict(size=len(xs), **example)
    return dict(exceptions=errors, residuals=residuals), witness


def _inverse(enc, columns, choices, limits, spend):
    # The inverse is trained only on pre-state coordinates. Fail fast on a
    # single bad point, then check the survivor on the full finite carrier.
    control = dict(clauses=[dict(anchor='current', offset=0, sign=1, bias=0)])
    for decoder in choices:
        spend()
        try:
            structural_cost(enc, decoder, control, limits)
            inverse = prepare_decoder(decoder, limits)
            if all(inverse(v) == i for xs, _ in columns for i, v in enumerate(xs)):
                return decoder, inverse
        except ValueError:
            continue
    return None, None


def _evaluate(enc, kind, observations, catalog, limits, spend, injective):
    # Extra channels cannot be required for reconstruction if one channel
    # already identifies every input. Drop them before attempting an inverse.
    if kind in ('pair', 'repeat') and any(str(a) in injective for a in enc[1:]):
        return dict(status='rejected', reason='redundant input channel')
    try:
        apply = prepare_encoder(enc, limits)
        columns = []
        for mapping in observations:
            xs = [apply(x, len(mapping)) for x in range(len(mapping))]
            columns.append((xs, [xs[y] for y in mapping]))
    except ValueError as exc:
        return dict(status='rejected', reason=str(exc))
    if all(len(set(xs)) <= 1 for xs, _ in columns):
        return dict(status='rejected', reason='constant collapse')
    lossless = all(len(set(xs)) == len(xs) for xs, _ in columns)
    decoder = inverse = None
    if lossless:
        if kind == 'single':
            injective.add(str(enc[1]))
        choices = [['unpos', enc[1]]] if kind == 'native' else catalog[kind]
        decoder, inverse = _inverse(enc, columns, choices, limits, spend)
        if decoder is None:
            return dict(status='rejected', reason='no exact bounded inverse')
    elif kind != 'single':
        return dict(status='rejected', reason='collision outside singleton lossy track')

    pairs = [pair for xs, ys in columns for pair in zip(xs, ys)]
    result = fit(pairs, limits['max_offset'], charge=spend)
    result.pop('candidates')
    cost = structural_cost(enc, decoder, result['model'], limits)
    error_cost, witness = _performance(columns, result['model'], inverse)
    cost.update(error_cost)
    cost['total'] = sum(cost.values())
    return dict(status='lossless' if lossless else 'lossy', decoder=decoder,
                objective='position' if lossless else 'coordinates',
                reconstructed=len(pairs) if lossless else None,
                correct=len(pairs)-cost['exceptions'], costs=cost, witness=witness, **result)

def _select(programs):
    eligible = [e for e in programs if e['status'] == 'lossless']

    def best(choices):
        return min(choices, key=lambda p: (p['costs']['total'], p['id']))['id']

    selected = {track: best(p for p in eligible if p['track'] == track)
                for track in ('identity', 'supplied', 'composed')
                if any(p['track'] == track for p in eligible)}
    selected.update(no_division=best(p for p in eligible if not p['uses_division']),
                    no_supplied=best(p for p in eligible if p['track'] != 'supplied'),
                    neither=best(p for p in eligible
                                 if p['track'] != 'supplied' and not p['uses_division']))
    return selected


def search(rows: list, limits: dict, *, supplied=True, division=True) -> list[dict]:
    if (any(type(v) is not int or v < 1 for v in limits.values()) or
            not 2 <= limits['max_literal'] <= 16 or limits['max_iterations'] > 128 or
            limits['max_horizon'] > 128):
        raise ValueError('invalid search limits')
    observations = _observations(rows, limits['queries'])
    literals = range(2, limits['max_literal']+1)
    stats = dict(queries=sum(map(len, observations)), decoder_programs=0,
                 candidates=0, programs=0, rejected=0, lossy=0, lossless=0)

    def spend(count=1):
        if stats['candidates'] + count > limits['candidates']:
            raise ValueError('candidates')
        stats['candidates'] += count

    catalog = _catalog(literals, spend)
    stats['decoder_programs'] = stats['candidates']
    programs, injective = [], set()
    for i, (track, encoder, kind) in enumerate(_encoders(literals, supplied, division)):
        previous = stats['candidates']
        spend()
        result = _evaluate(encoder, kind, observations, catalog, limits, spend, injective)
        stats[result['status']] += 1
        programs.append(dict(event='candidate', id=i, track=track, encoder=encoder,
                             uses_division=_explicit_division(encoder),
                             work=stats['candidates']-previous, **result))
    stats['programs'] = len(programs)
    if not stats['lossless']:
        raise ValueError('no lossless program')
    selected = _select(programs)
    if 'identity' not in selected or 'composed' not in selected:
        raise ValueError('missing comparison track')
    raw = programs[selected['identity']]
    winner = programs[selected['composed']]
    question = None
    if (not winner['costs']['exceptions'] and
            winner['costs']['total'] < raw['costs']['total']):
        question = dict(kind='first_return', parent=winner['id'],
                        horizon=limits['max_horizon'], scope='development',
                        reason='exact composed predictor reduced description cost')
    return [dict(event='registry', registry=REGISTRY), *programs,
            dict(event='complete', stats=stats, selected=selected, question=question)]


def main():
    try:
        events = search(**json.load(sys.stdin))
    except ValueError as exc:
        events = [dict(event='incomplete', reason=str(exc))]
    for event in events:
        print(json.dumps(event, sort_keys=True, separators=(',', ':'), allow_nan=False))
