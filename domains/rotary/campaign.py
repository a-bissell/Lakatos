"""Replay two proposed marker laws through the existing Lakatos refuter.

The candidate laws and the escalation bounds were chosen during exploration.
This is a reproducible refutation, not a blind discovery or novelty check.
"""

from functools import lru_cache
import json

from lakatos import Axis, EngineCandidate, check_conjecture_spec, decider_test, run_engine
from .design import lower_bound, minimum_layout
from .solver import solve


@lru_cache(None)
def measurement(n):
    marks = minimum_layout(n)
    if marks is None:
        return None
    result = solve(n, marks)
    if result.horizon != n // 2 or len(result.replay()) != n:
        raise ValueError(("invalid budget witness", n, marks))
    return marks


class BudgetDecider:
    """One parameter cell asks about exact optima over the full start set."""

    def check(self, claim, domain):
        n = domain
        current = measurement(n)
        if claim == "log":
            expected = (n - 1).bit_length()
            ok = len(current) == expected
            witness = dict(n=n, predicted=expected, actual=len(current), marks=current)
            return ok, None if ok else witness, n
        if claim == "monotone":
            prior = measurement(n - 2)
            ok = len(prior) <= len(current)
            witness = dict(previous_n=n-2, previous_marks=prior, n=n, marks=current)
            return ok, None if ok else witness, 2*n - 2
        raise ValueError(claim)


def candidates():
    for key, statement, first, last in [
        ("log", "K(2m) = ceil(log2(2m))", 2, 16),
        ("monotone", "K(2m-2) <= K(2m)", 3, 19),
    ]:
        spec = dict(
            claim=statement,
            instance=decider_test(BudgetDecider(), lambda m, k=key: k, lambda m: 2*m),
            axes=[Axis("m", first, "increment")],
            inspiring=[(m,) for m in range(first, last + 1)],
            valid=lambda m, lo=first: m >= lo,
            cost=lambda m: m, cap=20,
        )
        check_conjecture_spec(spec)
        yield EngineCandidate(key, "proposed even-ring laws", conjecture_spec=spec)


def campaign():
    report = run_engine(candidates(), verbose=False)
    if report["skipped"] or [r["disposition"] for r in report["rows"]] != ["REFUTED"] * 2:
        raise ValueError(report)
    rows = []
    for n in range(3, 42):
        marks = measurement(n)
        rows.append(dict(n=n, deadline=n//2, lower=lower_bound(n),
                         minimum=None if marks is None else len(marks), marks=marks))
    return {"refutations": report["rows"], "minimum_at_diameter": rows}


if __name__ == "__main__":
    print(json.dumps(campaign(), indent=2))
