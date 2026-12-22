"""Read DFT moment magnitudes. Keep structural prototypes in distinct panels."""
import csv
from dataclasses import dataclass
from hashlib import sha256
import re

from .records import DATA, MIRROR_SHA256, UNIT, VALENCE, external, paper, ticks

GROUP = dict(VALENCE, Cu=11, Zn=12)
OTHER = {"Xa": "Inverse Heusler", "C1b": "Half Heusler"}


@dataclass(frozen=True)
class Observation:
    formula: str
    prototype: str
    nv: int
    moment: int

    def __post_init__(self):
        if self.prototype not in ("L21", *OTHER):
            raise ValueError("unsupported crystal ordering")
        x, y, z = self.elements
        n = (1 if self.prototype == "C1b" else 2) * GROUP[x] + GROUP[y] + GROUP[z]
        if self.nv != n or type(self.nv) is not int:
            raise ValueError(f"electron count mismatch for {self.formula}")
        if self.moment < 0 or type(self.moment) is not int:
            raise ValueError("expected a magnitude in integer ticks")

    @property
    def elements(self):
        atom = r"([A-Z][a-z]?)"
        count = "" if self.prototype == "C1b" else "2"
        match = re.fullmatch(atom + count + atom + atom, self.formula)
        if not match or not all(a in GROUP for a in match.groups()):
            raise ValueError(f"invalid site labels for {self.formula}")
        return match.groups()

    @property
    def features(self):
        x, y, z = self.elements
        return (self.nv, GROUP[x], GROUP[y], GROUP[z])


def project_controls(path):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != MIRROR_SHA256:
        raise ValueError("unrecognized raw CSV revision")
    lines = ["prototype,formula,Nv,muB"]
    for r in csv.DictReader(raw.decode().splitlines()):
        s = r["struct type"]
        if s in OTHER and r["heusler type"] == OTHER[s]:
            value = ticks(r["mu_b"]) / UNIT
            lines.append(f"{s},{r['formula']},{int(r['num_electron'])},{value:.4f}")
    return "\n".join(lines) + "\n"


def panels():
    excluded = {r.formula for group in paper() for r in group}
    primary = [Observation(r.formula, "L21", r.electrons, r.moment)
               for r in external() if r.formula not in excluded]
    result = {"L21": primary, "C1b": [], "Xa": []}
    with (DATA / "controls.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            s = row["prototype"]
            if s not in OTHER:
                raise ValueError("unexpected control structure")
            result[s].append(Observation(row["formula"], s, int(row["Nv"]), ticks(row["muB"])))
    for s, rows in result.items():
        if not rows or len({r.formula for r in rows}) != len(rows):
            raise ValueError(f"missing or repeated data within {s}")
    return result
