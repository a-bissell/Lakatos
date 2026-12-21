from fractions import Fraction
from types import SimpleNamespace

import pytest

from domains.graphs.cut_search import synthesize, verify
from lakatos import (Conjecture, RecognizerSet, SuppressedLog, classify,
                     exhaustive, refute)


@pytest.mark.parametrize('tag,status,scope', [
    (False, 'ROBUST_SAMPLED', 'sampled'),
    (True, 'ROBUST_CONJECTURE', 'exhaustive'),
])
def test_scope(tag, status, scope):
    def check(n):
        return all(i < n for i in range(n)), None, n

    claim = Conjecture(name='range', claim='upper bound',
                       instance_test=exhaustive(check) if tag else check,
                       scale=int, inspiring=[(2,)], beyond=[(10,)])
    result = refute(claim, verbose=False)
    assert (result['status'], result['scope']) == (status, scope)
    assert result['max_scale'] == 10


def test_cut_certificate():
    width, charge, colors = synthesize()
    assert (width, charge) == (2, Fraction(1, 2))
    assert verify(width, charge, colors) == 210
    with pytest.raises(ValueError, match='broken pair inequality'):
        verify(width, charge, [0] * 16)


def test_partial_graph_match():
    graph = SimpleNamespace(name='cycle', N=5, sample_scope='partial')
    rules = RecognizerSet([lambda _: dict(family='cycle', confidence='exact')], ['cycle'])
    log = SuppressedLog()
    result = classify(graph, rules, log)
    assert result['verdict'] == 'ABSTAIN' and log.review_queue()
    assert 'entire domain' in result['reason'] and 'card' not in result['reason']
