"""Graph hypotheses, with no known-result recognizers in the discovery path."""
from dataclasses import dataclass

from lakatos.engine import EngineCandidate
from lakatos.fitter import FeatureBasis, exact_fit
from lakatos.protocols import decider_test
from lakatos.schedule import Axis
from .space import (DECIDER, MAX_N, Stats, decode, graph_count, graphs,
                    stats, swap_count, swaps)

BASIS = FeatureBasis(('vertices', 'edges'), lambda point: point)


@dataclass(frozen=True)
class Polynomial:
    coeffs: tuple
    n_points: int

    def predict(self, point):
        return sum(c*x for c, x in zip(self.coeffs, BASIS.feature_row(point)) if c)


def query_for(target):
    def query(n, mask):
        s = stats(n, mask)
        return dict(vertices=n, edges=s.edges), getattr(s, target)
    return query


def fit(query, grid):
    rows = [query(n, mask) for (n,) in grid for mask in graphs(n)]
    points, observations = zip(*rows)
    coeffs = exact_fit(BASIS, points, observations)
    return None if coeffs is None else Polynomial(tuple(coeffs), len(rows))


def instance(model, query):
    def claim(n):
        def check(mask):
            point, measured = query(n, mask)
            prediction = model.predict(point)
            if prediction != measured:
                return dict(edges=decode(n, mask), measured=measured, predicted=str(prediction))
        return check
    return decider_test(DECIDER, claim, graphs)


def counts(target, sizes=(0, 1, 2, 3)):
    return EngineCandidate(target, 'graph count regression', parametric=dict(
        claim=f'{target} from vertex and edge counts', query=query_for(target),
        fit_grid=[(n,) for n in sizes], axes=[Axis('vertices', 0, 'increment')],
        valid=lambda n: 0 <= n <= MAX_N, cost=graph_count, cap=graph_count(MAX_N)))


def swap_instance(field):
    def claim(n):
        def check(pair):
            g, h = pair
            before = getattr(stats(n, g), field)
            after = getattr(stats(n, h), field)
            if before != after:
                return dict(before=decode(n, g), after=decode(n, h), values=(before, after))
        return check
    return decider_test(DECIDER, claim, swaps)


def invariants():
    for field in Stats._fields:
        yield EngineCandidate(field, 'two-edge switches', conjecture_spec=dict(
            claim=f'a legal switch preserves {field}', instance=swap_instance(field),
            axes=[Axis('vertices', 4, 'increment')], inspiring=[(4,)],
            valid=lambda n: 4 <= n <= MAX_N, cost=swap_count, cap=swap_count(MAX_N)))
