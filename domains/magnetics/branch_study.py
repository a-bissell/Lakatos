"""Replay the multi-offset study from the checkout root using Python 3.11."""
import argparse
import csv
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path

from lakatos.protocols import sampled
from lakatos.refuter import Conjecture, refute
from .branch_data import Observation, panels, project_controls
from .branch_transfer import grouped, learn_all, matches
from .branches import ANCHOR, compatible, primary, profile
from .pilot import BAND
from .records import DATA, UNIT, ticks


def series(rows):
    """Exclude every overlapping formula before the separate Xie et al. replay."""
    proto = rows[0].prototype
    with (DATA / "xie.csv").open(encoding="utf-8", newline="") as stream:
        test = [Observation(r["formula"], proto, int(r["Nv"]), ticks(r[proto]))
                for r in csv.DictReader(stream)]
    excluded = {r.formula for r in test}
    train = [r for r in rows if r.formula not in excluded]
    learned = learn_all(train)
    chosen = learned[0]
    scores = [sum(matches(r, rule.choose(r.features)) for r in test) for rule in learned]
    return dict(excluded=sorted({r.formula for r in rows} & excluded),
                training=len(train), test=len(test), rule=asdict(chosen),
                hits=scores[0], low=min(scores), high=max(scores),
                baseline=sum(matches(r, ANCHOR) for r in test),
                cases=[dict(formula=r.formula, nv=r.nv, moment=r.moment/UNIT,
                            offset=chosen.choose(r.features), compatible=compatible(r))
                       for r in test])


def refute_vanadium(rows):
    """Try to extend the V2CrAl + V2CrSn common offset to all V2CrZ."""
    family = {r.formula: r for r in rows if r.elements[:2] == ("V", "Cr")}
    seeds = ["V2CrAl", "V2CrSn"]
    common = sorted(set.intersection(*(set(compatible(family[s])) for s in seeds)))
    if len(common) != 1:
        raise ValueError("expected a unique common offset")
    branch, = common

    @sampled
    def test(name):
        r = family[name]
        witness = dict(formula=name, nv=r.nv, observed=r.moment / UNIT,
                       predicted=abs(r.nv - branch))
        ok = matches(r, branch)
        return ok, None if ok else witness, 1

    claim = Conjecture("V2CrZ", f"offset {branch} holds within {BAND/UNIT} mu_B",
                       test, lambda _: 1, [(s,) for s in seeds],
                       boundary=[(s,) for s in sorted(family.keys() - set(seeds))])
    verdict = refute(claim, verbose=False)
    return dict(seeds=seeds, common=common, scope=verdict["scope"],
                status=verdict["status"], witness=verdict.get("witness"))


def run():
    data = panels()
    profiles, transfer = {}, {}
    for name, rows in data.items():
        profiles[name] = profile(rows)
        # Literature baselines fixed separately from the unrestricted search.
        anchor = 18 if name == "C1b" else ANCHOR
        transfer[name] = dict(
            anchor=anchor, all_rows=[asdict(r) for r in learn_all(rows, anchor)],
            folds=[grouped(rows, j, anchor) for j in range(3)],
            zero_control=[grouped(rows, j, anchor, zero=True) for j in range(3)])
    return dict(scope="sampled", band=BAND/UNIT, unit="mu_B/f.u.",
                inputs_lf_sha256={name: sha256((DATA / name).read_bytes().replace(
                    b"\r\n", b"\n")).hexdigest() for name in
                    ("galanakis.csv", "l21.csv", "controls.csv", "xie.csv")},
                profiles=profiles, primary=primary(data["L21"]),
                refutation=refute_vanadium(data["L21"]), transfer=transfer,
                xie={s: series(data[s]) for s in ("L21", "Xa")})


def explorer(report):
    p = report["primary"]
    split = p["above_band"]
    best = p["anchored_above_band"]["best"][2]["winners"][0]
    payload = dict(total=p["all_rows"]["total"], nonzero=split["total"],
                   base=split["anchor"], none=split["no_integer"], odd=split["odd_only"],
                   band=report["band"], edges=p["edges"], best=best[1:],
                   minimum=p["certificate"]["covers"][0],
                   limits=report["profiles"]["L21"]["by_sites"])
    template = Path(__file__).with_name("branches.html").read_text(encoding="utf-8")
    return template.replace("__DATA__", json.dumps(payload, allow_nan=False))


def render(report):
    return json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare to the committed study")
    parser.add_argument("--json", type=Path, help="write the study with all fold scores")
    parser.add_argument("--html", type=Path, help="write the standalone offset explorer")
    parser.add_argument("--verify-raw", type=Path, help="check the pinned source CSV")
    args = parser.parse_args()
    if args.verify_raw:
        if project_controls(args.verify_raw) != (DATA / "controls.csv").read_text("utf-8"):
            parser.error("control panels differ from the source projection")
    report = run()
    serialized = render(report)
    if args.check:
        baseline = DATA.parents[2] / "experiments" / "magnetics" / "branches.json"
        if serialized != baseline.read_text(encoding="utf-8"):
            parser.error("branch report differs from the tracked result")
        print("Reproduced branch report")
    if args.json:
        args.json.write_bytes(serialized.encode())
    if args.html:
        args.html.write_bytes(explorer(report).encode())
    print("Retrospective DFT | observed coverage vs composition-only transfer")
    for s, info in report["profiles"].items():
        first = info["all_rows"]["best"][0]
        results = report["transfer"][s]["folds"]
        print(f"{s} ({info['all_rows']['rows']}) best single {first['winners']}"
              f" hits {first['hits']}, grouped X/Y/Z {[r['hits'] for r in results]}")
    print("L21 above band", report["primary"]["above_band"])
    print("Extra offsets", report["primary"]["certificate"])
    print("Sampled refutation", report["refutation"])


if __name__ == "__main__":
    main()
