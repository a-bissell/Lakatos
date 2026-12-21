"""Compose triple incidence identities, switch invariants and a sharp bound."""
from math import comb

from lakatos.composition import compose
from .selection import SWITCH, select


# Coordinates are changes in the four induced counts, followed by changes
# in total triples, edge-triple incidences and centered wedges.
INCIDENCES = ('TriplePartition', 'EdgeIncidence', 'WedgeIncidence')
INVARIANTS = ('OrderPreserved', 'EdgeCountPreserved', 'DegreesPreserved')
ANCHOR = 'TriangleExtrema'


def library():
    facts = {}
    for r, (identity, invariant) in enumerate(zip(INCIDENCES, INVARIANTS)):
        unit = tuple(int(i == r) for i in range(3))
        facts[identity] = tuple(comb(j, r) for j in range(4)) + tuple(-x for x in unit)
        facts[invariant] = (0,)*4 + unit
    facts[ANCHOR] = (0, 0, 0, 1, 0, 0, 0)
    return facts


def goal(edges):
    if type(edges) is not int or edges not in range(4):
        raise ValueError('a triple contains zero through three edges')
    return tuple(int(j == edges) for j in range(7))


def discover(edges, available=None):
    """All facts have RHS zero except the signed, attainable triangle change."""
    facts = library()
    if available is not None:
        facts = {name: facts[name] for name in available}
    weights = compose(goal(edges), facts)
    if not weights or ANCHOR not in weights:
        return None
    family, proof, _ = select(*SWITCH)
    if proof is None or proof['min_k'] > 3:
        return None
    factor = weights[ANCHOR]
    # At k=3 the external sets in the clique proof are singletons.
    if proof['rank'] != 2 or not factor.is_Integer:
        raise ValueError('unsupported specialization')
    return dict(weights={name: int(value) for name, value in weights.items()},
                family=family, clique=proof, multiplier=abs(int(factor))*proof['radius'],
                offset=proof['support'],
                contacts={sign: proof['witnesses'][str(sign if factor > 0 else -sign)]['contact']
                          for sign in (-1, 1)})


if __name__ == '__main__':
    for j in range(4):
        result = discover(j)
        print(j, result['weights'], result['multiplier'], '* (N -', result['offset'], ')')
