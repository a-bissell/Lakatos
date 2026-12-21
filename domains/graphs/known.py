"""Known-result checks, deliberately separate from graph generation and fitting."""
from dataclasses import dataclass

from lakatos.oracle import RecognizerSet, classify as apply_policy
from .discovery import BASIS
from .space import MAX_N, graphs, stats
from .recurrence import SWITCH
from .selection import EDGE, LIBRARY, VERTEX, select


@dataclass(frozen=True)
class View:
    name: str
    field: str
    kind: str
    coeffs: tuple = ()
    sample_scope: str = 'exhaustive'
    N: int = MAX_N


def handshaking(view):
    if view.kind != 'count' or view.field != 'degree_sum':
        return None
    expected = tuple(2 if atom == 'edges' else 0 for atom in BASIS.names)
    if view.coeffs == expected:
        return dict(family='Handshaking', confidence='exact',
                    witness='exact coefficient match for degree sum = twice edge count')


def degree_consequence(view):
    if view.kind != 'switch':
        return None
    # A legal switch preserves each labeled degree. Test factorization
    # over all graphs at every size in the claim, including disconnected ones.
    checked = 0
    for n in range(4, MAX_N+1):
        values = {}
        for mask in graphs(n):
            s = stats(n, mask)
            value = getattr(s, view.field)
            if values.setdefault(s.degrees, value) != value:
                return None
            checked += 1
    return dict(family='DegreePreservation', confidence='exact',
                witness=f'function of labeled degrees on {checked} graphs, n=4..{MAX_N}')


RULES = RecognizerSet([handshaking, degree_consequence],
                      ['Handshaking', 'DegreePreservation'])


@dataclass(frozen=True)
class CliqueSwitchBound:
    """Global sharp absolute k-clique change, all N >= min_n, min_k <= k <= N."""
    expression: list
    min_n: int
    min_k: int
    sample_scope: str = 'exhaustive'
    name: str = 'sharp k-clique change under one legal 2-switch'

    @property
    def N(self):
        return self.min_n


FAMILY = EDGE.name


def check_derivation(proof):
    """Translate recurrence terms into the independent polynomial checker."""
    from .clique_checker import FREE, NEW, OLD, verify
    from .proof_search import factors

    size, rank, radius = proof['support'], proof['rank'], proof['radius']
    expected = [(sign, (1 << u) | (1 << v))
                for sign, edges in ((-1, OLD), (1, NEW)) for u, v in edges]
    if sorted(proof['terms']) != sorted(expected):
        raise ValueError('each changed edge must occur exactly once with its sign')
    poly = {pair: sign for sign, pair in proof['terms']}
    forms = factors(poly, size, rank)
    branches = [dict(config=i, factors=forms, local=proof['local'])
                for i in range(1 << len(FREE))]
    cert = dict(proof, branches=branches,
                upper_weights=[radius-v for v in range(-radius, radius+1)],
                lower_weights=[radius+v for v in range(-radius, radius+1)])
    return verify(cert, proof['expression'])


def clique_corollary(view, library=LIBRARY):
    family, proof, trace = select(*SWITCH, library=library)
    if proof is None:
        return dict(family='CliqueTheoremSelection', confidence='abstain',
                    witness=f'No unique supported derivation. {trace}')
    if ((view.min_n, view.min_k) != (proof['support'], proof['min_k'])
            or view.expression != proof['expression']):
        return None
    branches, cases = check_derivation(proof)
    source = {EDGE.name: 'Hoede-Li (1994), Cor. 3.6, single edge',
              VERTEX.name: 'vertex deletion by neighborhood restriction'}
    return dict(family=family, confidence='exact', witness=(
        f"Corollary of {source.get(family, family)}. Selection {trace}. "
        f"Signed endpoint masks {proof['terms']}, {branches} branches, "
        f"{cases} contacts, radius {proof['radius']}, "
        f"uniform extensions {proof['witnesses']}, "
        f"N >= {view.min_n}, {view.min_k} <= k <= N, {proof['expression']}"))


CLIQUE_RULES = RecognizerSet([clique_corollary], [rule.name for rule in LIBRARY])


@dataclass(frozen=True)
class TripleSwitchBound:
    """Sharp absolute change in induced triples with j edges, all N >= 4."""
    edges: int
    multiplier: int
    offset: int
    sample_scope: str = 'exhaustive'

    @property
    def name(self):
        return f'sharp switch change in induced triples with {self.edges} edges'

    @property
    def N(self):
        return 4


def triple_corollary(view):
    from .composition import discover
    from .composition_checker import verify

    proof = discover(view.edges)
    if proof is None or (view.multiplier, view.offset) != (proof['multiplier'], proof['offset']):
        return None
    verify(view.edges, proof)
    return dict(family='TripleIncidenceComposition', confidence='exact',
                witness=f"{proof['weights']} using {proof['family']}, "
                        f"bound {view.multiplier}*(N-{view.offset}), "
                        f"signed contacts {proof['contacts']}")


TRIPLE_RULES = RecognizerSet([triple_corollary], ['TripleIncidenceComposition'])


def classify(view, log):
    if isinstance(view, TripleSwitchBound):
        return apply_policy(view, TRIPLE_RULES, log)
    if isinstance(view, CliqueSwitchBound):
        return apply_policy(view, CLIQUE_RULES, log)
    return apply_policy(view, RULES, log)
