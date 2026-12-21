"""Bounded synthesis of predicates over finite permutations."""
from itertools import permutations


def compose(left, right):
    return tuple(left[j] for j in right)


def evaluate(word, x):
    """The variable is stored as None. All other symbols are permutations."""
    identity = tuple(range(len(x)))
    value = identity
    for token in word:
        value = compose(value, x if token is None else token)
    return value == identity


def predicates(degree, *, max_length=5, constants=True):
    """Breadth-first words equal to identity, shortest per truth table.

    Adjacent constants collapse. Cyclic permutations of a word give the
    same identity test, so every nonconstant predicate can begin with X.
    """
    alphabet = tuple(permutations(range(degree)))
    # Compute composition by index; zero is identity in lexicographic order.
    ids = {p: i for i, p in enumerate(alphabet)}
    table = [[ids[compose(p, q)] for q in alphabet] for p in alphabet]
    variable = tuple(range(len(alphabet)))
    symbols = (None,) + (alphabet[1:] if constants else ())
    frontier = [((None,), variable)]
    seen = set()
    for length in range(1, max_length+1):
        following = []
        for word, values in frontier:
            domain = frozenset(i for i, v in enumerate(values) if v == 0)
            if domain and domain not in seen:
                seen.add(domain)
                yield domain, word
            if length == max_length:
                continue
            for token in symbols if word[-1] is None else (None,):
                right = variable if token is None else (ids[token],)*len(variable)
                following.append((word+(token,), tuple(table[v][u] for v, u in zip(values, right))))
        frontier = following


def repeating_block(sequence):
    """Shortest period consistent with all observations and two complete blocks."""
    for period in range(1, len(sequence)//2 + 1):
        if all(value == sequence[i % period] for i, value in enumerate(sequence)):
            return sequence[:period]
    return None
