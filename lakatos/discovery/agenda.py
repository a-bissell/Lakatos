"""Typed action questions and deterministic scheduling on development observations."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from random import Random
from types import MappingProxyType
from typing import Mapping, Optional


KINDS = ('conservation', 'dependence', 'sensitivity', 'periodicity', 'conditional_repair')
WEIGHTS = dict(compression=.24, prediction=.24, surprise=.14, coverage=.12,
               reuse=.12, nontriviality=.14, cost=-.12)
EXPLORATION_INTERVAL = 5


def _reference(value):
    if type(value) is not int or value < 0:
        raise ValueError('invalid concept id')


@dataclass(frozen=True)
class Question:
    """A closed set of schemas. A null right operand denotes the integer zero."""
    kind: str
    target: int
    other: Optional[int] = None
    period: Optional[int] = None
    predicate: Optional[Mapping[str, object]] = None

    def __post_init__(self):
        if type(self.kind) is not str or self.kind not in KINDS:
            raise ValueError('unknown question kind')
        _reference(self.target)
        for name, kind in (('other', 'dependence'), ('period', 'periodicity'),
                           ('predicate', 'conditional_repair')):
            if (getattr(self, name) is not None) != (self.kind == kind):
                raise ValueError('unexpected or missing ' + name)
        if self.other is not None:
            _reference(self.other)
        if self.period is not None and (type(self.period) is not int or self.period <= 1):
            raise ValueError('period must be an integer greater than one')
        p = self.predicate
        if p is not None:
            if (type(p) is not dict or any(type(k) is not str for k in p)
                    or p.keys() != {'left', 'op', 'right'} or type(p['op']) is not str
                    or p['op'] not in ('eq', 'ne', 'lt')):
                raise ValueError('invalid predicate')
            _reference(p['left'])
            if p['right'] is not None:
                _reference(p['right'])
            object.__setattr__(self, 'predicate', MappingProxyType(dict(p)))

    def validate(self, arities: dict[int, int]) -> 'Question':
        def arity(cid):
            value = arities.get(cid)
            if type(value) is not int or value < 0:
                raise ValueError('unknown concept or invalid arity')
            return value

        target = arity(self.target)
        if self.other is not None:
            if arity(self.other) != target:
                raise ValueError('dependence requires matching arities')
        elif target not in (0, 1):
            raise ValueError('expected a scalar or unary target')
        if self.predicate is not None:
            for side in ('left', 'right'):
                operand = self.predicate[side]
                if operand is not None and arity(operand) != 0:
                    raise ValueError('predicate operands must be scalars')
        return self

    def data(self) -> dict:
        row = dict(kind=self.kind, target=self.target)
        if self.other is not None:
            row['other'] = self.other
        if self.period is not None:
            row['period'] = self.period
        if self.predicate is not None:
            row['predicate'] = dict(self.predicate)
        return row

    def __hash__(self):
        p = self.predicate
        return hash((self.kind, self.target, self.other, self.period,
                     None if p is None else (p['left'], p['op'], p['right'])))


def assess(question: Question, before: list[tuple], after: list[tuple], cost: int,
           max_cost: int, reuse: float, duplicate: bool = False,
           mask: Optional[list[bool]] = None) -> dict:
    """Score an aligned development trace. A row is one action, even for a vector.

    For dependence, the caller fits predictions on the prefix only. For
    periodicity the caller supplies observations after the full action cycle.
    Split before filtering so a condition cannot move examples into training.
    """
    n = len(before)
    if (type(cost) is not int or cost < 0 or type(max_cost) is not int or max_cost <= 0
            or type(reuse) not in (float, int) or not 0 <= reuse <= 1
            or type(duplicate) is not bool):
        raise ValueError('invalid score inputs')
    if mask is None and question.predicate is not None:
        raise ValueError('conditional question requires a mask')
    if mask is None:
        mask = [True] * n
    if n != len(after) or n != len(mask) or any(type(flag) is not bool for flag in mask):
        raise ValueError('unaligned development trace')

    fit = changes = held_out = held_out_hits = 0
    values = Counter()
    inputs = (int, Fraction) if question.kind == 'dependence' else (int,)
    for i, (x, y, eligible) in enumerate(zip(before, after, mask)):
        if (type(x) is not tuple or type(y) is not tuple or len(x) != len(y)
                or any(type(v) not in inputs for v in x) or any(type(v) is not int for v in y)):
            raise ValueError('misaligned action vectors')
        if not eligible or not y:
            continue
        if i < 3*n//4:
            fit += 1
            changes += x != y
            values.update(y)
            if question.kind != 'dependence':
                values.update(x)
        else:
            held_out += 1
            held_out_hits += (x != y) == (question.kind == 'sensitivity')

    hits = changes if question.kind == 'sensitivity' else fit - changes
    support = fit + held_out
    # Compress one truth bit per fit row by listing the exceptions. Encode
    # the count in ceil(log2(fit+1)) bits, then fixed-width row positions.
    bits = fit.bit_length() + (fit - hits) * max(0, fit-1).bit_length()
    count = sum(values.values())
    components = dict(
        compression=max(0., 1 - bits/fit) if fit else 0.,
        prediction=held_out_hits/held_out if held_out else 0.,
        surprise=changes/fit if fit else 0.,
        coverage=support/n if n else 0.,
        reuse=float(reuse),
        # Probability two sampled target values differ.
        nontriviality=1 - sum(v*v for v in values.values()) / (count*count) if count else 0.,
        cost=min(cost, max_cost)/max_cost)

    p = question.predicate
    identity = question.target == question.other or (p is not None and p['left'] == p['right'])
    # A single exception or a tail of at most 5% is weak evidence for
    # a separate rule. A conditional also needs observed exclusions.
    tiny = (0 < support <= max(1, n//20) or 0 < fit - hits <= max(1, fit//20)
            or (p is not None and n - sum(mask) <= max(1, n//20)))
    penalties = dict(constant=.8 if len(values) == 1 else 0.,
                     identity=1. if identity else 0.,
                     duplicate=.8 if duplicate else 0.,
                     empty=1. if not support else 0.,
                     tiny=.2 if tiny else 0.)
    score = sum(w * components[name] for name, w in WEIGHTS.items()) - sum(penalties.values())
    return dict(score=max(0., score), components=components, penalties=penalties,
                support=support, hits=hits + held_out_hits, held_out=held_out,
                held_out_hits=held_out_hits)


class Agenda:
    """Select one pending index, leaving the queue and its budget with the caller."""

    def __init__(self, policy: str, seed: int):
        if policy not in ('agenda', 'random', 'cost') or type(seed) is not int:
            raise ValueError('invalid scheduling policy or seed')
        self.policy = policy
        self._rng = Random(seed)
        self._selections = 0

    def choose(self, options: list[dict]) -> tuple[int, bool]:
        if not options:
            raise ValueError('no pending questions')
        self._selections += 1
        if self.policy == 'cost':
            return min(range(len(options)), key=lambda i: options[i]['cost']), False
        if self.policy == 'random' or self._selections % EXPLORATION_INTERVAL == 0:
            return self._rng.randrange(len(options)), True
        return max(range(len(options)), key=lambda i: options[i]['score']), False
