"""Phase 6 contract. Only standardized raw rows and public search settings reach a learner."""
import json
from pathlib import Path

from lakatos.discovery.language import Relation
from lakatos.discovery.measurements import parse_measurement
from tools import inquire
from tools.discover import digest, encode


VERSION = 1
ARMS = dict(agenda='agenda', random='random', enumeration='cost', no_reuse='agenda')
SEED = 23
N = 15
PRIOR_LIMIT = 16
BUDGET = dict(inquire.PRESETS['smoke'],
              limits=dict(inquire.PRESETS['smoke']['limits'], measurement_limit=64))
CONTRACT = dict(
    training='15 distinct batches of 64 ordered nonidentity toggles, four atoms, '
             'unique sources within each batch. Symmetric binary relation, loops allowed.',
    row='before and after each contain items and relation. action is the symmetric '
        'difference. All pairs are ordered, both directions required for nonloops.',
    identities='Atom strings are replaced by ordinal positions. Pair order is canonical.',
    key='One family, rows and target per case. One nonidentity successor on every one '
        'of 64 three-atom symmetric states. Target is null or {measurement, values}, '
        'with independent [before, after] integer values in transition order.',
    eligibility='Reject infeasible or ambiguous keys before scoring. A nonconstant '
                'scalar must be conserved in training and match its bounded expression on every state '
                'in every atom order. Never remove cases from the denominator.',
    scope='Only the declared finite transition tables. Empirical promotions only.',
)
METRICS = dict(
    concept='A questioned target matches the independent scalar on all validation '
            'endpoints and all six atom orders of each source.',
    recovered='Concept plus a supported nontrivial conservation claim.',
    valid='Distinct validated nontrivial claim behaviors. Count true incidental '
          'findings separately, including on nulls.',
    false_claims='All supported claims failing validation. Null false discovery '
                 'fraction = failed supported / all supported on nulls, undefined if empty.',
    gain='Best scalar conservation proxy, one literal saved per destination minus '
         'the definition cost and one copy instruction, floored at zero.',
    first='One-based first verified nontrivial question including follow-ups. '
          'Wall time to availability is learner batch latency, measured before scoring.',
    efficiency='Distinct verified nontrivial claims per question, including follow-ups.',
    depth='Max verified edges from imported target to question and refutation to child.',
    uncertainty='Descriptive 95% Wilson intervals for case-level concept and invariant recovery.',
)
DESIGN = dict(positives=10, min_families=2, nulls=5, required_recoveries=6,
              withheld_recoveries=1, verified_positive_followups=1,
              unsupported_theorems=0, primary='agenda',
              scope='A withheld family and independent custody are required for blind evidence.')


def _object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('duplicate JSON key')
    return result


def load(path: Path, limit=16 << 20):
    with path.open('rb') as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ValueError('oversize input')
    return json.loads(raw, object_pairs_hook=_object)


def save(path: Path, obj):
    data = encode(obj)
    if len(data) > 16 << 20:
        raise ValueError('oversize output')
    with path.open('xb') as stream:
        stream.write(data)
    return digest(data)


def batch(rows):
    """Strip labels and pair order without reordering time or changing atom binding."""
    if type(rows) is not list or len(rows) != 64:
        raise ValueError('expected exactly 64 training transitions')
    seen, result = set(), []
    carrier = None
    for row in rows:
        if type(row) is not dict or row.keys() != {'before', 'action', 'after'}:
            raise ValueError('expected only raw transition fields')
        a, b = (Relation.from_data(row[k]) for k in ('before', 'after'))
        if carrier is None:
            carrier = a.items
        if len(carrier) != 4 or a.items != carrier or b.items != carrier or a.relation in seen:
            raise ValueError('expected a fixed four-atom carrier and unique training sources')
        seen.add(a.relation)
        delta = Relation.from_data(dict(items=list(carrier), relation=row['action']))
        if not delta.relation or a.relation ^ b.relation != delta.relation:
            raise ValueError('invalid action replay')
        names = {atom: str(i) for i, atom in enumerate(carrier)}

        def pairs(state):
            if any((v, u) not in state.relation for u, v in state.relation):
                raise ValueError('asymmetric training state')
            return sorted([names[u], names[v]] for u, v in state.relation)

        def state(s):
            return dict(items=list(names.values()), relation=pairs(s))

        result.append(dict(before=state(a), action=pairs(delta), after=state(b)))
    return result


def payload(rows, arm, prior):
    if arm not in ARMS or type(prior) is not list or len(prior) > PRIOR_LIMIT:
        raise ValueError('invalid policy or definitions')
    definitions = [parse_measurement(m, 16, 8) for m in prior]
    if len(set(definitions)) != len(definitions):
        raise ValueError('duplicate definition')
    return dict(rows=batch(rows), seed=SEED, policy=ARMS[arm], limits=BUDGET['limits'],
                knowledge=[] if arm == 'no_reuse' else [m.data() for m in definitions])


def inputs(data, plan_sha256):
    if (type(data) is not dict or data.keys() != {'plan_sha256', 'key_sha256', 'cases'}
            or data['plan_sha256'] != plan_sha256 or type(data['cases']) is not list
            or len(data['cases']) != N or type(data['key_sha256']) is not str
            or len(data['key_sha256']) != 64
            or any(c not in '0123456789abcdef' for c in data['key_sha256'])):
        raise ValueError('invalid or mismatched study inputs')
    cases = [batch(rows) for rows in data['cases']]
    if len({digest(encode(sorted(rows, key=encode))) for rows in cases}) != N:
        raise ValueError('duplicate training batch')
    return cases
