"""Portable witnesses for the reverse invariant. Verification does not run search."""
import json
from itertools import product
from pathlib import Path
import sys

from information_reverse import accepts, check, digits, extend, states_ordered


def roots():
    for word in product(digits, repeat=3):
        node = (True, True, True, frozenset([None]))
        for x, y in word:
            node = extend(node, x, y)
        yield node


def encode(node):
    return [int(node[0]), int(node[1]), int(node[2]),
            format(sum(1 << i for i, s in enumerate(states_ordered) if s in node[3]), "096x")]


def decode(row):
    same, mx, my, mask = row
    value = int(mask, 16)
    node = (bool(same), bool(mx), bool(my),
            frozenset(s for i, s in enumerate(states_ordered) if (value >> i) & 1))
    if encode(node) != row:
        raise ValueError("noncanonical node")
    return node


def covers(small, large):
    return small[:3] == large[:3] and small[3] <= large[3]


def build():
    nodes = sorted(check(), key=encode)

    def witness(child):
        return next(i for i, small in enumerate(nodes) if covers(small, child))

    return {"nodes": [encode(node) for node in nodes],
            "base": [witness(root) for root in roots()],
            "step": [[witness(extend(node, x, y)) for x, y in digits] for node in nodes]}


def verify(data):
    nodes = [decode(row) for row in data["nodes"]]

    def require(i, child):
        if type(i) is not int or not 0 <= i < len(nodes) or not covers(nodes[i], child):
            raise ValueError("missing or invalid subset witness")

    if len(data["base"]) != 729 or len(data["step"]) != len(nodes):
        raise ValueError("incorrect dimensions")
    for i, root in zip(data["base"], roots()):
        require(i, root)
    for node, row in zip(nodes, data["step"]):
        if not accepts(node) or len(row) != 9:
            raise ValueError("terminal or row failure")
        for i, (x, y) in zip(row, digits):
            require(i, extend(node, x, y))
    print(f"PASS: {len(nodes)} nodes, 729 base cases, {9*len(nodes)} transitions")


if __name__ == "__main__":
    path = Path(__file__).parent / "experiments" / "information-cover.json"
    if sys.argv[1:] == ["--build"]:
        data = build()
        verify(data)
        path.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="ascii")
    elif sys.argv[1:]:
        raise SystemExit("Usage: python information_certificate.py [--build]")
    verify(json.loads(path.read_text(encoding="ascii")))
