"""Cross-radix validation. No target outcomes enter train()."""
import argparse
import json
from itertools import permutations
from pathlib import Path

from invariants import final_deck
from lakatos.affine_permutations import affine_fits, entries, instantiate, lift
from lakatos.permutation_words import evaluate
from radix_transfer import train

LEDGER = Path(__file__).parent / 'experiments' / 'radix-transfer.json'


def arithmetic_reset(order, width):
    """Find the cycles of the actual one-round position map.

    Returning after 2*width rounds requires every cycle length to divide
    2*width. Visit the whole packet even for rejected orders.
    """
    b = len(order)
    n = b**width
    offsets = [(order.index(i)+1)*(n//b)-1 for i in range(b)]
    seen = bytearray(n)
    ok = True
    for p in range(n):
        if seen[p]:
            continue
        x, length = p, 0
        while not seen[x]:
            seen[x] = 1
            length += 1
            x = offsets[x % b] - x//b
        assert x == p
        if (2*width) % length:
            ok = False
    return ok


def controls():
    # The same machinery must transfer identity and decline a non-affine map.
    assert instantiate(lift([((0, 1, 2, 3),)]), 7)[0][0] == tuple(range(7))
    assert lift([((1, 0, 2, 3),)]) is None
    assert lift([((3, 2, 1, 0),)], bound=0) is None


def experiment():
    model = train()
    # Earlier fit: distinguish a fixed-offset reflection with modular wrap.
    source = instantiate(model, 4)
    token, = set(t for word in source for t in word if t is not None)
    fixed, = [f for f in affine_fits(token) if f[1] == 0]
    rows = []
    for b in (4, 3, 5, 6):
        frozen = instantiate(model, b)
        wrapped = tuple(x % b for x in entries(fixed, b))
        assert sorted(wrapped) == list(range(b))
        alternate = [[None if t is None else wrapped for t in w] for w in source]
        orders = list(permutations(range(b)))
        for width in range(1, 7):
            idx = (width-1) % len(model)
            predictions = [evaluate(frozen[idx], o) for o in orders]
            control = [evaluate(alternate[idx], o) for o in orders]
            actual = [arithmetic_reset(o, width) for o in orders]
            assert predictions == actual, (b, width)
            if width <= 3:
                deck = list(range(b**width))
                for order, expected in zip(orders, actual):
                    assert (final_deck(len(deck), b, [order]*(2*width)) == deck) == expected
            errors = [o for o, guess, truth in zip(orders, control, actual) if guess != truth]
            if b == 4:
                assert not errors
            rows.append(dict(piles=b, width=width, cards=b**width, tested=len(orders),
                             restored=sum(actual), control_errors=len(errors),
                             first_control_error=next(iter(errors), None)))
        summary = rows[-6:]
        print('piles', b, 'tested', sum(r['tested'] for r in summary),
              'restoring', [r['restored'] for r in summary],
              'wrapped errors', [r['control_errors'] for r in summary])
        if b != 4:
            assert any(r['control_errors'] for r in summary)
    controls()
    return dict(training_piles=4, frozen_model=model, wrapped_control=fixed, rows=rows)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    data = json.dumps(experiment(), indent=2) + '\n'
    if args.record:
        with LEDGER.open('x', encoding='utf-8') as stream:
            stream.write(data)
    else:
        assert json.loads(data) == json.loads(LEDGER.read_text(encoding='utf-8'))
        print('CROSS-RADIX TRANSFER PASS')
