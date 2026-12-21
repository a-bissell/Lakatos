"""Deterministic measurements and exact affine questions over serialized inputs."""
from dataclasses import dataclass
from itertools import combinations, product
import json
import sys
from typing import Iterator

from lakatos.fitter import exact_fit
from .grammar import enumerate_integers, uses_inputs
from .language import LimitError, PRIMITIVES, Relation, prepare


@dataclass(frozen=True)
class Limits:
    cost: int = 10
    depth: int = 6
    candidates: int = 10_000
    queries: int = 20_000
    steps: int = 100_000

    def __post_init__(self):
        if (any(type(x) is not int or x < 1 for x in vars(self).values()) or
                self.cost > 16 or self.depth > 16):
            raise ValueError('invalid limits')


class _Affine:
    """Two columns only. The library's default FeatureBasis adds products."""
    names = ('constant', 'input')

    @staticmethod
    def feature_row(value):
        return (1, value)


def _fit(xs: list, ys: list) -> dict:
    if len(set(xs)) < 2 or len(set(ys)) < 2:
        return dict(reason='constant')
    if xs == ys:
        return dict(reason='identical observations')
    coeffs = exact_fit(_Affine, xs, ys)
    if coeffs is None:
        # The first two different x values determine a line. Keep the
        # indices of both and of a conflicting observation for replay.
        j = next(i for i, x in enumerate(xs) if x != xs[0])
        b, m = exact_fit(_Affine, [xs[0], xs[j]], [ys[0], ys[j]])
        k = next(i for i, x in enumerate(xs) if b + m*x != ys[i])
        return dict(reason='inconsistent', witness=[0, j, k])
    return dict(intercept=str(coeffs[0]), slope=str(coeffs[1]))


def discover(cases: list, limits: Limits, pairs: bool = True) -> Iterator[dict]:
    """Stream the record. Only terminal 'complete' permits external scoring.

    One query acquires a whole raw state. Replaying a local expression over
    that state costs interpreter work but makes no further simulator calls.
    """
    if type(cases) is not list or not cases or type(pairs) is not bool:
        raise ValueError('expected a nonempty finite training split and boolean pairs flag')
    stats = dict(queries=0, candidates=0, rejected=0, concepts=0, questions=0,
                 fits=0, evaluations=0, action_queries=0)
    yield dict(event='registry', primitives=PRIMITIVES, pairs=pairs,
               schema='exact affine, unordered distinct scalar expressions',
               scope='training observations only', promotions=[])
    try:
        states = []
        for data in cases:
            if stats['queries'] == limits.queries:
                raise LimitError('queries')
            states.append(Relation.from_data(data))
            stats['queries'] += 1

        scalars = {}
        for arity, expr in enumerate_integers(limits.cost, pairs):
            if stats['candidates'] == limits.candidates:
                raise LimitError('candidates')
            index = stats['candidates']
            stats['candidates'] += 1
            row = dict(id=index, ast=expr.data(), cost=expr.cost, depth=expr.depth, arity=arity)
            if expr.depth > limits.depth or not uses_inputs(expr, arity):
                stats['rejected'] += 1
                why = 'depth' if expr.depth > limits.depth else 'unused variable'
                yield dict(row, event='rejected', reason=why)
                continue
            apply = prepare(expr, arity, limits.cost, limits.depth, limits.steps)
            values = []
            for state in states:
                for arguments in product(state.items, repeat=arity):
                    stats['evaluations'] += 1
                    values.append(apply(state, arguments))
            if not arity:
                scalars[index] = values
            stats['concepts'] += 1
            yield dict(row, event='concept', values=values)

        for left, right in combinations(scalars, 2):
            if stats['candidates'] == limits.candidates:
                raise LimitError('candidates')
            stats['candidates'] += 1
            stats['questions'] += 1
            result = _fit(scalars[left], scalars[right])
            stats['rejected' if 'reason' in result else 'fits'] += 1
            yield dict(result, event='question', left=left, right=right)
    except LimitError as exc:
        yield dict(event='incomplete', reason=str(exc), stats=stats)
        return
    yield dict(event='complete', stats=stats)


def main():
    request = json.load(sys.stdin)
    if request.keys() != {'cases', 'limits', 'pairs'}:
        raise ValueError('unexpected request fields')
    for event in discover(request['cases'], Limits(**request['limits']), request['pairs']):
        print(json.dumps(event, sort_keys=True, separators=(',', ':')))
