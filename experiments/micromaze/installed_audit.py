"""Reproduce the failure of the four-site conjecture and the unbounded family."""
import argparse
from functools import lru_cache
from itertools import product
import json
from pathlib import Path

from lakatos import Axis, EngineCandidate, check_conjecture_spec, decider_test, run_engine
from .indispensable import Family, check_histories, verify_family
from .twins import Comb
from .twins_sites import controller, extrema

HERE = Path(__file__).resolve().parent


def board(k=10):
    c = Comb(k, 2*k-1)
    p, q = c.rail.turns
    return c, ((k, 0), (k+1, 0), (k+5, 0), (q+3, 0), (p, 1))


def choose(sites, mask):
    return tuple(xy for i, xy in enumerate(sites) if mask & (1 << i))


def original(maze, sites, k, replay=False):
    spots = [x-y*maze.w for x, y in sites]
    return controller(maze, spots).solve(k-2, replay=replay)


def independent(c, sites, bound):
    """Forward recursion with no planner transitions, distances or policy data."""
    rail = c.rail
    targets = rail.goal
    bits = {p: 1 << i for i, p in enumerate(sites)}

    @lru_cache(None)
    def step(state, a):
        return rail.step(state, a)

    @lru_cache(None)
    def remaining(state):
        # Each particle needs at least its Manhattan distance to the tip.
        return max(abs(x-u)+abs(y-v) for (x, y), (u, v) in zip(state, targets))

    def observe(states, left):
        buckets = {}
        for state in states:
            if remaining(state) > left:
                return False
            obs = bits.get(state[0], 0) | bits.get(state[1], 0)
            buckets.setdefault(obs, set()).add(state)
        return all(can_finish(frozenset(group), left) for group in buckets.values())

    @lru_cache(None)
    def can_finish(group, left):
        if group == {targets}:
            return True
        if not left:
            return False
        for action in "RULD":
            after = frozenset(step(state, action) for state in group)
            if after != group and observe(after, left-1):
                return True
        return False

    result = observe((rail.start(x) for x in product(c.arrivals, repeat=2)), bound)
    for cache in (can_finish, remaining, step):
        cache.cache_clear()
    return result


class FourSites:
    def check(self, claim, k):
        c, sites = board(k)
        maze = c.maze()
        full_set = original(maze, sites, k).horizon
        # Monotonicity reduces "at most four" to the five single deletions.
        deleted = [original(maze, choose(sites, 31 ^ (1 << i)), k).horizon for i in range(5)]
        possible = min(deleted) == full_set
        witness = None if possible else dict(k=k, gap=c.g, all_five=full_set, deletions=deleted)
        return possible, witness, 6


def refutation():
    spec = dict(claim="Some subset of size at most four preserves the installed deadline",
                axes=[Axis("k", 6, "increment")], inspiring=[(7,), (8,), (9,)],
                instance=decider_test(FourSites(), lambda k: "delete", lambda k: k),
                cost=lambda k: k, cap=11, valid=lambda k: 6 <= k <= 11)
    check_conjecture_spec(spec)
    candidate = EngineCandidate("four_suffice", "Installed detectors", conjecture_spec=spec)
    report = run_engine([candidate], verbose=False)
    if report["skipped"] or report["rows"][0]["disposition"] != "REFUTED":
        raise AssertionError(report)
    return report["rows"][0]


def extrema_failure():
    c = Comb(9, 9)
    maze = c.maze()
    sites = ((13, 0), (39, 0), (27, 1))
    core = tuple((x, 0) for x in extrema(c, [x-y*maze.w for x, y in sites]))
    times = []
    for subset, deadline in ((sites, 26), (core, 27)):
        value = original(maze, subset, c.k).horizon
        if value != deadline or independent(c, subset, value-1) or not independent(c, subset, value):
            raise AssertionError((c, subset, value))
        times.append(value)
    return dict(k=c.k, g=c.g, sites=list(map(list, sites)), core=list(map(list, core)),
                installed=times[0], reduced=times[1])


def layouts():
    c, sites = board()
    maze = c.maze()
    rows, policies = [], []
    for mask in range(32):
        selected = choose(sites, mask)
        answer = original(maze, selected, c.k, replay=True)
        words = [t["actions"] for t in reversed(answer.traces)]
        cases = zip(product(reversed(c.arrivals), reversed(c.arrivals)), words)
        report = check_histories(c.rail, selected, cases)
        expected = 28 if mask == 31 else 29 if mask & 12 == 12 else 30
        if (answer.horizon != expected or report["horizon"] != expected
                or report["starts"] != 100 or independent(c, selected, expected-1)):
            raise AssertionError((mask, report))
        rows.append(dict(mask=mask, **report))
        policies.append(dict(mask=mask, time=expected, words=words))
    return dict(sites=list(map(list, sites)), profiles=rows), dict(layouts=policies)


def first_member():
    f = Family(1)
    c, sites = f.board, f.sites
    maze = c.maze()
    outcomes = []
    for i in range(len(sites)+1):
        subset = tuple(xy for j, xy in enumerate(sites) if i != j)
        time = original(maze, subset, c.k).horizon
        if (time <= f.deadline) != (i == len(sites)):
            raise AssertionError((subset, time))
        outcomes.append(time)
    return dict(all_sites=outcomes[-1], deletions=outcomes[:-1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="verify the saved results and embedded policies without writing")
    args = parser.parse_args()
    data = dict(lakatos=refutation(), extrema=extrema_failure())
    print(data)
    data["five"], policies = layouts()
    print("Verified all 32 subsets, 3200 histories and 32 shorter-deadline failures")
    data["family"] = [verify_family(r) for r in range(1, 5)]
    data["first_member_search"] = first_member()
    print("Family replay counts", [r["starts"] for r in data["family"]])
    path = HERE / "installed-results.json"
    viewer = HERE / "four-detectors.html"
    page = viewer.read_text(encoding="utf-8")
    marker = '<script id="policies" type="application/json">'
    before, tail = page.split(marker)
    _, after = tail.split("</script>", 1)
    updated = before + marker + json.dumps(policies, separators=(",", ":")) + "</script>" + after
    content = json.dumps(data, indent=2, allow_nan=False) + "\n"
    for target, new in ((path, content), (viewer, updated)):
        if args.check:
            if target.read_text(encoding="utf-8") != new:
                raise SystemExit(f"{target.name} differs from fresh results")
        else:
            target.write_bytes(new.encode("utf-8"))
        print("PASS", target.name)


if __name__ == "__main__":
    main()
