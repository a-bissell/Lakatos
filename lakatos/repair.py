"""Counterexample-guided repair of finite hypothesis domains."""
from itertools import groupby
from .refuter import Conjecture, refute
from .protocols import test_scope


def repair_domain(name, test, hypotheses, *, max_repairs=12, replay=None,
                  require_exact=True):
    """Learn a set of allowed integer choices from a ranked hypothesis space.

    hypotheses maps nonempty frozensets to descriptions (e.g. generators).
    First maximize coverage, then minimize description length. Every revision
    must keep validated positives and exclude all prior killing choices.
    Optional replay(choice, witness) tests one concrete counterexample,
    returning a fresh witness on failure and None otherwise.
    By default check for omitted valid choices before accepting a fit.
    Set require_exact=False only when a sufficient subset is acceptable.
    """
    if max_repairs < 0 or not hypotheses or any(not h for h in hypotheses):
        raise ValueError('Expected nonempty domains and a nonnegative budget')
    universe = frozenset().union(*hypotheses)
    if universe not in hypotheses:
        raise ValueError('Include the unrestricted claim')
    ranked = sorted(hypotheses, key=lambda h: (-len(h), len(hypotheses[h]), sorted(h)))
    positive, negative, seen = set(), set(), set()
    trace = []
    result = dict(name=name, budget=max_repairs, history=trace)

    def finish(candidate=None):
        if not require_exact:
            if candidate is None:
                return dict(result, stop='NO_CONSISTENT_DOMAIN')
            return dict(result, stop='SURVIVED', selected=sorted(candidate))
        if test_scope(test) != 'exhaustive':
            return dict(result, stop='INCONCLUSIVE_SCOPE')
        # Each previously excluded choice already has a concrete witness.
        # A replay pass alone never puts a choice in the positive set.
        valid = positive.union(candidate or ())
        checks = []
        for i in sorted(universe - valid - negative):
            ok, witness, cases = test(i)
            checks.append(dict(choice=i, holds=ok, cases=cases, witness=witness))
            if ok:
                valid.add(i)
        coverage = dict(valid=sorted(valid), checks=checks)
        if candidate is not None:
            coverage.update(proposed=sorted(candidate), omitted=sorted(valid - candidate))
        if not valid:
            return dict(result, stop='EMPTY_DOMAIN', coverage=coverage)
        if frozenset(valid) not in hypotheses:
            return dict(result, stop='OUTSIDE_VOCABULARY', coverage=coverage)
        if candidate != valid:
            # An exact domain would have outranked every strict subset.
            return dict(result, stop='INCONSISTENT_EVIDENCE', coverage=coverage)
        return dict(result, stop='SURVIVED', selected=sorted(valid), coverage=coverage)

    for step in range(max_repairs + 1):
        viable = [h for h in ranked if positive <= h and h.isdisjoint(negative)]
        if not viable:
            return finish()
        domain = viable[0]
        if domain in seen:
            return dict(result, stop='REPEATED_DOMAIN')
        seen.add(domain)
        choices = sorted(domain)
        claim = Conjecture(name, f'holds for choices {choices}', test,
                           lambda i: 1, [(choices[0],)],
                           boundary=[(i,) for i in choices[1:]])
        verdict = refute(claim, verbose=False)
        record = dict(step=step, choices=choices, description=hypotheses[domain],
                      alternatives=len(viable), status=verdict['status'],
                      scope=verdict['scope'], cases=verdict['cases'])
        trace.append(record)
        if 'killed_at' not in verdict:
            return finish(domain)
        killed, = verdict['killed_at']
        record.update(failure='CHOICE_COUNTEREXAMPLE', excluded=killed,
                      witness=verdict['witness'])
        negative.add(killed)
        if verdict['scope'] == 'exhaustive':
            positive.update(choices[:choices.index(killed)])
        if replay is not None:
            probes = sorted(universe - negative - positive)
            record.update(replay_cases=len(probes), additional_failures=[])
            for i in probes:
                witness = replay(i, verdict['witness'])
                if witness is not None:
                    negative.add(i)
                    record['additional_failures'].append(dict(choice=i, witness=witness))
    return dict(result, stop='BUDGET_EXHAUSTED')


def expand_domain(name, test, hypotheses, propose, **options):
    """Retry repair with successively richer, label-independent predicates.

    propose() yields (domain, description) in increasing description length.
    Only an exhaustive vocabulary miss triggers generation. Each round runs
    a fresh bounded repair, never inserting the observed solution as a rule.
    """
    space = dict(hypotheses)
    universe = frozenset().union(*space)
    rounds = []

    def attempt(length):
        run = repair_domain(name, test, space, **options)
        rounds.append(dict(length=length, vocabulary=len(space), run=run))
        return run['stop'] != 'OUTSIDE_VOCABULARY'

    if not attempt(0):
        for length, batch in groupby(propose(), key=lambda pair: len(pair[1])):
            before = len(space)
            for domain, expression in batch:
                if not domain or not domain <= universe:
                    raise ValueError('Predicate outside the finite universe')
                space.setdefault(domain, expression)
            if len(space) > before and attempt(length):
                break
    return rounds
