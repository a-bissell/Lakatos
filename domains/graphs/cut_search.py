"""Synthesize equal-weight cut mixtures with a degree correction.

The search is given the legal edit and the certificate language. No graph
samples, candidate palette, correction factor or closed form are inputs.
"""
from fractions import Fraction
from itertools import combinations_with_replacement

from .recurrence import SWITCH


def responses():
    old, new = SWITCH
    def incident(mask, edge):
        return all(mask >> v & 1 for v in edge)
    return [sum(incident(mask, e) for e in new) - sum(incident(mask, e) for e in old)
            for mask in range(16)]


def synthesize(limit=2):
    """Find the smallest palette length, then a feasible breakpoint charge."""
    score = responses()
    reservable = [x for x in range(16) if score[x]]
    for width in range(1, limit+1):
        # Loop pairs x=x at positive and negative labels pin the charge
        # if both bounds agree. Otherwise all linear breakpoints suffice.
        charges = {Fraction(width*v-paid, width*denom)
                   for v in set(score) for paid in range(width+1)
                   for denom in (-2, -1, 1, 2)}
        for charge in sorted(charges):
            def need(x, y):
                return width*(score[x & y] - charge*(score[x]+score[y]))

            if any(need(x, x) > 0 for x in range(16)):
                continue
            if any(score[x & y] - charge*score[x] > 1
                   for x in range(16) for y in reservable):
                continue
            lower = [[need(x, y) for y in range(16)] for x in range(16)]

            def extend(assigned, domains):
                if not domains:
                    return [assigned[i] for i in range(16)]
                x = min(domains, key=lambda i: (len(domains[i]), -abs(score[i]), i))
                for value in domains[x]:
                    rest = {y: [w for w in colors if (w ^ value).bit_count() >= lower[x][y]]
                            for y, colors in domains.items() if y != x}
                    if all(rest.values()):
                        answer = extend({**assigned, x: value}, rest)
                        if answer is not None:
                            return answer
                return None

            colors = extend({}, {i: range(1 << width) for i in range(16)})
            if colors is not None:
                return width, charge, colors
    return None


def verify(width, charge, colors):
    """Replay with direct mask indicators, including four reserved types."""
    if width < 1 or len(colors) != 16 or any(not 0 <= c < 1 << width for c in colors):
        raise ValueError('invalid palette')

    def sign(mask):
        return int(mask in (5, 10)) - int(mask in (3, 12))

    kinds = [(x, False) for x in range(16)] + [(x, True) for x in (3, 5, 10, 12)]
    total = 0
    for (x, a), (y, b) in combinations_with_replacement(kinds, 2):
        paid = sum(a or b or ((colors[x] >> i) & 1) != ((colors[y] >> i) & 1)
                   for i in range(width))
        balance = (0 if a else sign(x)) + (0 if b else sign(y))
        if Fraction(paid, width) + charge*balance < sign(x & y):
            raise ValueError(f'broken pair inequality for {(x, a)}, {(y, b)}')
        total += 1
    return total


if __name__ == '__main__':
    cert = synthesize()
    print(cert, 'pair types checked', verify(*cert))
