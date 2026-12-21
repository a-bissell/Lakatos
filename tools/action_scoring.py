"""Replay frozen action claims independently of the search and its observations."""
import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
import operator
from pathlib import Path
import sys

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lakatos.discovery.agenda import Question
from lakatos.discovery.language import Relation
from lakatos.discovery.measurements import parse_measurement, prepare_measurement
from tools.action_universes import CASES, SWITCH_ORDERS, validate_coverage, validation


COMPARE = dict(eq=operator.eq, ne=operator.ne, lt=operator.lt)


def _transition(row):
    before, after = (Relation.from_data(row[key]) for key in ('before', 'after'))
    toggles = Relation.from_data(dict(items=row['before']['items'], relation=row['action']))
    if before.items != after.items or before.relation ^ toggles.relation != after.relation:
        raise ValueError('action does not replay')
    return before, after


def _reference(state):
    """Answers from adjacency sets, independently of the measurement interpreter."""
    neighbors = {x: set() for x in state.items}
    for x, y in state.relation:
        neighbors[x].add(y)
    degrees = tuple(len(neighbors[x]) for x in state.items)
    triples = sum(c in neighbors[a] and c in neighbors[b] and b in neighbors[a]
                  for a, b, c in combinations(state.items, 3))
    return dict(edge_count=(sum(degrees) // 2,), degree=degrees, triangle_count=(triples,))


class _Replay:
    """One column per referenced measurement, one entry per distinct endpoint."""

    def __init__(self, frozen, rows):
        limits = frozen.get('limits', {})
        measurements = [parse_measurement(data, limits.get('cost', 16), limits.get('depth', 8))
                        for data in frozen['measurements']]
        self.arities = {i: m.arity for i, m in enumerate(measurements)}
        self.programs = [prepare_measurement(m, max_steps=limits.get('steps', 100_000))
                         for m in measurements]
        indices = {}
        self.pairs = [tuple(indices.setdefault(s, len(indices)) for s in _transition(row))
                      for row in rows]
        self.states = list(indices)
        self.columns = {}

    def column(self, cid):
        if cid not in self.columns:
            self.columns[cid] = tuple(self.programs[cid](s) for s in self.states)
        return self.columns[cid]

    def mask(self, predicate):
        compare = COMPARE[predicate['op']]
        left = self.column(predicate['left'])
        right = self.column(predicate['right']) if predicate['right'] is not None else None
        return tuple(compare(left[i][0], right[i][0] if right else 0) for i, _ in self.pairs)

    def varies(self, column, positions):
        # Carrier size alone must not count as a useful finding on mixed orders.
        seen = {}
        for i in positions:
            order = len(self.states[i].items)
            if seen.setdefault(order, column[i]) != column[i]:
                return True
        return False

    def linked(self, parent, question):
        target = question.target
        if not parent or parent['status'] != 'refuted' or parent['question'] != dict(
                kind='conservation', target=target):
            return False
        witness = parent.get('witness')
        if not witness:
            return False
        source, destination = _transition(witness['transition'])
        guard = question.predicate
        if guard is not None:
            x = self.programs[guard['left']](source)[0]
            y = 0 if guard['right'] is None else self.programs[guard['right']](source)[0]
            if COMPARE[guard['op']](x, y):
                return False
        before, after = map(self.programs[target], (source, destination))
        arg = witness['argument']
        return (type(witness['index']) is int and witness['index'] >= 0 and
                type(arg) is int and 0 <= arg < len(before) and before[arg] != after[arg]
                and list(before) == witness['before'] and list(after) == witness['after'])

    def assess(self, event, question, linked):
        """Return validation details, a behavioral key and first failing transition."""
        kind = question.kind
        target = self.column(question.target)
        key = (kind, self.arities[question.target], target)
        details = dict(id=event['id'], kind=kind, target=question.target, scope=event['scope'])
        changed = [i for i, (a, b) in enumerate(self.pairs) if target[a] != target[b]]
        failures = changed
        varies = self.varies(target, range(len(self.states)))
        if kind == 'sensitivity':
            # Existential, so a negative result requires the entire validation set.
            details.update(changes=len(changed), witness=changed[0] if changed else None,
                           linked=linked, holds=bool(changed), nontrivial=bool(changed))
            return details, key, None
        if kind == 'conditional_repair':
            selected = self.mask(question.predicate)
            key += (selected,)
            failures = [i for i in changed if selected[i]]
            positives = [a for (a, _), take in zip(self.pairs, selected) if take]
            varies = self.varies(target, positives)
            details.update(positives=len(positives), exclusions=len(selected) - len(positives),
                           coverage=len(positives) / len(selected), positive_variation=varies,
                           excluded_changes=len(changed) - len(failures), linked=linked)
            varies &= (4 * len(positives) >= len(selected) and len(changed) > len(failures)
                       and linked)
        elif kind == 'dependence':
            model = event['model']
            slope, intercept = Fraction(model['slope']), Fraction(model['intercept'])
            source = self.column(question.other)
            key += (source, slope, intercept)
            predictions = [tuple(slope * x + intercept for x in values) for values in source]
            failures = [i for i, (a, b) in enumerate(self.pairs) if predictions[a] != target[b]]
            varies &= (bool(slope) and source != target and
                       self.varies(source, (a for a, _ in self.pairs)))
        elif kind == 'periodicity':
            # XOR with a fixed action is an involution. Even periods are automatic.
            if question.period % 2 == 0:
                failures = []
                varies = False
            else:
                key = ('conservation', *key[1:])
        holds = not failures
        details.update(failures=len(failures), holds=holds, nontrivial=holds and varies)
        return details, key, failures[0] if failures else None


def score(frozen: dict, validation: list, case: str) -> dict:
    if case not in CASES or not validation:
        raise ValueError('unknown or empty validation case')
    complete = validate_coverage(case, validation)
    replay = _Replay(frozen, validation)
    matches, references = {}, {}
    if case in ('switch', 'renamed'):
        answers = [_reference(s) for s in replay.states]
        references = {key: tuple(a[key] for a in answers) for key in answers[0]}
        matches = {key: [] for key in references}
    elif case == 'synthetic':
        matches['conditional_repair'] = []

    questions, claims, counterexamples = {}, [], []
    unique = set()
    first = None
    redundant = refuted = promotions = 0
    for event in frozen['events']:
        if event['event'] == 'promotion':
            parent = questions.get(event['parent'])
            if (not parent or parent['status'] != 'supported' or
                    event['scope'] != 'sampled' or event['status'] != 'empirical'):
                raise ValueError('invalid promotion of sampled evidence')
            promotions += 1
            continue
        if event['event'] != 'question':
            continue
        qid, status = event['id'], event['status']
        if type(qid) is not int or qid in questions or status not in (
                'supported', 'refuted', 'abstained'):
            raise ValueError('invalid question event')
        if event['scope'] != 'sampled':
            raise ValueError('training evidence must stay sampled')
        question = Question(**event['question']).validate(replay.arities)
        if (question.period is not None and
                question.period > frozen.get('limits', {}).get('max_period', question.period)):
            raise ValueError('period exceeds frozen limit')
        parent = questions.get(event.get('parent'))
        questions[qid] = event
        redundant += bool(event['duplicate'])
        refuted += status == 'refuted'
        if status != 'supported':
            continue
        linked = replay.linked(parent, question)
        result, key, failure = replay.assess(event, question, linked)
        claims.append(result)
        if not result['holds']:
            example = dict(id=qid, index=failure)
            if failure is None:
                example['reason'] = 'no change in validation'
            else:
                a, b = replay.pairs[failure]
                target = replay.column(question.target)
                example.update(transition=validation[failure], before=list(target[a]),
                               after=list(target[b]))
                if question.kind == 'dependence':
                    example.update(source=list(replay.column(question.other)[a]),
                                   model=event['model'])
            counterexamples.append(example)
            continue
        if result['nontrivial']:
            unique.add(key)
            if first is None:
                first = event['calls']
        if case == 'synthetic' and question.kind == 'conditional_repair' and result['nontrivial']:
            matches['conditional_repair'].append(qid)
        for name, expected in references.items():
            eligible = (question.kind == 'sensitivity' and linked if name == 'triangle_count'
                        else question.kind == 'conservation')
            if (eligible and replay.arities[question.target] == int(name == 'degree')
                    and replay.column(question.target) == expected):
                matches[name].append(qid)

    by_order = Counter(len(replay.states[a].items) for a, _ in replay.pairs)
    orders = SWITCH_ORDERS if complete and references else sorted(by_order)
    counts = dict(transitions=len(validation), states=len(replay.states),
                  by_order={str(k): by_order[k] for k in orders},
                  endpoint_arguments=2 * sum(n * count for n, count in by_order.items()),
                  questions=len(questions), supported=len(claims), promotions=promotions)
    metrics = dict(unique_nontrivial=len(unique), calls_to_first=first,
                   redundant_questions=redundant, false_claims=len(counterexamples), refuted=refuted)
    passed = complete and (not claims if case == 'null' else all(matches.values()))
    return dict(case=case, passed=passed, scope='exhaustive' if complete else 'sampled',
                training_scope='sampled', counts=counts, matches=matches, claims=claims,
                counterexamples=counterexamples, metrics=metrics)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=CASES)
    parser.add_argument('frozen', type=Path)
    args = parser.parse_args()
    frozen = json.loads(args.frozen.read_text(encoding='utf-8'))
    print(json.dumps(score(frozen, list(validation(args.case)), args.case),
                     sort_keys=True, separators=(',', ':')))
