"""Minimum-support proofs from linear identities with named premises."""
from itertools import combinations

from sympy import Matrix


def compose(goal, facts):
    """Find a shortest exact linear combination, returning premise weights.

    Columns of the system are facts. Independent subsets suffice because a
    dependence would let us eliminate a premise. Intended for small libraries.
    """
    target = Matrix(goal)
    if not any(target):
        return {}
    names = sorted(facts)
    columns = {name: Matrix(facts[name]) for name in names}
    if any(col.shape != target.shape for col in columns.values()):
        raise ValueError('premise and goal dimensions differ')
    for size in range(1, min(len(goal), len(names)) + 1):
        for subset in combinations(names, size):
            system = Matrix.hstack(*(columns[name] for name in subset))
            try:
                weights, free = system.gauss_jordan_solve(target)
            except ValueError:  # inconsistent
                continue
            if not free.rows:
                return dict(zip(subset, weights))
    return None
