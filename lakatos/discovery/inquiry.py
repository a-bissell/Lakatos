"""Generate and attack questions about a sampled batch of reversible actions.

The whole batch is charged on receipt. All scheduling uses the pilot only.
The tail of the batch tests conditional repairs without another fitting pass.
"""
from collections import Counter
from fractions import Fraction
from itertools import chain, islice
import json
import operator
import sys

from lakatos.refuter import Conjecture, refute
from lakatos.repair import repair_domain
from lakatos.selection import select_experiment
from .agenda import Agenda, EXPLORATION_INTERVAL, KINDS, Question, WEIGHTS, assess
from .language import LimitError, PRIMITIVES, Relation
from .measurements import COMBINATIONS, enumerate_measurements, parse_measurement, prepare_measurement
from .search import _fit


COMPARE = dict(eq=operator.eq, ne=operator.ne, lt=operator.lt)
REGISTRY = dict(
    primitives={**{k: PRIMITIVES[k] for k in ('items', 'count', 'var', 'rel', 'and')},
                'combinations': COMBINATIONS},
    schemas=dict(conservation='M(s) == M(a(s)) for all arguments',
                 sensitivity='M(s) != M(a(s)) for some argument and action',
                 dependence='exact affine function of N(s) predicts M(a(s))',
                 periodicity='M(s) == M(a^k(s)), k from 2 through max_period, cost k',
                 conditional_repair='scalar guard on s implies conservation of M'),
    guards=dict(type='(int, int) -> bool', operations=list(COMPARE),
                semantics='Compare two scalar counts or a count to zero (empty bag size).',
                cost='sum of operand costs plus one, zero costs one',
                rationale='Partition by absence or relative frequency without identifying examples.',
                example='More vacant positions than applicants.'),
    action='toggle each supplied ordered pair, one query per serialized transition',
    weights=WEIGHTS, explore_every=EXPLORATION_INTERVAL,
    split='first 3/4 of pilot for fitting, last 1/4 for ranking, last 1/4 of batch for repair test',
    reuse='fraction of relation tests shared with other retained programs',
)
assert set(REGISTRY['schemas']) == set(KINDS)


def _parse(row):
    if type(row) is not dict or row.keys() != {'before', 'action', 'after'}:
        raise ValueError('expected only raw states and an action')
    a, b = (Relation.from_data(row[k]) for k in ('before', 'after'))
    delta = Relation.from_data(dict(items=list(a.items), relation=row['action']))
    if a.items != b.items or a.relation ^ delta.relation != b.relation:
        raise ValueError('invalid action replay')
    return a, b


def _equivariant(apply, states, values):
    # Adjacent swaps and reversal are probes, not a proof of invariance.
    for s, expected in zip(states, values):
        atoms = s.items
        swaps = (atoms[:i] + atoms[i:i+2][::-1] + atoms[i+2:]
                 for i in range(len(atoms)-1))
        for order in chain([atoms[::-1]], swaps):
            observed = apply(Relation(order, s.relation))
            if len(expected) > 1:
                by_atom = dict(zip(order, observed))
                observed = tuple(by_atom[x] for x in atoms)
            if observed != expected:
                return False
    return True


def _atoms(expr):
    if expr is None:
        return set()
    if expr.op == 'and':
        return _atoms(expr.args[0]) | _atoms(expr.args[1])
    return {expr}


def _columns(apply, pairs):
    return ([apply(a) for a, _ in pairs], [apply(b) for _, b in pairs])


def _predict(model, values):
    m, b = Fraction(model['slope']), Fraction(model['intercept'])
    return [tuple(m*x + b for x in row) for row in values]


def _line(source, target):
    # A line needs two independent inputs. Fit at the observed extremes
    # and leave the other rows to score and challenge the prediction.
    xs, ys = list(chain.from_iterable(source)), list(chain.from_iterable(target))
    indices = [xs.index(x) for x in (min(xs), max(xs))]
    return _fit([xs[i] for i in indices], [ys[i] for i in indices])


def _vary(values):
    return len(set(chain.from_iterable(values))) > 1


def _check_point(rows, i, before, after):
    for j, (x, y) in enumerate(zip(before, after)):
        if x != y:
            left = [str(v) if isinstance(v, Fraction) else v for v in before]
            return False, dict(index=i, transition=rows[i], argument=j,
                               before=left, after=list(after)), 1
    return True, None, 1


