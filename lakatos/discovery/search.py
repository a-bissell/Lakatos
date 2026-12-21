"""Deterministic measurements and exact affine questions over serialized inputs."""
from dataclasses import dataclass
from itertools import combinations, product
import json
import sys
from typing import Iterator

from lakatos.fitter import exact_fit
from .fingerprints import summarize
from .grammar import enumerate_integers, uses_inputs
from .language import LimitError, PRIMITIVES, Relation, prepare
from .macros import promote
from .normal import fuel_bound, normal_key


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


def discover(cases: list, limits: Limits, pairs: bool = True, *,
             strategy: str = 'baseline') -> Iterator[dict]:
    """Stream the record. Only terminal 'complete' permits external scoring.

    One query acquires a whole raw state. Replaying a local expression over
    that state costs interpreter work but makes no further simulator calls.
    """
    if type(cases) is not list or not cases or type(pairs) is not bool:
        raise ValueError('expected a nonempty finite training split and boolean pairs flag')
    if strategy not in ('baseline', 'optimized'):
        raise ValueError('unknown search strategy')
    optimized = strategy == 'optimized'
    stats = dict(queries=0, candidates=0, rejected=0, concepts=0, questions=0,
                 fits=0, evaluations=0, action_queries=0, explored=0, evaluated=0,
                 pruned=0, merged=0, deferred=0, type_pruned=0, cost_pruned=0,
                 macro_programs=0)
    yield dict(event='registry', primitives=PRIMITIVES, pairs=pairs,
               strategy=strategy,
               schema='exact affine, unordered distinct scalar expressions',
               scope='training observations only', promotions=[])
    evidence = {}
    try:
        states = []
        for data in cases:
            if stats['queries'] == limits.queries:
                raise LimitError('queries')
            states.append(Relation.from_data(data))
            stats['queries'] += 1

        largest = max(len(state.items) for state in states)
        # One run-local cache indexed by exact syntax. Its size cannot exceed
        # the candidate cap. Sampled agreement is never used for cache hits.
        scalars, memo, retained = {}, {}, []
        for arity, expr in enumerate_integers(limits.cost, pairs,
                                               counters=stats if optimized else None):
            if stats['candidates'] == limits.candidates:
                raise LimitError('candidates')
            index = stats['candidates']
            stats['candidates'] += 1
            stats['explored'] += 1
            row = dict(id=index, ast=expr.data(), cost=expr.cost, depth=expr.depth, arity=arity)
            if expr.depth > limits.depth or not uses_inputs(expr, arity):
                stats['rejected'] += 1
                stats['pruned'] += 1
                why = 'depth' if expr.depth > limits.depth else 'unused variable'
                yield dict(row, event='rejected', reason=why)
                continue
            key = None
            if optimized and fuel_bound(expr, largest) <= limits.steps:
                key = normal_key(expr, arity)
            if key in memo:
                prior = memo[key]
                row['exact_alias_of'] = prior['id']
                values = prior['values']
                stats['merged'] += 1
            else:
                apply = prepare(expr, arity, limits.cost, limits.depth, limits.steps)
                values = []
                stats['evaluated'] += 1
                for state in states:
                    for arguments in product(state.items, repeat=arity):
                        stats['evaluations'] += 1
                        values.append(apply(state, arguments))
                if optimized:
                    record = dict(row, values=values)
                    retained.append(record)
                    if key is not None:
                        memo[key] = record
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
        if optimized:
            fingerprints = summarize(retained, states)
            stats['deferred'] = fingerprints['deferred']
            evidence['fingerprints'] = fingerprints
            promotion = promote(retained, limits.cost, limits.depth)
            if promotion is not None:
                for _ in promotion['programs']:
                    if stats['candidates'] == limits.candidates:
                        raise LimitError('candidates')
                    stats['macro_programs'] += 1
                    stats['candidates'] += 1
                evidence['promotions'] = [promotion]
    except LimitError as exc:
        yield dict(event='incomplete', reason=str(exc), stats=stats)
        return
    yield dict(event='complete', stats=stats, **evidence)


def main():
    request = json.load(sys.stdin)
    if request.keys() != {'cases', 'limits', 'pairs', 'strategy'}:
        raise ValueError('unexpected request fields')
    for event in discover(request['cases'], Limits(**request['limits']), request['pairs'],
                          strategy=request['strategy']):
        print(json.dumps(event, sort_keys=True, separators=(',', ':')))
