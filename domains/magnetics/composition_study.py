"""Compare composition-only moment predictions and isovalent substitutions."""
import argparse
from collections import defaultdict
import csv
from hashlib import sha256
from io import StringIO
from itertools import product
import json
from pathlib import Path

from .branch_data import GROUP, Observation, panels
from .composition import MODELS, compare, evaluate, features, fit, grouped, partitions
from .pilot import BAND
from .records import DATA, UNIT, external, paper, ticks
from .substitutions import faleev, regular, study

SPLITS = {"series": "Valence series", "XY": "X and Y together",
          "X": "X element", "Y": "Y element", "Z": "Z element"}


def capacity(rows, extra):
    """Apply the Task 1 interval bound after appending elemental descriptors."""
    groups = defaultdict(list)
    for r in rows:
        f = features(r.elements)
        groups[r.features + tuple(f[k] for k in extra)].append(r.moment)
    best = sum(max(sum(lo <= x <= lo + 2*BAND for x in v) for lo in v)
               for v in groups.values())
    return dict(signatures=len(groups), ceiling=best)


def challenges():
    yield "galanakis", regular([r for g in paper() for r in g])
    with (DATA / "xie.csv").open(encoding="ascii", newline="") as stream:
        yield "xie", [Observation(r["formula"], "L21", int(r["Nv"]), ticks(r["L21"]))
                      for r in csv.DictReader(stream)]
    yield "faleev", [Observation(name, "L21", p.nv, value)
                     for p in faleev() if not p.a.startswith("Ni")
                     for name, value in ((p.a, p.left), (p.b, p.right))]


def prospect(rows, rule):
    """Generate unscored ternary tests using the observed Y and Z vocabularies."""
    seen = {r.formula for r in external()}
    seen.update(r.formula for _, test in challenges() for r in test)
    seen.update(s for p in faleev() for s in (p.a, p.b))
    y_values, z_values = (sorted({r.elements[i] for r in rows}) for i in (1, 2))
    low, high = rule
    tests = []
    for (a, b), y, z in product((("Fe", "Ru"), ("Co", "Rh")), y_values, z_values):
        names = (a+"2"+y+z, b+"2"+y+z)
        if y in (a, b) or not seen.isdisjoint(names):
            continue
        nv = 2*GROUP[a] + GROUP[y] + GROUP[z]
        if (low is not None and nv < low) or (high is not None and GROUP[y] >= high):
            tests.append(dict(a=names[0], b=names[1], nv=nv))
    return tests


def run():
    data = panels()
    rows = data["L21"]
    pairs = study(data)
    buf = StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["split", "held_out", "formula", "observed", *MODELS,
                     "valence_rule", "enriched_rule"])

    def record(split, group, test, rules, ledger):
        for r in test:
            writer.writerow([split, group, r.formula, r.moment / UNIT,
                             *(v / UNIT for v in ledger[r.formula]), *rules])

    validation = {}
    for split in SPLITS:
        validation[split], rules, ledger = grouped(rows, split)
        chosen = {g: pair for g, *pair in rules}
        for group, test in partitions(rows, split):
            record(split, group, test, chosen[group], ledger)

    sources = {}
    for name, test in challenges():
        # Deliberately conservative across papers: purge whole valence series.
        blocked = {r.features[1:3] for r in test}
        train = [r for r in rows if r.features[1:3] not in blocked]
        rules, ledger = evaluate(train, test)
        record("source", name, test, rules, ledger)
        sources[name] = dict(training=len(train), rules=rules, **compare(test, ledger))

    extras = [(), ("periodX",), ("periodZ",), ("periodX", "periodZ"),
              ("chiX",), ("periodX-Z",), ("radiusX-Z",)]
    files = ["galanakis.csv", "l21.csv", "controls.csv", "xie.csv", "elements.csv", "faleev.csv"]
    predictions = buf.getvalue()
    report = dict(
        scope="sampled", unit="mu_B/f.u.", band=BAND / UNIT,
        inputs_lf_sha256={name: sha256((DATA / name).read_bytes().replace(
            b"\r\n", b"\n")).hexdigest() for name in files},
        ledger_sha256=sha256(predictions.encode()).hexdigest(),
        limits={"+".join(k) or "valence": capacity(rows, k) for k in extras},
        fitted={name: str(rule) for name, rule in fit(rows).items()},
        validation=validation, sources=sources, substitutions=pairs,
        unscored_drop_predictions=prospect(rows, pairs["drop"]["fitted"]))
    return report, predictions


def explorer(report):
    scores = [dict(split=SPLITS[k], n=d["n"], **{m: d[m]["hits"] for m in MODELS[:3]})
              for k, d in report["validation"].items()]
    payload = dict(panels=report["substitutions"]["pairs"], scores=scores,
                   drop=report["substitutions"]["drop"])
    template = Path(__file__).with_name("composition.html").read_text(encoding="utf-8")
    return template.replace("__DATA__", json.dumps(payload, allow_nan=False))


def render(report):
    return json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path, help="write the complete study")
    parser.add_argument("--predictions", type=Path, help="write per-formula held-out predictions")
    parser.add_argument("--html", type=Path, help="write a standalone interactive explorer")
    parser.add_argument("--check", action="store_true", help="check report and prediction hash")
    args = parser.parse_args()
    report, predictions = run()
    serialized = render(report)
    if args.check:
        stored = DATA.parents[2] / "experiments" / "magnetics" / "composition.json"
        if serialized != stored.read_text(encoding="utf-8"):
            parser.error("composition report differs from the tracked result")
        print("Reproduced composition study")
    for path, content in ((args.json, serialized), (args.predictions, predictions)):
        if path:
            path.write_bytes(content.encode())
    if args.html:
        args.html.write_bytes(explorer(report).encode())
    print("Retrospective L21 | hits among 313 |", *MODELS)
    for key, scores in report["validation"].items():
        print(key, *(scores[m]["hits"] for m in MODELS))
    print("Matched X substitutions, full archive", report["substitutions"]["full_archive"])


if __name__ == "__main__":
    main()
