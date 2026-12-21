"""Exercise public protocols on development and reduced domains only."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

import pytest

from tools import action_universes as worlds


@pytest.mark.parametrize('case', worlds.CASES)
def test_raw_seeded_protocol_and_replay(case):
    rows = worlds.development(case, 61)
    assert len(rows) == len({json.dumps(row) for row in rows}) == 64
    assert rows != worlds.development(case, 62)
    cli = Path(worlds.__file__).resolve()
    data = subprocess.check_output([sys.executable, '-I', '-S', str(cli), case, '61'])
    assert json.loads(data) == rows
    for row in rows:
        assert row.keys() == {'before', 'after', 'action'}
        before, after = row['before'], row['after']
        assert before.keys() == after.keys() == {'items', 'relation'}
        assert before['items'] == after['items']
        assert len(set(before['items'])) == (4 if case == 'synthetic' else 6)
        for pairs in (before['relation'], after['relation'], row['action']):
            assert len(pairs) == len(set(map(tuple, pairs)))
            assert all(x in before['items'] and [y, x] in pairs for x, y in pairs)
        left, right = set(map(tuple, before['relation'])), set(map(tuple, after['relation']))
        action = set(map(tuple, row['action']))
        assert left ^ action == right and right ^ action == left
        if case == 'null':
            assert not left and not action
        elif case in ('switch', 'renamed'):
            assert all(x != y for x, y in left | right)
            removed = Counter(x for x, _ in left - right)
            added = Counter(x for x, _ in right - left)
            assert removed == added and len(removed) == 4 and set(removed.values()) == {1}


def test_relabel_and_reorder_all_raw_components():
    rows = worlds.development('switch', 17)
    others = worlds.development('renamed', 17)
    rename = dict(zip(worlds.LABELS, worlds.ALIASES))

    def remap(pairs):
        return [[rename[x], rename[y]] for x, y in reversed(pairs)]

    for row, other in zip(rows, reversed(others)):
        for key in ('before', 'after'):
            assert other[key]['items'] == [rename[x] for x in reversed(row[key]['items'])]
            assert other[key]['relation'] == remap(row[key]['relation'])
        assert other['action'] == remap(row['action'])


def test_synthetic_development_has_varying_positive_cases_and_exclusions():
    positive = []
    for row in worlds.development('synthetic', 29):
        left, right = row['before']['relation'], row['after']['relation']
        loops = [x for x, y in left if x == y]
        if loops:
            assert len(loops) == 1 and all(loops[0] not in pair for pair in row['action'])
            assert abs(len(left) - len(right)) == 2
        else:
            assert len(left) == len(right) and len(row['action']) == 4
            positive.append(len(left))
    assert len(positive) == 32 and len(set(positive)) > 1


@pytest.mark.parametrize('case, size', [
    ('switch', 24), ('renamed', 24), ('synthetic', 1248), ('null', 1)])
def test_bounded_cover_rejects_missing_duplicated_or_corrupt_transitions(monkeypatch, case, size):
    monkeypatch.setattr(worlds, 'SWITCH_ORDERS', range(1, 5))
    monkeypatch.setattr(worlds, 'SYNTHETIC_ORDER', 4)
    monkeypatch.setattr(worlds, 'NULL_ORDER', 2)
    monkeypatch.setitem(worlds.VALIDATION_COUNTS, case, size)
    rows = list(worlds.validation(case))
    assert len(rows) == size and worlds.validate_coverage(case, reversed(rows))
    assert not worlds.validate_coverage(case, rows[:-1])
    if size > 1:
        assert not worlds.validate_coverage(case, rows[1:] + [rows[-1]])
    first = deepcopy(rows[0])
    first['action'].append(first['before']['items'][:2])
    assert not worlds.validate_coverage(case, [first] + rows[1:])
    first = deepcopy(rows[0])
    first['before']['items'][0] = 'unseen'
    assert not worlds.validate_coverage(case, [first] + rows[1:])


def test_partial_inputs_skip_cover_generation(monkeypatch):
    monkeypatch.setattr(worlds, '_expected', lambda _: pytest.fail('unexpected validation'))
    for case in worlds.CASES:
        assert not worlds.validate_coverage(case, worlds.development(case, 17))
