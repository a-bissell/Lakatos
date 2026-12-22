"""Generate results and offline playback from exact observation-based policies."""
import argparse
import json
from itertools import chain
from math import inf
from pathlib import Path

from domains.micromaze.campaign import campaign
from domains.micromaze.cases import examples, label
from .audit import step

HERE = Path(__file__).resolve().parent


def pack(maze, mode, spots, report=False):
    c = maze.controller(mode, spots)
    r = c.solve(extra=10)
    if r is None:
        raise RuntimeError((mode, spots, "deadline range exhausted"))
    if r.horizon == inf:
        return None
    # Replay every path with the independent collision rule. Export decisions
    # by sensor history, never by the true position of a hidden start.
    tree = {}
    for state, t in zip(maze.starts, r.traces):
        prefix = ""
        for i, action in enumerate(chain(t["actions"], ["X"])):
            if state != t["states"][i]:
                raise AssertionError((mode, spots, state))
            if mode == "full":
                signal = ",".join(map(str, state))
            elif mode == "blind":
                signal = "*"
            else:
                signal = "".join(str(int(x in state if mode == "binary" else state[1] == x))
                                 for x in spots)
                if signal != t["readings"][i]:
                    raise AssertionError((prefix, signal, t))
            prefix += "/" + signal
            if mode != "full" and tree.setdefault(prefix, action) != action:
                raise AssertionError("policy depends on an unobserved start")
            if action != "X":
                state = step(maze.rows, state, action)
        if state != maze.goals or len(t["actions"]) > r.horizon:
            raise AssertionError("failed replay")
    lengths = [len(t["actions"]) for t in r.traces]
    if max(lengths) != r.horizon or r.pointwise != all(
            t == maze.dist[i] for t, i in zip(lengths, maze.initial)):
        raise AssertionError("incorrect summary")
    data = dict(time=r.horizon, strict=r.pointwise, spots=spots)
    if mode == "full":
        data["commands"] = [t["actions"] for t in r.traces]
    else:
        data["policy"] = tree
    if report:
        return data, r.traces
    return data


def generate():
    from .certify import certify
    records, named, cards = [], {}, []
    for name, title, m, mode, site in examples():
        full = pack(m, "full", [])
        blind = pack(m, "blind", [])
        placements = {}
        for x in m.cells:
            if x == site:
                placements[x], named[name] = pack(m, mode, [x], True)
            else:
                placements[x] = pack(m, mode, [x])
        extra = pack(m, "binary", [7, 21]) if name == "single" else None
        cards.append(dict(key=name, title=title, rows=m.rows, goals=m.goals, mode=mode,
                          starts=m.starts, site=site, full=full, blind=blind,
                          placements=placements, extra=extra))
        records.append(dict(name=name, rows=m.rows, goals=m.goals, starts=m.starts, mode=mode,
                            full=m.full, blind=blind["time"] if blind else None,
                            default=label(m, site), placements={
                                label(m, x): dict(time=p["time"], pointwise=p["strict"])
                                for x, p in placements.items()},
                            full_times=list(map(len, full["commands"])),
                            limited_traces=named[name]))
    verified = certify(named["crossing"], named["unknown"])
    result = dict(examples=records, independent=verified, lakatos=campaign())
    print("Checked all placements and observation histories.")
    return result, cards


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with retained artifacts")
    args = parser.parse_args()
    result, cards = generate()
    page = (HERE/"viewer.html.in").read_text(encoding="utf-8")
    data = json.dumps(cards, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    if page.count("__SCENARIOS__") != 1:
        raise ValueError("missing data slot")
    for filename, text in [
        ("results.json", json.dumps(result, indent=2, allow_nan=False)+"\n"),
        ("micromaze.html", page.replace("__SCENARIOS__", data)),
    ]:
        path = HERE / filename
        if args.check:
            if path.read_text(encoding="utf-8") != text:
                raise SystemExit(filename + " needs regeneration")
        else:
            path.write_bytes(text.encode("utf-8"))
        print("Verified" if args.check else "Wrote", filename)


if __name__ == "__main__":
    main()
