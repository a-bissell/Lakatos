"""Replay the frozen Co-to-Rh predictions against external DFT calculations."""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from lakatos.protocols import sampled
from lakatos.refuter import Conjecture, refute

from .branch_data import GROUP
from .challenge_data import (DX, FREEZE, GI, NG, REPORT_HASH, STUDIES, freeze,
                             project_dx, project_nguyen, source, states, universe,
                             verify_original)
from .records import parse

CUT = Decimal("0.30")


def ranked(rows):
    """Hold composition fixed. The hull reference cancels within a formula."""
    if not rows or len({s.formula for s in rows}) != 1:
        raise ValueError("rank exactly one nonempty composition")
    order = sorted(rows, key=lambda s: (s.hull, s.uid))
    if len(order) > 1 and order[0].hull == order[1].hull:
        raise ValueError("tied energy minimum needs review")
    return order


def snapshot(row, reference):
    return dict(uid=row.uid, moment=float(row.moment),
                gap=float(1000 * (row.hull - reference.hull)))


def comparison(a, b):
    return dict(co=float(a), rh=float(b), drop=float(a-b), hit=a-b > CUT)


def crosscheck(table, a, b):
    if a not in table or b not in table:
        return None
    if table[a][0] != "l21" or table[b][0] != "l21":
        return None
    return comparison(table[a][1], table[b][1])


def outcome(a, b, pool, nguyen, gillessen):
    left, right = ranked(pool[a]), ranked(pool[b])
    co = ranked([s for s in left if s.regular])
    rh = ranked([s for s in right if s.regular])
    shifts = [x.moment - y.moment for x, y in product(co, rh)]
    return dict(
        a=a, b=b, records=len(left)+len(right),
        co=[snapshot(s, co[0]) for s in co], rh=[snapshot(s, rh[0]) for s in rh],
        selected=comparison(co[0].moment, rh[0].moment),
        minimum=float(min(shifts)), maximum=float(max(shifts)),
        robust=min(shifts) > CUT, combinations=len(shifts),
        free=dict(**comparison(left[0].moment, right[0].moment),
                  co_sg=left[0].sg, rh_sg=right[0].sg,
                  co_penalty=float(1000*(co[0].hull-left[0].hull)),
                  rh_penalty=float(1000*(rh[0].hull-right[0].hull))),
        other=crosscheck(nguyen, a, b), gillessen=crosscheck(gillessen, a, b))


def sensitivity(targets, cubic):
    """Challenge the stronger statement across every retained cubic state pair."""
    @sampled
    def test(a, b, i, j):
        x, y = cubic[a][i], cubic[b][j]
        ok = x.moment - y.moment > CUT
        return ok, None if ok else dict(a=a, b=b, left=x.uid, right=y.uid,
                                         drop=float(x.moment-y.moment)), 1

    seeds = [(a, b, 0, 0) for a, b in targets]
    extra = [(a, b, i, j) for a, b in targets
             for i, j in product(range(len(cubic[a])), range(len(cubic[b]))) if i or j]
    claim = Conjecture("all reported regular states", "drop > 0.30 mu_B for every state pair",
                       test, lambda a, b, i, j: i+j+1, seeds, boundary=extra)
    result = refute(claim, verbose=False)
    return {key: result[key] for key in ("scope", "status", "witness") if key in result}


def control(table, targets, rule):
    """Score the same rule outside the six, including negative predictions."""
    low, high = rule
    counts = Counter(dict(tp=0, fp=0, tn=0, fn=0))
    excluded = 0
    failures = []
    for a, b in universe():
        if (a, b) in targets:
            continue
        if a not in table or b not in table:
            excluded += 1
            continue
        x, y, z = parse(a)
        nv = 2 * GROUP[x] + GROUP[y] + GROUP[z]
        flag = nv < low or GROUP[y] >= high
        drop = table[a] - table[b]
        correct = flag == (drop > CUT)
        counts[("t" if correct else "f") + ("p" if flag else "n")] += 1
        if flag and not correct:
            failures.append(dict(a=a, b=b, drop=float(drop)))
    return dict(n=sum(counts.values()), excluded=excluded, **counts, false_flags=failures)


def run():
    targets, rule = freeze()
    pool = defaultdict(list)
    for row in states():
        pool[row.formula].append(row)
    cubic = {f: ranked([s for s in batch if s.regular]) for f, batch in pool.items()
             if any(s.regular for s in batch)}
    ng, gi = source(NG), source(GI)
    pairs = [outcome(a, b, pool, ng, gi) for a, b in targets]
    tables = {"DXMag": {f: rows[0].moment for f, rows in cubic.items()},
              "Nguyen": {f: m for f, (order, m) in ng.items() if order == "l21"},
              "Gillessen": {f: m for f, (order, m) in gi.items() if order == "l21"}}
    diagnostics = {a: {k: dict(left=float(d[a]), right=float(d[b]), drop=float(d[a]-d[b]))
                       for k, d in tables.items() if a in d and b in d}
                   for a, b in (("Fe2MnAl", "Ru2MnAl"), ("Co2FeSb", "Rh2FeSb"))}
    return dict(
        scope="sampled", prediction_commit=FREEZE, prediction_sha256=REPORT_HASH,
        input_sha256={p.name: sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                      for p in (DX, NG, GI)},
        threshold=float(CUT), units="mu_B/f.u., meV/atom", pairs=pairs,
        selected_hits=sum(p["selected"]["hit"] for p in pairs),
        robust_hits=sum(p["robust"] for p in pairs),
        stress=sensitivity(targets, cubic), diagnostics=diagnostics,
        controls={k: control(tables[k], targets, rule) for k in ("DXMag", "Nguyen")})


def render(report):
    return json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"


def explorer(report):
    template = Path(__file__).with_name("challenge.html").read_text(encoding="utf-8")
    return template.replace("__DATA__", json.dumps(report, allow_nan=False, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-dx", type=Path, help="pinned prop-moment.json.gz")
    parser.add_argument("--verify-nguyen", type=Path, help="authors' website CSV")
    parser.add_argument("--verify-original", type=Path, help="optional NIMS 2026-09-16 CSV")
    parser.add_argument("--json", type=Path)
    parser.add_argument("--html", type=Path)
    args = parser.parse_args()
    for path, project, dest in ((args.verify_dx, project_dx, DX),
                                (args.verify_nguyen, project_nguyen, NG)):
        if path:
            if project(path) != dest.read_text(encoding="utf-8"):
                parser.error(f"projection mismatch for {dest.name}")
            print("Verified", dest.name)
    if args.verify_original:
        verify_original(args.verify_original)
        print("Verified projected UUIDs")
    report = run()
    serialized = render(report)
    if args.check:
        if serialized != (STUDIES / "challenge.json").read_text(encoding="utf-8"):
            parser.error("challenge differs from the recorded result")
        print("Reproduced challenge")
    if args.json:
        args.json.write_bytes(serialized.encode())
    if args.html:
        args.html.write_bytes(explorer(report).encode())
    print("DXMag, regular cubic | Co minus Rh (mu_B/f.u.) | all-state range")
    for p in report["pairs"]:
        print(p["a"], p["b"], p["selected"]["drop"], p["minimum"], p["maximum"])
    print("Lowest-energy hits", report["selected_hits"], "all-state hits", report["robust_hits"])


if __name__ == "__main__":
    main()
