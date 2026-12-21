"""Lift finite permutations to affine expressions in the alphabet size."""
from itertools import product


def entries(coefficients, degree):
    a, c, d = coefficients
    return tuple(a*i + c*degree + d for i in range(degree))


def affine_fits(permutation, bound=4):
    """Enumerate integer affine descriptions using only the source alphabet."""
    n = len(permutation)
    if n < 2 or sorted(permutation) != list(range(n)) or bound < 0:
        raise ValueError('Expected a permutation of degree >= 2 and a nonnegative bound')
    return [abc for abc in product(range(-bound, bound+1), repeat=3)
            if entries(abc, n) == tuple(permutation)]


def universal(coefficients):
    """Certify an ordinary integer affine permutation for every degree >= 2.

    Consecutive outputs must be one apart. Their sum must equal the
    sum of the input indices. Compare coefficients after dividing both
    sums by degree and doubling to avoid rational arithmetic.
    """
    a, c, d = coefficients
    return abs(a) == 1 and a + 2*c == 1 and 2*d - a == -1


def lift(words, bound=4):
    """Replace each constant by a unique size-independent expression or abstain."""
    fits = {}
    for word in words:
        for token in word:
            if token is None or token in fits:
                continue
            candidates = [f for f in affine_fits(token, bound) if universal(f)]
            if len(candidates) != 1:
                return None
            fits[token] = candidates[0]
    return tuple(tuple(None if x is None else fits[x] for x in w) for w in words)


def instantiate(model, degree):
    if degree < 2 or not model:
        raise ValueError('Expected degree >= 2 and a fitted model')
    return tuple(tuple(None if f is None else entries(f, degree) for f in w)
                 for w in model)
