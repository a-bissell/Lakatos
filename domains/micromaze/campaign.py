"""Replay two explicit conjectures through the Lakatos engine.

The examples were selected after exploratory search. This is not a blind
evaluation of a learner. Each test decides a complete finite instance.
"""
from functools import lru_cache
from itertools import combinations
from math import inf

from lakatos import Axis, EngineCandidate, check_conjecture_spec, decider_test, run_engine
from .cases import geometry, label


@lru_cache(None)
def sweep(mask):
    m = geometry(mask)
    if m.full == inf:
        return dict(mask=mask, full=None)
    blind = m.controller("blind").solve(extra=10, replay=False)
    if blind is None or blind.horizon == inf:
        raise RuntimeError("no finite blind upper bound in search range")
    cost, strict = {}, []
    for x in m.cells:
        # Ignoring the sensor reproduces the blind policy.
        result = m.controller("binary", [x]).solve(blind.horizon-m.full, replay=False)
        if result is None:
            raise RuntimeError("lost a feasible blind policy")
        cost[label(m, x)] = result.horizon
        if result.pointwise:
            strict.append(label(m, x))
    return dict(mask=mask, full=m.full, blind=blind.horizon, sensor=cost,
                best=min(cost.values()), pointwise=strict)


class MazeDecider:
    def check(self, claim, n):
        if claim == "individual":
            r = sweep(7)
            site = label(geometry(), 21-n)
            value = r["sensor"][site]
            ok = value != r["full"] or site in r["pointwise"]
            why = dict(site=site, full=r["full"], limited=value, pointwise=False)
            return ok, None if ok else why, 16
        if claim == "one":
            r = sweep((7, 5, 4)[n])
            ok = r["best"] == r["full"]
            why = dict(mask=r["mask"], full=r["full"], best=r["best"], sites=len(r["sensor"]))
            return ok, None if ok else why, 16*len(r["sensor"])
        raise ValueError(claim)


def campaign():
    candidates = []
    for key, text, axis, cap in [
        ("individual", "A worst-case tie implies a tie on every start", "west", 3),
        ("one", "One occupancy detector still suffices as walls are removed", "removed", 2),
    ]:
        spec = dict(claim=text, axes=[Axis(axis, 0, "increment")],
                    instance=decider_test(MazeDecider(), lambda n, k=key: k, lambda n: n),
                    inspiring=[(0,), (1,)], cost=lambda n: n+1, cap=cap+1,
                    valid=lambda n, hi=cap: 0 <= n <= hi)
        check_conjecture_spec(spec)
        candidates.append(EngineCandidate(key, "micromaze design sweep", conjecture_spec=spec))
    report = run_engine(candidates, verbose=False)
    if report["skipped"] or [r["disposition"] for r in report["rows"]] != ["REFUTED"]*2:
        raise RuntimeError(report)
    m = geometry(4)
    pairs = [p for p in combinations(m.cells, 2) if m.controller("binary", p).possible(m.full)]
    return dict(refutations=report["rows"], geometries=[sweep(i) for i in range(16)],
                two_spots=dict(mask=4, total=len(m.cells)*(len(m.cells)-1)//2,
                               winning=[[label(m, a), label(m, b)] for a, b in pairs]))


if __name__ == "__main__":
    import json
    print(json.dumps(campaign(), indent=2))
