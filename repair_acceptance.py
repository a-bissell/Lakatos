"""Record or replay the Phase 3 ledger. The learner never sees these tests."""
import argparse
import json
from itertools import permutations
from pathlib import Path

from gather_repair import NAMES, ORDERS, learn, subgroups
from lakatos.protocols import exhaustive
from lakatos.refuter import Conjecture, refute
from lakatos.repair import repair_domain
from restricted_acceptance import score, sign

LEDGER = Path(__file__).parent / 'experiments' / 'gather-repair.json'


def reference(name, m):
    # Independent digit arithmetic, with the Vandermonde sign for triples.
    n = 4**m
    if name == NAMES[0]:
        return {(p,): bin(p).count('1') % 2 for p in range(n)}
    kind = {NAMES[1]: 'reversal', NAMES[2]: 'cyclic', NAMES[3]: 'even'}[name]
    return {ps: score(ps, m, 4, kind)
            for ps in permutations(range(n), 3 if kind == 'even' else 2)}


def destination(n, order):
    return [(order.index(p % 4) + 1) * (n // 4) - 1 - p // 4 for p in range(n)]


def expected():
    cycle = set(range(4))
    return [
        {i for i, o in enumerate(ORDERS) if {o[0], o[3]} == {0, 3}},
        {0, 23},
        {i for i, o in enumerate(ORDERS)
         if all((o[(j+1) % 4] - o[j]) % 4 in (1, 3) for j in cycle)},
        {i for i, o in enumerate(ORDERS) if sign(o) == 1},
    ]


def check_history(run, values):
    blocked = set()
    seen = set()
    for entry in run['history']:
        domain = tuple(entry['choices'])
        assert domain not in seen and blocked.isdisjoint(domain)
        seen.add(domain)
        if 'excluded' not in entry:
            continue
        failures = [(entry['excluded'], entry['witness'])]
        failures.extend((f['choice'], f['witness']) for f in entry.get('additional_failures', []))
        for i, witness in failures:
            assert i not in blocked and tuple(witness['order']) == ORDERS[i]
            ps = tuple(witness['positions'])
            dest = destination(16, ORDERS[i])
            after = values[tuple(dest[p] for p in ps)]
            assert values[ps] == witness['before'] != witness['after'] == after
            blocked.add(i)


def retest(run, control):
    name = run['name']
    allowed = set(run['selected'])
    tests = []

    @exhaustive
    def instance(m):
        n = 4**m
        values = reference(name, m)
        if m == 2:
            check_history(run, values)
            check_history(control, values)
        cases = 0
        excluded = []
        for i, order in enumerate(ORDERS):
            dest = destination(n, order)
            for ps, before in values.items():
                cases += 1
                after = values[tuple(dest[p] for p in ps)]
                if before != after:
                    witness = dict(choice=i, positions=list(ps), before=before, after=after)
                    if i in allowed:
                        return False, witness, cases
                    excluded.append(witness)
                    break
            else:
                if i not in allowed:
                    return False, dict(missed=i), cases
        tests.append(dict(cards=n, cases=cases, excluded=excluded))
        return True, None, cases

    claim = Conjecture(name, 'selected orders are exactly the preserving orders',
                       instance, lambda m: 4**m, [(2,)], beyond=[(3,)])
    verdict = refute(claim, verbose=False)
    assert verdict['status'] == 'ROBUST_CONJECTURE', verdict
    return dict(status=verdict['status'], scope=verdict['scope'], tests=tests)


def controls():
    space = {frozenset([0, 1]): [], frozenset([0]): []}
    def test(i):
        return i == 0, i, 1
    assert repair_domain('budget', test, space, max_repairs=0)['stop'] == 'BUDGET_EXHAUSTED'
    assert repair_domain('empty', lambda i: (False, i, 1), space,
                         require_exact=False)['stop'] == 'NO_CONSISTENT_DOMAIN'
    sampled = repair_domain('sampled', test, space)
    assert sampled['stop'] == 'INCONCLUSIVE_SCOPE'
    assert sampled['history'][-1]['scope'] == 'sampled'
    assert sampled['history'][-1]['status'] == 'CANDIDATE'


def experiment():
    controls()
    groups = subgroups()
    assert len(groups) == 30
    control, runs = learn(replay=False), learn()
    assert control[1]['stop'] == 'BUDGET_EXHAUSTED'
    results = []
    for run, baseline, target in zip(runs, control, expected()):
        # Validate the new coverage field before comparing the original ledger.
        for trial in (run, baseline):
            if trial['stop'] == 'SURVIVED':
                coverage = trial.pop('coverage')
                assert not coverage['omitted'] and set(coverage['valid']) == target
        assert run['history'][0]['choices'] == list(range(24))
        assert run['history'][0]['status'] == 'REFUTED'
        assert run['stop'] == 'SURVIVED' and set(run['selected']) == target
        result = retest(run, baseline)
        results.append(dict(control=baseline, learned=run, independent=result))
        print(run['name'], 'control', baseline['stop'], len(baseline['history'])-1,
              'repairs', len(run['history'])-1, 'orders', len(target),
              result['status'], [t['cases'] for t in result['tests']])
    assert len(results) == 4
    return dict(orders=[list(o) for o in ORDERS], training_cards=16, results=results)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', action='store_true', help='write a new ledger')
    args = parser.parse_args()
    report = experiment()
    if args.record:
        with LEDGER.open('x', encoding='utf-8') as stream:
            json.dump(report, stream, indent=2)
            stream.write('\n')
    else:
        assert json.loads(LEDGER.read_text(encoding='utf-8')) == report, 'replay diverged'
        print('GATHER REPAIR REPLAY PASS')
