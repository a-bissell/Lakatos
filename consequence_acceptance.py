"""Oracle controls and isolated weighted / modular pilot comparisons."""
from copy import copy
from time import perf_counter

import invariants as inv
from novelty_oracle import classify, SuppressedLog


def oracle_controls():
    triples = [pair for pair in inv.pilot(triples=True)[0] if pair[0].arity == 3]
    assert len(triples) == 1
    cand = inv.candidates(triples)[0].oracle_view()
    log = SuppressedLog()
    hit = classify(cand, log)
    assert hit['verdict'] == 'MATCHED' and hit['family'] == 'LibraryInvariant'
    print(hit['witness'])
    for field, value, expected in [
        ('sample_scope', 'partial', 'ABSTAIN'),
        ('transport', 'fixed', 'NOT_MATCHED'),
        ('transport', 'cycle-right', 'NOT_MATCHED'),
        ('N', 26, 'NOT_MATCHED'),
        ('N', 2, 'NOT_MATCHED'),
        ('radix', 1, 'NOT_MATCHED'),
        ('quantity', lambda ps: (99,) if ps == (26, 25, 24)
         else cand.quantity(ps), 'NOT_MATCHED'),
    ]:
        bad = copy(cand)
        setattr(bad, field, value)
        assert classify(bad, log)['verdict'] == expected, field
        print(field, expected)


def compare():
    base = {q.name for q in inv.quantities()}
    for name, options in [('baseline', {}), ('weighted', dict(weighted=True)),
                          ('modular', dict(modular=True))]:
        start = perf_counter()
        kept, report = inv.pilot(**options)
        print(name, report, f'pilot seconds={perf_counter()-start:.4f}')
        assert [(q.name, t) for q, t in kept] == [
            ('pair digit-equal tuple (lens=radix)', 'cycle-left')]
        tested = 0
        for q, t in inv.claims(**options):
            if q.name in base:
                continue
            if not all(inv.claim_holds(q, t, b**m, b, inv.all_orders(b))[0]
                       for m, b in inv.PILOT):
                continue
            # Revisit even the pilot duplicates before discarding them.
            cases = 0
            for m, b, rounds in [(4, 2, 2), (3, 3, 1), (2, 4, 1)]:
                ok, witness, n, _ = inv.claim_holds(
                    q, t, b**m, b, inv.all_orders(b), rounds)
                assert ok, witness
                cases += n
                cand = inv.candidates([(q, t)], oracle_ref=(m, b))[0].oracle_view()
                assert classify(cand, SuppressedLog()).get('family') == 'LibraryInvariant'
            print(q.name, t, cases, 'LibraryInvariant')
            tested += 1
        assert tested == {'baseline': 0, 'weighted': 1, 'modular': 6}[name]


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    oracle_controls()
    assert inv.weighted_profile((1, 2, 3), 5) == (14, 11, 11)
    compare()
    print('CONSEQUENCE ACCEPTANCE PASS')
