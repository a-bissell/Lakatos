"""Screen DXMag magnetic contrasts and test a conditional (001) film model."""
import argparse
import csv
import gzip
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path

from lakatos.protocols import sampled
from lakatos.refuter import Conjecture, refute

from .challenge_data import STUDIES
from .film_model import family_test, pair_test
from .state_data import PANELS, SCALE, WINDOWS, contrasts, load, project, rank, serialize


def screen(groups, panel, gap=10, change=1):
    return [(f, a, b) for f, rows in groups.items()
            for a, b in contrasts(rank(rows, panel), gap, change)]


def count(hits):
    return dict(pairs=len(hits), formulas=len({f for f, _, _ in hits}))


def describe(a):
    return dict(uid=a.uid, kind=a.kind, sg=a.sg, n=a.n, m=a.m, p=a.p, v=a.v,
                energy=a.energy/SCALE, hull=a.hull, phonon=a.phonon, fixmag=a.fixmag)


def pair(f, a, b):
    return dict(formula=f, a=describe(a), b=describe(b), hull=a.hull,
                gap=(b.energy-a.energy)/SCALE, contrast=abs(a.magnitude-b.magnitude)/SCALE,
                **pair_test(a, b))


def volume_test(hits, groups):
    """Challenge a retrospective pattern on one close cubic pair per formula."""
    closest = {}
    for f, a, b in hits:  # alternatives already in energy order
        closest.setdefault(f, (a, b))

    def agrees(a, b):
        return (b.v-a.v)*(b.magnitude-a.magnitude) > 0

    @sampled
    def test(f):
        a, b = closest[f]
        if agrees(a, b):
            return True, None, 1
        lowest = rank(groups[f], "all")[0]
        return False, dict(formula=f, a=describe(a), b=describe(b),
                           gap=(b.energy-a.energy)/SCALE, lowest=describe(lowest),
                           penalty=(a.energy-lowest.energy)/SCALE), 1

    seeds = ["Fe2MnSb", "Rh2NiSi"]
    order = sorted(closest, key=lambda f: (closest[f][0].hull, f))
    claim = Conjecture("cubic magnetovolume",
                       "The larger regular cubic state has the larger absolute moment",
                       test, lambda f: round(closest[f][0].hull*SCALE), [(f,) for f in seeds],
                       boundary=[(f,) for f in order if f not in seeds])
    result = refute(claim, verbose=False)
    return dict(seeds=seeds, pairs_agree=sum(agrees(a, b) for _, a, b in hits),
                closest_agree=sum(agrees(a, b) for a, b in closest.values()),
                exceptions=[f for f in order if not agrees(*closest[f])],
                **{k: result[k] for k in ("scope", "status", "witness") if k in result})


def ledger(panels):
    """Include both members, including untested phonons, for every primary hit."""
    buf = StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    keys = dict(uid="uuid", kind="order", sg="space_group", n="atoms", m="abs_muB_fu",
                p="period_A", v="volume_A3_atom", energy="energy_meV_atom",
                hull="hull_meV_atom", phonon="commensurate_phonon_stable", fixmag="fixmag")
    writer.writerow(["panel", "formula", "gap_meV_atom", "contrast_muB_fu"] +
                    [prefix+k for prefix in ("a_", "b_") for k in keys.values()])
    for panel, hits in panels.items():
        for f, a, b in hits:
            writer.writerow([panel, f, (b.energy-a.energy)/SCALE,
                             abs(b.magnitude-a.magnitude)/SCALE] +
                            [r[k] for r in (describe(a), describe(b)) for k in keys])
    return buf.getvalue().encode()


def run():
    groups, meta = load()
    panels = {p: screen(groups, p) for p in PANELS}
    stats = {}
    for panel, hits in panels.items():
        stats[panel] = dict(
            **count(hits),
            same_size=count([row for row in hits if row[1].n == row[2].n]),
            alternative_phonons=sum(bool(b.phonon) for _, a, b in hits),
            by_hull={str(h): count([row for row in hits if row[1].hull <= h])
                     for h in (0, 25, 50, 100)},
            sensitivity={f"{g}/{m}": count(screen(groups, panel, g, m))
                         for g in (1, 2, 5, 10, 20) for m in (.5, 1, 2)})
    pairs = [pair(f, a, b) for f, a, b in panels["all"] if a.hull <= 50]
    robust = [p for p in pairs if p["robust"]]
    leads = sorted({p["formula"] for p in robust
                    if p["a"]["kind"] == p["b"]["kind"] and p["a"]["phonon"] == "Yes"})
    table = ledger(panels)
    report = dict(
        scope="sampled", input=meta, ledger_sha256=sha256(table).hexdigest(),
        cuts=dict(gap_meV_atom=10, contrast_muB_fu=1, reference_hull_meV_atom=50),
        panels=stats, volume=volume_test(panels["regular"], groups),
        pairs=pairs, overlaps=sum(p["overlap"] is not None for p in pairs),
        endpoint_reversals=len(robust), leads=leads, Mn2TiSn=family_test(groups["Mn2TiSn"]))
    return report, table


def render(report):
    return json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"


def explorer(report):
    template = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
    return template.replace("__DATA__", serialize(report).decode().replace("<", "\\u003c"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-original", type=Path, help="NIMS DXMag 2026-09-16 CSV")
    parser.add_argument("--check", action="store_true")
    for target in ("json", "html", "csv"):
        parser.add_argument("--"+target, type=Path)
    args = parser.parse_args()
    if args.verify_original:
        if serialize(project(args.verify_original)) != gzip.decompress(WINDOWS.read_bytes()):
            parser.error("projection differs from the DXMag release")
        print("Verified state windows and coverage against DXMag")
    report, table = run()
    result = render(report)
    if args.check:
        if result != (STUDIES / "magnetic_states.json").read_text(encoding="utf-8"):
            parser.error("state study differs from the recorded result")
        print("Reproduced state study")
    if args.json:
        args.json.write_bytes(result.encode())
    if args.csv:
        args.csv.write_bytes(table)
    if args.html:
        args.html.write_bytes(explorer(report).encode())
    for panel, info in report["panels"].items():
        print(panel, info["formulas"], "formulas,", info["pairs"], "pairs")
    print("Strain test candidates", report["leads"], "(model only)")


if __name__ == "__main__":
    main()
