"""Evaluate frozen questions on a complete, privately supplied transition table.

The table defines the action on every symmetric three-atom relation. The
evaluator checks coverage and the planted scalar's feasibility independently
of which programs the learner chose to ask about. No generator runs here.
"""
from itertools import permutations

from lakatos.discovery.agenda import Question
from lakatos.discovery.language import Relation
from lakatos.discovery.measurements import parse_measurement, prepare_measurement
from tools.action_scoring import _Replay, _transition


def _symmetric(state):
    return all((v, u) in state.relation for u, v in state.relation)


def _all_orders(program, state, value):
    return all(program(Relation(items, state.relation)) == (value,)
               for items in permutations(state.items))


def validate_key(key):
    """Reject incomplete domains, ambiguous transitions and infeasible plants."""
    if (type(key) is not dict or key.keys() != {'family', 'rows', 'target'}
            or type(key['family']) is not str or len(key['family']) > 128 or not key['family'].strip()
            or type(key['rows']) is not list or len(key['rows']) != 64):
        raise ValueError('expected a named family and 64 validation rows')
    carrier, sources = None, set()
    pairs = []
    for row in key['rows']:
        if type(row) is not dict or row.keys() != {'before', 'after', 'action'}:
            raise ValueError('expected only raw validation transitions')
        before, after = _transition(row)
        atoms = frozenset(before.items)
        if (len(atoms) != 3 or (carrier is not None and atoms != carrier)
                or not _symmetric(before) or not _symmetric(after)
                or before.relation == after.relation or before.relation in sources):
            raise ValueError('invalid or repeated validation state')
        carrier = atoms
        sources.add(before.relation)
        pairs.append((before, after))
    # Three diagonal bits and three unordered off-diagonal bits. Since all
    # 64 sources are distinct, this covers every state exactly once.
    target = key['target']
    if target is None:
        return
    if (type(target) is not dict or target.keys() != {'measurement', 'values'}
            or type(target['values']) is not list or len(target['values']) != len(pairs)):
        raise ValueError('expected a planted measurement and one value pair per row')
    measurement = parse_measurement(target['measurement'], 16, 8)
    if measurement.arity:
        raise ValueError('a planted measurement must be scalar')
    apply = prepare_measurement(measurement)
    seen = set()
    for (a, b), row in zip(pairs, target['values']):
        if (type(row) is not list or len(row) != 2 or any(type(v) is not int for v in row)
                or row[0] != row[1] or not _all_orders(apply, a, row[0])
                or apply(b) != (row[1],)):
            raise ValueError('plant is not a conserved scalar matching the reference table')
        seen.add(row[0])
    if len(seen) < 2:
        raise ValueError('constant plant')


def _matches(replay, cid, values):
    column = replay.column(cid)
    if replay.arities[cid] or any(
            column[a] != (x,) or column[b] != (y,)
            for (a, b), (x, y) in zip(replay.pairs, values)):
        return False
    return all(_all_orders(replay.programs[cid], replay.states[a], x)
               for (a, _), (x, _) in zip(replay.pairs, values))


def _failure(replay, rows, event, q, index):
    example = dict(id=event['id'], index=index)
    if index is None:
        example['reason'] = 'no change in validation'
    else:
        a, b = replay.pairs[index]
        target = replay.column(q.target)
        example.update(transition=rows[index], before=list(target[a]), after=list(target[b]))
        if q.kind == 'dependence':
            example.update(source=list(replay.column(q.other)[a]), model=event['model'])
    return example


def score(frozen: dict, key: dict, reused=()) -> dict:
    """Count distinct verified behaviors and retain every failed supported claim.

    Concept recovery requires a questioned target, even if later refuted.
    Invariant recovery needs supported nontrivial conservation. First is the
    one-based question position of the first nontrivial validated claim.
    Depth counts an imported target to a verified question and a replayed
    refutation to a verified child as one edge each. Gain is a proxy in
    tokens for the best nontrivial scalar conservation, saving one destination
    value per row and paying the AST cost plus one instruction to copy.
    """
    validate_key(key)
    rows, plant = key['rows'], key['target']
    replay = _Replay(frozen, rows)
    prior = set(reused)
    if any(type(i) is not int or i not in replay.arities for i in prior):
        raise ValueError('unknown reused measurement')
    questions, concepts, promoted = {}, {}, set()
    claims, failures, matches = [], [], []
    valid, incidental = set(), set()
    depth = followups = gain = 0
    first = None
    for event in frozen['events']:
        parent_id = event.get('parent')
        if parent_id is not None and (type(parent_id) is not int or parent_id not in questions):
            raise ValueError('unknown or forward question reference')
        parent = questions.get(parent_id)
        if event['event'] == 'promotion':
            if (not parent or parent['status'] != 'supported' or parent_id in promoted
                    or event['scope'] != 'sampled' or event['status'] != 'empirical'):
                raise ValueError('unsupported promotion')
            promoted.add(parent_id)
            continue
        if (event['event'] != 'question' or event['scope'] != 'sampled'
                or event['status'] not in ('supported', 'refuted', 'abstained')
                or type(event['id']) is not int or event['id'] < 0 or event['id'] in questions):
            raise ValueError('invalid sampled question')
        q = Question(**event['question']).validate(replay.arities)
        if q.period is not None and q.period > frozen.get('limits', {}).get('max_period', 3):
            raise ValueError('period exceeds frozen bound')
        questions[event['id']] = event
        if plant is not None and q.target not in concepts:
            concepts[q.target] = _matches(replay, q.target, plant['values'])
        if event['status'] != 'supported':
            continue
        linked = (q.kind in ('sensitivity', 'conditional_repair') and replay.linked(parent, q))
        result, behavior, failure = replay.assess(event, q, linked)
        result['linked'] = linked
        claims.append(result)
        if not result['holds']:
            failures.append(_failure(replay, rows, event, q, failure))
            continue
        if not result['nontrivial']:
            continue
        valid.add(behavior)
        if first is None:
            first = len(questions)
        depth = max(depth, int(q.target in prior) + int(linked))
        followups += int(linked)
        if q.kind == 'conservation' and not replay.arities[q.target]:
            cost = parse_measurement(frozen['measurements'][q.target]).cost
            gain = max(gain, len(rows) - cost - 1)
            if concepts.get(q.target):
                matches.append(event['id'])
                continue
        incidental.add(behavior)
    return dict(concept=any(concepts.values()) if plant is not None else None,
                recovered=bool(matches) if plant is not None else None,
                claims=claims, false_claims=len(failures), valid=len(valid),
                incidental=len(incidental), followups=followups, theorem_promotions=0,
                questions=len(questions), first=first, depth=depth, gain=gain,
                failures=failures, matches=matches)