def _guards(ids):
    for i in ids:
        # No row identifiers or constants learned from example values.
        for j in [None, *ids]:
            for op in COMPARE:
                if i != j and (j is None or op == 'lt' or i < j):
                    yield dict(left=i, op=op, right=j)


def _description(m):
    """One token per charged node for repair_domain's length tie-break."""
    def tokens(e):
        yield e.op if e.index is None else ('var', e.index)
        for arg in e.args:
            yield from tokens(arg)

    if m is None:
        return [0]
    if m.predicate is None:
        return ['count', 'items']
    return ['count', 'combinations', *range(m.width), *tokens(m.predicate)]


def _plan(held, rivals):
    """Select a positive probe from pre-state masks only, before observing its outcome.

    For planning, each rival predicts conservation on its mask and change outside.
    A fitted conditional claim itself makes no assertion on excluded rows.
    """
    models = dict(guard=frozenset(held), always_change=frozenset(), **rivals)
    return select_experiment(models, ['development'], lambda _: 1,
                             lambda mask, _: mask, lambda _: held,
                             lambda mask, i: i in mask)


class _Search:
    def __init__(self, rows, limits, policy, seed, knowledge=None):
        if (any(type(n) is not int or n <= 0 for n in limits.values())
                or type(rows) is not list or not 4 <= limits['pilot'] <= 3*len(rows)//4):
            raise ValueError('invalid inquiry limits or batch')
        if len(rows) > limits['queries']:
            raise LimitError('queries')
        self.active = 'measurement_limit' in limits
        self.end = 3*len(rows)//4 if self.active else len(rows)
        self.imported = {}
        if knowledge is not None:
            if (not self.active or type(knowledge) is not list or
                    len(knowledge) > min(limits['measurement_limit'], limits['candidates'])):
                raise ValueError('invalid or excessive prior definitions')
            for data in knowledge:
                m = parse_measurement(data, limits['cost'], limits['depth'])
                if m in self.imported:
                    raise ValueError('duplicate prior definition')
                self.imported[m] = None
        self.pairs = [_parse(row) for row in rows]
        self.rows, self.limits = rows, limits
        self.agenda = Agenda(policy, seed)
        self.stats = dict(queries=len(rows), candidates=0, questions=0, measurements=0,
                          rejected=0, promotions=0, rounds=0)
        self.programs, self.arities, self.pilot, self.cache = {}, {}, {}, {}
        self.reuse = {}
        self.events = [dict(event='registry', registry=REGISTRY)]

    def candidate(self, event, **fields):
        if self.stats['candidates'] >= self.limits['candidates']:
            raise LimitError('candidates')
        self.stats['candidates'] += 1
        self.stats['rejected'] += int(event == 'rejected' or 'reason' in fields)
        self.events.append(dict(event=event, **fields))

    def measure(self):
        seen = {}
        pairs = self.pairs[:self.limits['pilot']]
        fit = 3*len(pairs)//4
        states = list(chain.from_iterable(pairs[:fit]))
        generated = enumerate_measurements(self.limits['cost'], self.limits['depth'])
        programs = chain(self.imported, (m for m in generated if m not in self.imported))
        for i, m in enumerate(islice(programs, self.limits.get('measurement_limit'))):
            apply = prepare_measurement(m, self.limits['steps'])
            before, after = _columns(apply, pairs)
            values = tuple(chain.from_iterable(zip(before[:fit], after[:fit])))
            key = m.arity, values
            info = dict(id=i, measurement=m.data(), cost=m.cost, depth=m.depth)
            if self.active:
                info['reused'] = m in self.imported
            if not _vary(values):
                info.update(reason='constant on fit')
            elif key in seen:
                info.update(reason='duplicate on fit', representative=seen[key])
            elif not _equivariant(apply, states, values):
                info.update(reason='order sensitive on fit')
            else:
                seen[key] = i
                self.programs[i] = m
                self.arities[i] = m.arity
                self.pilot[i] = before, after
                info.update(before=before, after=after)
            self.candidate('measurement', **info)
            self.stats['measurements'] += 1
        tests = {i: _atoms(m.predicate) for i, m in self.programs.items()}
        counts = Counter(chain.from_iterable(tests.values()))
        self.reuse = {i: sum(counts[x] > 1 for x in terms)/max(1, len(terms))
                      for i, terms in tests.items()}

    def columns(self, i):
        if i not in self.cache:
            apply = prepare_measurement(self.programs[i], self.limits['steps'])
            self.cache[i] = _columns(apply, self.pairs[:self.end])
        return self.cache[i]

    def offer(self, q, before, after, extra=0, duplicate=False, mask=None, parent=None, **fields):
        q.validate(self.arities)
        cost = self.programs[q.target].cost + extra
        scores = assess(q, before, after, cost, 2*self.limits['cost']+1,
                        self.reuse[q.target], duplicate, mask)
        option = dict(question=q.data(), cost=cost, duplicate=duplicate,
                      parent=parent, **scores, **fields)
        self.candidate('proposal', **option)
        return option

    def proposals(self):
        options = []
        for i, (before, after) in self.pilot.items():
            options.append(self.offer(Question('conservation', i), before, after))
            for k in range(2, self.limits['max_period']+1):
                # The raw toggle operation is its own inverse. Reduce the
                # composition before replay and flag these redundant schemas.
                q = Question('periodicity', i, period=k)
                options.append(self.offer(q, before, after if k % 2 else before, k,
                                          duplicate=True))
            cut = 3*len(before)//4
            for j, (source, _) in self.pilot.items():
                if i == j or self.arities[i] != self.arities[j]:
                    continue
                q = Question('dependence', i, other=j).validate(self.arities)
                model = _line(source[:cut], after[:cut])
                if 'reason' in model:
                    self.candidate('rejected', question=q.data(), **model)
                else:
                    options.append(self.offer(q, _predict(model, source), after,
                                              self.programs[j].cost+1, model=model))
        return options

    def record(self, option, status, witness=None, **evidence):
        qid = self.stats['questions']
        self.stats['questions'] += 1
        self.events.append(dict(event='question', id=qid, scope='sampled', calls=len(self.rows),
                                status=status, witness=witness, **option, **evidence))
        if status == 'supported':
            self.events.append(dict(event='promotion', parent=qid, scope='sampled',
                                    status='empirical'))
            self.stats['promotions'] += 1
        return qid

    def ask(self, option, exploration):
        q = Question(**option['question'])
        before, after = self.columns(q.target)
        if q.kind == 'periodicity':
            cycle = after if q.period % 2 else before
            self.record(option, 'abstained', exploration=exploration,
                        changes=sum(x != y for x, y in zip(before, cycle)),
                        reason='equivalent to one step' if q.period % 2 else 'action identity')
            return
        if q.kind == 'dependence':
            before = _predict(option['model'], self.columns(q.other)[0])

        def test(i):
            return _check_point(self.rows, i, before[i], after[i])

        cut = 3*self.limits['pilot']//4
        claim = Conjecture(q.kind, str(q.data()), test, lambda i: len(self.pairs[i][0].items),
                           [(i,) for i in range(cut)],
                           boundary=[(i,) for i in range(cut, self.end)], scope='sampled')
        result = refute(claim, verbose=False)
        witness = result['witness']
        parent = self.record(option, 'refuted' if witness else 'supported', witness,
                             verdict=result['status'], cases=result['cases'], exploration=exploration)
        if witness and q.kind == 'conservation':
            follow = self.offer(Question('sensitivity', q.target), *self.pilot[q.target],
                                parent=parent)
            changes = [i for i, (a, b) in enumerate(zip(before, after)) if a != b]
            child = self.record(follow, 'supported', witness, changes=changes, cases=self.end)
            self.repair(q.target, parent, test, witness['index'], child)

    def repair(self, target, parent, test, killed, child):
        cut = 3*len(self.rows)//4
        if killed >= cut:
            self.candidate('rejected', parent=parent, reason='witness outside repair fit')
            return
        before, after = self.columns(target)
        ids = [i for i, m in self.programs.items() if not m.arity][:self.limits['guards']]
        universe = frozenset(range(cut))
        hypotheses = {universe: 'unrestricted'}
        options = {}
        for predicate in _guards(ids):
            left, right = predicate['left'], predicate['right']
            op = COMPARE[predicate['op']]
            lhs = self.columns(left)[0]
            rhs = self.columns(right)[0] if right is not None else [(0,)]*len(lhs)
            mask = [op(x[0], y[0]) for x, y in zip(lhs, rhs)]
            domain = frozenset(i for i in range(cut) if mask[i])
            q = Question('conditional_repair', target, predicate=predicate).validate(self.arities)
            description = [predicate['op'], *_description(self.programs[left]),
                           *_description(self.programs.get(right))]
            cost = len(description)
            if killed in domain:
                reason = 'retains witness'
            elif 4*len(domain) < cut:
                reason = 'insufficient coverage'
            elif cut-len(domain) <= max(1, cut//20):
                reason = 'tiny exclusion'
            elif len({before[i] for i in domain}) < 2:
                reason = 'constant on positives'
            elif domain in options and options[domain]['cost'] <= self.programs[target].cost+cost:
                reason = 'duplicate guard on fit'
            else:
                options[domain] = self.offer(q, before[:cut], after[:cut], cost,
                                             mask=mask[:cut], parent=parent)
                hypotheses[domain] = description
                continue
            self.candidate('rejected', parent=parent, question=q.data(), reason=reason)
        result = repair_domain('conditional_repair', test, hypotheses, require_exact=False)
        if result['stop'] != 'SURVIVED':
            self.candidate('rejected', parent=parent, reason=result['stop'], repair=result)
            return
        selected = options[frozenset(result['selected'])]
        # The repair loop saw no test outcomes from the tail. Do not retry
        # based on a bad result there, even when another guard might fit.
        pre = {}
        for i in ids:
            apply = prepare_measurement(self.programs[i], self.limits['steps'])
            pre[i] = [apply(state)[0] for state, _ in self.pairs[cut:]]
        pre[None] = [0]*(len(self.rows)-cut)

        def eligible(predicate):
            op = COMPARE[predicate['op']]
            return [i for i, (x, y) in enumerate(zip(pre[predicate['left']],
                                                     pre[predicate['right']]), cut) if op(x, y)]

        held = eligible(selected['question']['predicate'])
        positives = len(result['selected']) + len(held)
        evidence = dict(repair=result, positives=positives, exclusions=len(self.rows)-positives)
        if self.active:
            evidence['follow_up'] = child
            if held:
                rivals = {'alternative_' + str(j): o['question']['predicate']
                          for j, o in enumerate(options.values()) if o is not selected}
                plan = _plan(held, {k: frozenset(eligible(p)) for k, p in rivals.items()})
                chosen = plan['choice']
                held.remove(chosen)
                held.insert(0, chosen)
                # Read only eligible outcomes, starting with the chosen probe.
                apply = prepare_measurement(self.programs[target], self.limits['steps'])

                def test(i):
                    left, right = map(apply, self.pairs[i])
                    if i == chosen:
                        evidence['observation'] = dict(
                            index=i, predictions=plan['predictions'], rivals=rivals,
                            worst_remaining=plan['worst_remaining'], transition=self.rows[i],
                            before=list(left), after=list(right), conserved=left == right)
                    return _check_point(self.rows, i, left, right)
        for i in held:
            ok, witness, _ = test(i)
            if not ok:
                self.record(selected, 'refuted', witness, **evidence)
                return
        if not held or 4*positives < len(self.rows):
            self.record(selected, 'abstained', reason='insufficient test support', **evidence)
        else:
            self.record(selected, 'supported', **evidence)

    def run(self):
        self.measure()
        pending = self.proposals()
        for _ in range(min(len(pending), self.limits['rounds'])):
            index, explore = self.agenda.choose(pending)
            self.ask(pending.pop(index), explore)
            self.stats['rounds'] += 1
        self.events.append(dict(event='complete', stats=self.stats))
        return self.events


def inquire(rows: list, limits: dict, policy: str, seed: int, *, knowledge=None) -> list[dict]:
    """Run a bounded development search. No evaluation labels or split identifiers."""
    return _Search(rows, limits, policy, seed, knowledge).run()


def main():
    try:
        events = inquire(**json.load(sys.stdin))
    except LimitError as exc:
        events = [dict(event='incomplete', reason=str(exc))]
    for event in events:
        print(json.dumps(event, separators=(',', ':'), sort_keys=True, allow_nan=False))
