"""Reproduce the T-junction theorem checks, Lakatos refutation and six-cell obstruction."""
import argparse
from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path

from lakatos import Axis, EngineCandidate, check_conjecture_spec, decider_test, run_engine
from .junction import compare, junction, verify
from .pairwise import report as obstruction

HERE = Path(__file__).resolve().parent


@lru_cache(None)
def pairs(k):
    """Test ALL pairs at depth one, with no hand-picked adversarial sites."""
    m = junction(k, 1)
    universe = range(-1, 5*k+1)
    one = {s: compare(m, k, 1, (s,))[0] for s in universe}
    better, count = [], 0
    for left, right in combinations(universe, 2):
        value, _ = compare(m, k, 1, (left, right))
        count += 1
        if value < min(one[left], one[right]):
            better.append(dict(sites=[left,right], separate=[one[left],one[right]], joint=value))
    return dict(k=k, h=1, pairs=count, better=better)


class PairDecider:
    def check(self, claim, k):
        r = pairs(k)
        return (not r["better"], next(iter(r["better"]), None), r["pairs"])


def refutation():
    spec = dict(claim="The best individual site in any pair preserves the pair's deadline",
                axes=[Axis("k", 2, "increment")], inspiring=[(2,), (3,)],
                instance=decider_test(PairDecider(), lambda k: "best", lambda k: k),
                cost=lambda k: k, cap=7, valid=lambda k: 2 <= k <= 7)
    check_conjecture_spec(spec)
    candidate = EngineCandidate("best_single", "T-junction paired sensors", conjecture_spec=spec)
    report = run_engine([candidate], verbose=False)
    if report["skipped"] or report["rows"][0]["disposition"] != "REFUTED":
        raise AssertionError(report)
    return report["rows"][0]


def all_subsets():
    m = junction(2, 1)
    counts = []
    for size in range(13):
        tested = fastest = exact = 0
        for sites in combinations(range(-1, 11), size):
            time, strict = compare(m, 2, 1, sites)
            tested += 1
            fastest += time == m.full
            exact += strict
        counts.append(dict(size=size, checked=tested, deadline=fastest, individual=exact))
    return counts


def generate():
    profiles = [verify(k, h) for k in range(2, 11) for h in (1, 2, 4)]
    two = [pairs(k) for k in range(2, 8)]
    subsets = all_subsets()
    multi = []
    # Include simultaneous distractor bits on the stem, at B's start and behind A.
    for k in range(3, 10):
        for h in (1, 3):
            m = junction(k,h)
            for b in range(0, k):
                for d in range(1, k//2+2):
                    sites = tuple(sorted({-h, -1, 0, k+b-1, 3*k+d, 4*k, 5*k}))
                    value, strict = compare(m, k, h, sites)
                    multi.append(dict(k=k, h=h, sites=sites, limited=value, individual=strict))
    summary = dict(geometries=len(profiles), single=sum(len(row["sites"]) for row in profiles),
                   pairs=sum(r["pairs"] for r in two), all_subsets=sum(r["checked"] for r in subsets),
                   multisite=len(multi))
    # Counts are separate suites and intentionally overlap.
    return dict(counts=summary, lakatos=refutation(), profiles=profiles, pairs=two,
                all_subsets=subsets, multisite=multi, obstruction=obstruction())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = generate()
    print(result["counts"])
    print(result["lakatos"])
    path = HERE / "theory-results.json"
    content = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if args.check:
        if path.read_text(encoding="utf-8") != content:
            raise SystemExit("theory-results.json differs from the new run")
    else:
        path.write_bytes(content.encode("utf-8"))
    print("PASS", path.name)


if __name__ == "__main__":
    main()
