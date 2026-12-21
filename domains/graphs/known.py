"""Known-result checks, deliberately separate from graph generation and fitting."""
from dataclasses import dataclass

from lakatos.oracle import RecognizerSet, classify as apply_policy
from .discovery import BASIS
from .space import MAX_N, graphs, stats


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


def classify(view, log):
    return apply_policy(view, RULES, log)
