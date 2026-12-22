"""Independent checks on the predicted ties, costs and constructive policies."""

import argparse
import json
from pathlib import Path

from lakatos import Axis, EngineCandidate, check_conjecture_spec, decider_test, run_engine
from .delay_solver import DelayedController, replay_policy
from .latency import (downstream_witness, matches_full, matches_instant, monotone_limit,
                      monotone_time, monotone_witness, shortest_sites)
from .twins import Comb


def profile(c, d):
    """Scan *all* cells through the blind horizon without the spacing formula."""
    m = c.maze()
    base = c.h*m.w
    times, strict = [], []
    for cell in m.cells:
        result = DelayedController(m, [cell], d).solve(c.k-2, replay=False)
        if result is None:
            raise AssertionError((c, d, cell))
        times.append(result.horizon)
        if result.pointwise:
            strict.append(cell-base)
    best = min(times)
    sites = [x-base for x, t in zip(m.cells, times) if t == best]
    if (strict != list(shortest_sites(c, d)) or
            (best == c.full) != matches_full(c, d) or
            (best == c.best_single) != matches_instant(c, d) or
            not c.best_single <= best <= monotone_time(c, d) or
            (c.k > 2 and best == c.full and sites != strict) or
            (d > 0 and c.full < best == c.best_single < c.blind and sites != [3*c.k+1])):
        raise AssertionError((c, d, best, sites, strict))
    # Rebuild each optimal policy selected here, including delivered histories.
    result = DelayedController(m, [base+sites[0]], d).solve(best-c.full)
    if result.horizon != best:
        raise AssertionError((c, d, result))
    return dict(k=c.k, g=c.g, h=c.h, delay=d, best=best, forward=monotone_time(c, d),
                full=c.full, instant=c.best_single, cells=len(times), sites=sites,
                shortest=strict)


def witnesses():
    count = paths = 0
    for k in range(2, 13):
        for g in range(k, 2*k+2):
            for h in (1, 3):
                c = Comb(k, g, h)
                m = c.maze()
                for r in range(2, k+1):
                    d = monotone_limit(c, r)
                    if d is None:
                        d = c.blind
                    if d < 0:
                        continue
                    w = monotone_witness(c, d)
                    spots = [] if w.site is None else [h*m.w+w.site]
                    if replay_policy(m, spots, d, w.words) != monotone_time(c, d):
                        raise AssertionError((c, r, d))
                    count += 1
                    paths += k*k
                if c.full < c.best_single < c.blind and matches_instant(c, 1):
                    w = downstream_witness(c)
                    if replay_policy(m, [h*m.w+w.site], 1, w.words) != c.best_single:
                        raise AssertionError((c, w))
                    count += 1
                    paths += k*k
    return dict(policies=count, starts=paths)


class Shift:
    def check(self, claim, d):
        c = Comb(4, 6)
        row = profile(c, d)
        prediction = Comb(c.k, c.g+d).best_single
        ok = row["best"] == prediction
        return ok, None if ok else dict(predicted=prediction, time=row["best"],
                                        sites=row["sites"]), row["cells"]


def refute():
    spec = dict(claim="At k=4, g=6, h=1 the delay acts like extra spacing",
                axes=[Axis("delay", 0, "increment")], inspiring=[(0,), (1,)],
                instance=decider_test(Shift(), lambda d: "shift", lambda d: d),
                cost=lambda d: d, cap=3, valid=lambda d: 0 <= d <= 3)
    check_conjecture_spec(spec)
    report = run_engine([EngineCandidate("shift", "Delayed spacing", conjecture_spec=spec)],
                        verbose=False)
    if report["skipped"] or report["rows"][0]["disposition"] != "REFUTED":
        raise AssertionError(report)
    return report["rows"][0]


def generate():
    verdict = refute()
    print(verdict, flush=True)
    rows = [profile(Comb(k, g, h), d) for k in range(2, 6)
            for g in range(k, 2*k+2) for h in (1, 2)
            for d in range(2*k+1)]
    print("Base profiles", len(rows), flush=True)
    # Boundary checks for the downstream exception and the nonmonotone example.
    for k, g in ((6, 10), (6, 11), (7, 12), (7, 13), (8, 13), (8, 14)):
        for d in (1, 2):
            rows.append(profile(Comb(k, g), d))
    # This larger witness needs feasibility and exclusion, not every site's cost.
    c = Comb(8, 11)
    m = c.maze()
    wins = []
    for x in m.cells:
        ctrl = DelayedController(m, [x], 3)
        if ctrl.possible(20):
            raise AssertionError(x)
        if ctrl.possible(21):
            wins.append(x-m.w)
    if wins != [23] or monotone_time(c, 3) != 22:
        raise AssertionError(wins)
    sample = DelayedController(m, [m.w+23], 3).solve(3)
    result = dict(profiles=rows, search=dict(boards=len(rows),
                  placements=sum(r["cells"] for r in rows)), lakatos=verdict,
                  separation=dict(k=8, g=11, h=1, delay=3, cells=len(m.cells),
                                  sites=wins, time=21, forward=22,
                                  words=[t["actions"] for t in sample.traces]),
                  witnesses=witnesses())
    print(result["search"], result["witnesses"], flush=True)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    content = json.dumps(generate(), indent=2, allow_nan=False) + "\n"
    path = Path(__file__).with_name("latency-results.json")
    if args.check:
        if path.read_text(encoding="utf-8") != content:
            raise SystemExit("Recorded results differ")
    else:
        path.write_bytes(content.encode("utf-8"))
    print("PASS", path.name)
