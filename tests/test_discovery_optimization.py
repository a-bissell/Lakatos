"""An exhaustive finite control independent of the public scoring split."""
from itertools import product
import json

import pytest

from lakatos.discovery.grammar import enumerate_integers
from lakatos.discovery.language import Expr, Relation, parse, prepare, substitute
from lakatos.discovery.normal import fuel_bound, normal_key
from lakatos.discovery.search import Limits, discover
from tools import discover as driver


def tiny():
    # Every directed relation on zero, one or two fixed atoms, including loops.
    for atoms in ([], ['u'], ['u', 'v']):
        pairs = list(product(atoms, repeat=2))
        for mask in range(1 << len(pairs)):
            yield dict(items=atoms, relation=[list(pair) for bit, pair in enumerate(pairs)
                                             if mask & (1 << bit)])


def test_exact_keys_preserve_scope_and_noncommutative_order():
    x, y = Expr('var', index=0), Expr('var', index=1)
    xy, yx = Expr('rel', (x, y)), Expr('rel', (y, x))
    assert normal_key(xy, 2) != normal_key(yx, 2)
    assert normal_key(xy, 2) != normal_key(xy, 3)
    for op, left, right in [('eq', x, y), ('and', xy, yx)]:
        assert normal_key(Expr(op, (left, right)), 2) == normal_key(Expr(op, (right, left)), 2)
    # Rename the free parameter, then bind it back. The local index isn't renamed.
    outer = parse('["filter",["items"],["rel",["var",0],["var",1]]]', 1)
    renamed = substitute(outer, 0, y)
    assert normal_key(outer, 1) == normal_key(substitute(renamed, 1, x), 1)
    assert normal_key(outer, 2) != normal_key(renamed, 2)
    with pytest.raises(ValueError):
        normal_key(renamed, 1)


@pytest.mark.parametrize('pairs', [True, False])
def test_typed_join_preserves_every_tree_and_order(pairs):
    counters = {}
    assert list(enumerate_integers(10, pairs)) == list(
        enumerate_integers(10, pairs, counters=counters))
    assert counters['cost_pruned'] > 0
    assert (counters['type_pruned'] > 0) == pairs


def test_complete_behavior_frontier_and_actual_call_counts(monkeypatch):
    from lakatos.discovery import search

    calls = 0

    def observed_prepare(*args, **kwargs):
        apply = prepare(*args, **kwargs)

        def observe(*args):
            nonlocal calls
            calls += 1
            return apply(*args)
        return observe

    monkeypatch.setattr(search, 'prepare', observed_prepare)
    states = list(tiny())
    assert len(states) == 19
    runs = []
    for strategy in ('baseline', 'optimized'):
        calls = 0
        events = list(discover(states, Limits(), strategy=strategy))
        assert events[-1]['event'] == 'complete'
        stats = events[-1]['stats']
        assert stats['evaluations'] == calls
        assert stats['explored'] == stats['evaluated'] + stats['pruned'] + stats['merged']
        assert stats['candidates'] == stats['explored'] + stats['questions'] + stats['macro_programs']
        rows = {r['id']: r for r in events if r['event'] == 'concept'}
        for row in rows.values():
            if 'exact_alias_of' in row:
                first = rows[row['exact_alias_of']]
                assert 'exact_alias_of' not in first and first['values'] == row['values']
                keys = [normal_key(parse(json.dumps(x['ast']), x['arity']), x['arity'])
                        for x in (first, row)]
                assert keys[0] == keys[1]
        # Count only programs actually evaluated, even in the optimized arm.
        frontier = {}
        for row in rows.values():
            if 'exact_alias_of' not in row:
                for depth in range(row['depth'], Limits().depth + 1):
                    key = (depth, row['arity'], tuple(row['values']))
                    frontier[key] = min(row['cost'], frontier.get(key, row['cost']))
        runs.append((frontier, stats))
    assert runs[0][0] == runs[1][0]
    assert runs[0][1]['merged'] == 0 and runs[1][1]['merged'] > 0
    assert runs[1][1]['evaluations'] < runs[0][1]['evaluations']
    groups = events[-1]['fingerprints']
    assert groups['scope'] == 'sampled'
    for field in ('pilot_groups', 'final_groups'):
        all_ids = [cid for group in groups[field]
                   for cid in (group['representative'], *group['shadows'])]
        assert sorted(all_ids) == sorted(i for i, row in rows.items() if 'exact_alias_of' not in row)


def test_fuel_short_circuit_and_budget_guards():
    states = [Relation.from_data(raw) for raw in tiny()]
    for arity, tree in enumerate_integers(10, True):
        state = states[-1]
        apply = prepare(tree, arity, max_steps=fuel_bound(tree, len(state.items)))
        apply(state, ('u',) * arity)
    for steps in (1, 6, 11, 14, 20, 30):
        results = []
        for strategy in ('baseline', 'optimized'):
            last = list(discover(list(tiny()), Limits(steps=steps), strategy=strategy))[-1]
            results.append((last['event'], last.get('reason'), last['stats']['explored']))
        assert results[0] == results[1]
    total = list(discover(list(tiny()), Limits(), strategy='optimized'))[-1]['stats']['candidates']
    last = list(discover(list(tiny()), Limits(candidates=total-1), strategy='optimized'))[-1]
    assert last['event'] == 'incomplete' and last['reason'] == 'candidates'
    assert not last.get('promotions') and last['stats']['candidates'] == total-1


def test_replay_with_observably_distinct_python_hash_seeds(tmp_path):
    snapshot = driver.revision()
    a, b = [driver.Run(tmp_path / str(seed), 'unrelated', driver.PRESETS['smoke'],
                       snapshot, 'optimized', seed) for seed in (17, 79)]
    for run in (a, b):
        run.train()
    assert a.metrics['learn']['hash_probe'] != b.metrics['learn']['hash_probe']
    assert all(a.files[k] == b.files[k] for k in ('training.json', 'events.jsonl', 'frozen.json'))
    assert a.files['manifest.json'] != b.files['manifest.json']
