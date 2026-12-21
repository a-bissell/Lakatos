"""Emit the untrusted witness data used by Lean. Run with --check to compare."""
import json
import sys
from functools import lru_cache
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from information_reverse import digits, extend, predecessors, states_ordered
from information_certificate import decode


def graph():
    data = json.loads((HERE.parent / "experiments/information-cover.json").read_text())
    nodes = list(map(decode, data["nodes"]))
    steps = data["step"]
    root = len(nodes)
    # Append the depth 0, 1 and 2 levels in breadth-first order.
    for depth in range(3):
        for pos, word in enumerate(product(digits, repeat=depth)):
            node = (True, True, True, frozenset([None]))
            for pair in word:
                node = extend(node, *pair)
            if depth < 2:
                first = root + 1 + 9 * (len(nodes) - root)
                steps.append(list(range(first, first + 9)))
            else:
                steps.append(data["base"][9 * pos:9 * (pos + 1)])
            nodes.append(node)
    if len(nodes) > 2048 or root != 1127:
        raise ValueError("Check route width and the initial index in Information.lean")
    return nodes, steps, root


def prune(nodes, steps, root):
    """Seed terminal witnesses, then propagate their obligations back to parents."""
    kept = [set() for _ in nodes]
    for i, (same, mx, my, states) in enumerate(nodes[:root]):
        if mx or my:
            continue
        for equal in range(1 if same else 2):
            kept[i].add(min(s for s in states if s[3:5] == (0, 0)
                            and s[5:7] == s[:2] and s[7] == equal))
    while True:
        old = sum(map(len, kept))
        for i, targets in enumerate(steps):
            need = {(pair, t) for pair, j in zip(digits, targets) for t in kept[j]}

            def provides(s):
                return {(pair, t) for pair, t in need if t in predecessors(s, *pair)}

            for s in kept[i]:
                need -= provides(s)
            if not need:
                continue
            # Greedy set cover. Tie breaks are deterministic.
            can = {s: provides(s) for s in sorted(nodes[i][-1])}
            while need:
                s = max(can, key=lambda s: len(can[s] & need))
                if not can[s] & need:
                    raise ValueError(f"No witness at node {i}")
                kept[i].add(s)
                need -= can.pop(s)
        if old == sum(map(len, kept)):
            return kept


@lru_cache(None)
def rank(p, digit, q):
    """Recover one concrete gather for the edge from p to q."""
    i, j = digit
    c, d, sign, h, borrow, u, w, equal = q
    for a, b in digits:
        if (a == b) != equal:
            continue
        x, y = i - a + h, j - b + borrow
        left, right = a + u, b + w + sign
        if left % 3 == right % 3:
            continue
        if p is None:
            if left // 3 or right // 3 or x % 3 == y % 3 or c != x // 3 or d != y // 3:
                continue
        elif p != (c, d, sign, x // 3, y // 3, left // 3, right // 3, x % 3 == y % 3):
            continue
        return 3 * a + b
    raise ValueError("No legal rank pair")


INDEX = {s: i for i, s in enumerate(states_ordered)}
INDEX[None] = 0


def pack(kept, i, pair, j):
    # Low 11 bits select the child. Each subsequent base-3456 digit
    # encodes one parent state and a pair of ranks (384 * 9 choices).
    val = 0
    for q in reversed(sorted(kept[j])):
        p = next(p for p in sorted(kept[i]) if q in predecessors(p, *pair))
        val = 3456 * val + 9 * INDEX[p] + rank(p, pair, q)
    return val * 2048 + j


def fmt(xs):
    return "[" + ",".join(map(str, xs)) + "]"


def generate():
    nodes, steps, root = graph()
    kept = prune(nodes, steps, root)
    lines = ["""import Penalty
namespace Penalty.Cert
set_option maxRecDepth 10000
set_option maxHeartbeats 0
"""]
    for i, node in enumerate(nodes):
        level = 3 if i < root else 0 if i == root else 1 if i < root + 10 else 2
        flags = ", ".join(str(x).lower() for x in node[:3])
        routes = [pack(kept, i, pair, j) for pair, j in zip(digits, steps[i])]
        states = fmt(sorted(map(INDEX.get, kept[i])))
        lines.append(f"def v{i} : Tree := .leaf ⟨{level}, {flags}, {states}, {fmt(routes)}⟩")
    proofs = []

    def tree(ids):
        if len(ids) == 1:
            return f"v{ids[0]}"
        left, right = tree(ids[::2]), tree(ids[1::2])
        name = f"t{len(ids)}_{ids[0]}"
        lines.append(f"def {name} : Tree := .fork {left} {right}")
        if len(ids) > 4:
            proof = ("by decide +kernel" if len(ids) <= 9 else
                     f"Bool.and_eq_true_iff.mpr ⟨ok{left},ok{right}⟩")
            proofs.append(f"theorem ok{name} : checkTree tab {name} = true := {proof}")
        return name

    name = tree(list(range(len(nodes))))
    lines.append(f"def tab := {name}")
    lines.extend(proofs)
    lines.append(f"theorem checked : checkTree tab tab = true := ok{name}")
    lines.append("end Penalty.Cert")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    target = HERE / "Certificate.lean"
    output = generate()
    if sys.argv[1:] == ["--check"]:
        if output != target.read_text(encoding="utf8"):
            raise SystemExit("Certificate differs")
        print("Certificate matches")
    elif len(sys.argv) == 1:
        target.write_text(output, encoding="utf8")
    else:
        raise SystemExit("Usage: generate.py [--check]")
