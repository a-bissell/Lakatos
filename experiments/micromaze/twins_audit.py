"""Cross-check the two-junction laws against unrestricted search and replay."""
import argparse
from itertools import combinations, product
import json
from pathlib import Path

from lakatos import Axis, EngineCandidate, check_conjecture_spec, decider_test, run_engine
from .audit import check
from .twins import Comb, irregular, sweep
from .twins_sites import compression


def profile(k, g, h, pairs=False):
    c = Comb(k, g, h)
    maze = c.maze()
    base = h*maze.w
    if c.full != maze.full:
        raise AssertionError((c, maze.full))
    for start, index in zip(maze.starts, maze.initial):
        arrivals = tuple(base+p-x for p, x in zip(maze.goals, start))
        word = sweep(arrivals, h)
        state = start
        for action in word:
            state = maze.step(state, action)
        if maze.dist[index] != len(word) or state != maze.goals:
            raise AssertionError((c, arrivals, word))
    blind = maze.controller("blind").solve(k-2, replay=False)
    if blind is None or blind.horizon != c.blind or blind.pointwise:
        raise AssertionError((c, blind))

    def check(sites):
        result = maze.controller("binary", sites).solve(k-2, replay=False)
        strict = c.exact(x-base for x in sites if x >= base)
        if (result is None or strict != result.pointwise
                or (result.horizon == c.full) != (k == 2 or strict)):
            raise AssertionError((c, sites, result))
        return result

    single = [check([x]) for x in maze.cells]
    times = [r.horizon for r in single]
    if min(times) != c.best_single or times[maze.cells.index(base+3*k)] != c.best_single:
        raise AssertionError((c, times))
    pair_count = pair_exact = 0
    if pairs:
        for sites in combinations(maze.cells, 2):
            pair_count += 1
            pair_exact += check(sites).pointwise
    c.check_policy([3*k], "single")
    for dark in (True, False):
        sites = c.minimum_sites(dark)
        if dark and not c.dark(sites):
            raise AssertionError((c, sites))
        c.check_policy(sites)
    return dict(k=k, g=g, h=h, full=maze.full, blind=blind.horizon, best_single=min(times),
                exact_sites=[x-base for x, r in zip(maze.cells, single) if r.pointwise],
                rail_times=times[2*h:], stem_times=times[:2*h],
                pairs=pair_count, exact_pairs=pair_exact)


class GapDecider:
    def check(self, claim, g):
        maze = Comb(4, g).maze()
        ties = [x for x in maze.cells if
                maze.controller("binary", [x]).possible(maze.full, strict=True)]
        witness = None if ties else dict(gap=g, sites=len(maze.cells), exact_sites=ties)
        return bool(ties), witness, len(maze.cells)


def refutation():
    spec = dict(claim="At k=4 and h=1, one detector preserves every shortest route for all gaps",
                axes=[Axis("gap", 4, "increment")], inspiring=[(4,), (5,), (6,)],
                instance=decider_test(GapDecider(), lambda g: "share", lambda g: g),
                cost=lambda g: g, cap=9, valid=lambda g: 4 <= g <= 9)
    check_conjecture_spec(spec)
    candidate = EngineCandidate("one_detector", "Two-junction spacing", conjecture_spec=spec)
    report = run_engine([candidate], verbose=False)
    if report["skipped"] or report["rows"][0]["disposition"] != "REFUTED":
        raise AssertionError(report)
    return report["rows"][0]


def many():
    checks = runs = 0
    for k in range(2, 6):
        for m, g, h in product(range(3, 7), (k, k+1, k+2, k+3), (1, 3)):
            if k**m > 1600:
                continue
            c = Comb(k, g, h, m)
            dark = c.minimum_sites(True)
            if dark is None:
                if any(c.dark([x]) for x in c.windows[0]):
                    raise AssertionError(c)
            else:
                if not c.dark(dark):
                    raise AssertionError((c, dark))
                c.check_policy(dark)
            c.check_policy(c.minimum_sites())
            c.check_policy((), "blind")
            checks += 1
            runs += (2 + (dark is not None))*k**m
    detours = 0
    for s, h in product(range(3, 21), (1, 2, 3, 7)):
        example = irregular(s, h)
        if len(example["direct"]) - len(example["detour"]) != s-2:
            raise AssertionError(example)
        detours += 1
    return dict(combs=checks, traces=runs, irregular=detours, six=irregular(3))


def crosscheck(installed, rows):
    """Repeat two key examples without the planner's graph or distance table."""
    row = next(r for r in rows if (r["k"], r["g"], r["h"]) == (4, 7, 1))
    count = 0
    for k, g in ((5, 15), (4, 7)):
        maze = Comb(k, g).maze()
        if k == 5:
            layouts = [(tuple(maze.w+x for x in r["sites"]), r["time"])
                       for r in installed["witness"]]
        else:
            layouts = [((x,), t) for x, t in zip(maze.cells, row["stem_times"]+row["rail_times"])]
        for sites, optimum in layouts:
            for horizon in (optimum-1, optimum):
                ok = check(maze.rows, maze.goals, maze.starts, sites,
                           "binary" if sites else "blind", horizon)
                if ok != (horizon == optimum):
                    raise AssertionError((k, sites, horizon, optimum))
                count += 1
    return count


def generate():
    rows = [profile(k, g, h, pairs=k <= 4 and h == 1 and g-k in (0, 2, 3))
            for k in range(2, 7) for g in range(k, 2*k+4) for h in (1, 2)]
    counts = dict(geometries=len(rows), starts=sum(r["k"]**2 for r in rows),
                  single=sum(len(r["rail_times"])+len(r["stem_times"]) for r in rows),
                  pairs=sum(r["pairs"] for r in rows))
    installed = compression()
    counts["independent_decisions"] = crosscheck(installed, rows)
    return dict(counts=counts, lakatos=refutation(), extensions=many(),
                installed=installed, profiles=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = generate()
    print(result["counts"], result["lakatos"], result["extensions"],
          result["installed"]["counts"], sep="\n")
    path = Path(__file__).with_name("twins-results.json")
    content = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if args.check:
        if path.read_text(encoding="utf-8") != content:
            raise SystemExit("twins-results.json differs from the new run")
    else:
        path.write_bytes(content.encode("utf-8"))
    print("PASS", path.name)


if __name__ == "__main__":
    main()
