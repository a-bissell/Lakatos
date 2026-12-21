"""Raw packet protocol checks using development and tiny toy packets."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

from tools import packet_universes as worlds


@pytest.mark.parametrize('case', worlds.CASES)
def test_cli_replays_only_raw_development_pairs(case):
    rows = worlds.development(case, 17)
    cli = Path(worlds.__file__).resolve()
    data = subprocess.check_output([sys.executable, '-I', '-S', str(cli), case, '17'])
    assert json.loads(data) == rows
    assert rows != worlds.development(case, 18)
    assert sorted(len(r['before']) for r in rows) == [worlds.PILES[case]**k for k in (3, 4, 5)]
    used = set()
    for row in rows:
        assert row.keys() == {'before', 'after'}
        before, after = row['before'], row['after']
        assert all(type(label) is str and label for label in before)
        assert len(set(before)) == len(before) == len(after)
        assert set(before) == set(after)
        assert used.isdisjoint(before)
        used.update(before)
        assert after == worlds.step(case, before)


@pytest.mark.parametrize('case', ('two', 'three'))
def test_relabeling_preserves_order_and_correspondence(case):
    original = worlds.development(case, 31)
    renamed = worlds.development(case + '-renamed', 31)
    for row, other in zip(original, reversed(renamed)):
        assert set(row['before']).isdisjoint(other['before'])
        rename = dict(zip(row['before'], other['before']))
        assert [rename[x] for x in row['after']] == other['after']


def test_face_down_deal_and_distinct_negative_control():
    packet = list('abcdefg')
    assert worlds.step('two', packet) == list('gecafdb')
    assert worlds.step('three', packet) == list('gdaebfc')
    assert worlds.negative(packet) == list('bacdefg')
    assert packet == list('abcdefg')
    with pytest.raises(ValueError):
        worlds.negative(['only'])
