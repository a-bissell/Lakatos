"""Run from the repository root with python -S -m domains.magnetics."""
import argparse
import json
from pathlib import Path

from lakatos.empirical import Affine
from .pilot import run
from .records import DATA, UNIT, paper, external, project_csv


def explorer(report):
    spec = report["search"]["model"]
    if spec is None:
        raise ValueError("no fitted model")
    train, challenge = paper()
    known = {r.formula for r in train + challenge}
    model = Affine(**spec)
    rows = []
    for group, panel in (("train", train), ("challenge", challenge), ("fresh", external())):
        for r in panel:
            rows.append(dict(formula=r.formula, nv=r.electrons,
                             mu=abs(r.moment) / UNIT, expected=abs(r.predict(model)) / UNIT,
                             panel="overlap" if group == "fresh" and r.formula in known else group,
                             pol=None if r.polarization is None else r.polarization / 100))
    template = Path(__file__).with_name("explore.html").read_text(encoding="utf-8")
    data = dict(model=spec, rows=rows, diagnostic=report["polarization_diagnostic"])
    payload = json.dumps(data, separators=(",", ":"), allow_nan=False)
    return template.replace("__PILOT__", payload)


def render(report):
    return json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path, help="write detailed results")
    parser.add_argument("--html", type=Path, help="write an offline explorer")
    parser.add_argument("--check", action="store_true", help="compare with the tracked report")
    parser.add_argument("--verify-raw", type=Path, help="verify pinned CSV and normalized rows")
    args = parser.parse_args()
    if args.verify_raw:
        if project_csv(args.verify_raw) != (DATA / "l21.csv").read_text(encoding="utf-8"):
            parser.error("CSV projection differs from tracked rows")
        print("Verified raw CSV and normalized L21 panel")
    report = run()
    result = render(report)
    if args.check:
        baseline = DATA.parents[2] / "experiments" / "magnetics" / "results.json"
        if result != baseline.read_text(encoding="utf-8"):
            parser.error("results differ from the tracked report")
        print("Reproduced tracked report")
    if args.json:
        args.json.write_bytes(result.encode())
    s = report["search"]
    print(f"Sampled DFT pilot | {s['candidates']:,} hypotheses | {s['reason']}")
    if not s["model"]:
        raise SystemExit("No model selected")
    if args.html:
        args.html.write_bytes(explorer(report).encode())
    print("Site coefficients and intercept", s["model"])
    print(f"Tolerance +/-{report['band']} {report['unit']}")
    fresh = report["external_new"]
    for name, row in [("Fit", report["calibration"]),
                      ("Paper challenge", report["challenge"]["unrestricted"]),
                      ("External, new", fresh["unrestricted"]),
                      ("External, revised rule", fresh["revised"]),
                      ("DFT polarization diagnostic", report["polarization_diagnostic"])]:
        print(f"{name:30s} {row['in_band']:3d}/{row['selected']:<3d} in band "
              f"({row['total']} available)")
    print("External test of revised rule", fresh["refuter"])
    print("DFT polarization is a retrospective diagnostic only.")


if __name__ == "__main__":
    main()
