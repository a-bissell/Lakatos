"""Pinned, offline inputs to the six previously committed predictions."""
import csv
from dataclasses import dataclass
from decimal import Decimal
import gzip
from hashlib import sha256
from io import StringIO
from itertools import product
import json

from .records import DATA, parse

STUDIES = DATA.parents[2] / "experiments" / "magnetics"
FREEZE = "7fd3388882461b78b3990a3082475bfa6caadf49"
REPORT_HASH = "c79a2436db6056cec89cfb52cd79e21f33b9ac78fcbb8ffd297c9fc8418dcab5"
ARCHIVE_HASH = "43dedb645b4ab94ca68e98ac8ef65744aef9fb613de95d4adc4a0459d5e6d194"
NGUYEN_HASH = "ee1f896405dad7559bff36d7f2b149236882505d2c49700e4acf9f92e755ff42"
ORIGINAL_HASH = "ecccf7616fa529ed04b70904d3ba74a35b2db6f8e49078939c54b455872387a5"
DX = DATA / "dxmag.csv"
NG = DATA / "nguyen.csv"
GI = DATA / "gillessen.csv"
Y = ("Sc", "Ti", "V", "Cr", "Mn", "Fe", "Co", "Ni")
Z = ("Al", "Ga", "In", "Si", "Ge", "Sn", "P", "As", "Sb")


def pinned(path, digest, normalize=False):
    raw = path.read_bytes()
    if normalize:
        raw = raw.replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"unrecognized revision of {path.name}")
    return raw


def freeze(path=STUDIES / "composition.json"):
    report = json.loads(pinned(path, REPORT_HASH, normalize=True))
    pairs = [(r["a"], r["b"]) for r in report["unscored_drop_predictions"]]
    rule = tuple(report["substitutions"]["drop"]["fitted"])
    if len(set(pairs)) != 6 or rule != (24, 8) or report["band"] != 0.15:
        raise ValueError("unexpected frozen task")
    return pairs, rule


def universe():
    """Exploratory ternary controls. Group membership is independent of labels."""
    for (a, b), y, z in product((("Fe", "Ru"), ("Co", "Rh")), Y, Z):
        if y not in (a, b):
            yield a+"2"+y+z, b+"2"+y+z


def encode(header, rows):
    out = StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(sorted(rows))
    return out.getvalue()


def project_dx(path):
    """Keep all states of the twelve targets, plus regular cubic controls."""
    targets = {f for pair in freeze()[0] for f in pair}
    controls = {f for pair in universe() for f in pair}
    raw = gzip.decompress(pinned(path, ARCHIVE_HASH))
    rows = []
    for r in json.loads(raw, parse_float=Decimal):
        if r[2] != "dx" or r[5] not in ("full · PBE", "inverse · PBE"):
            continue
        formula, per_atom, _, uid, sg, family, _, (_, hull) = r
        if formula in targets or (formula in controls and sg == "Fm-3m" and family == "full · PBE"):
            rows.append((formula, uid, family.split()[0], sg, per_atom, hull))
    return encode(("formula", "uuid", "type", "sg", "abs_muB_atom", "hull_eV_atom"), rows)


def project_nguyen(path):
    """Keep both cubic orderings in the audit file. Only l21 can be scored."""
    raw = pinned(path, NGUYEN_HASH, normalize=True)
    allowed = {f for pair in universe() for f in pair}
    rows = []
    for r in csv.DictReader(StringIO(raw.decode("utf-8"))):
        f = r["Chemical Formula X2YZ"]
        if f not in allowed:
            continue
        if parse(f) != (r["X"], r["Y"], r["Z"]):
            raise ValueError("site assignment changed")
        rows.append((f, r["Structure Type"], r["Total Magnetic Moments (muB)"]))
    return encode(("formula", "ordering", "muB_fu"), rows)


@dataclass(frozen=True)
class State:
    formula: str
    uid: str
    kind: str
    sg: str
    moment: Decimal  # magnitude per X2YZ
    hull: Decimal  # eV/atom, comparable within a formula

    @property
    def regular(self):
        return self.kind == "full" and self.sg == "Fm-3m"


def states(path=DX):
    result = {}
    with path.open(encoding="ascii", newline="") as stream:
        for r in csv.DictReader(stream):
            f, uid = r["formula"], r["uuid"]
            parse(f)
            moment = 4 * Decimal(r["abs_muB_atom"])
            hull = Decimal(r["hull_eV_atom"])
            if not moment.is_finite() or moment < 0 or not hull.is_finite():
                raise ValueError("invalid DXMag moment or hull distance")
            if uid in result or not uid:
                raise ValueError("missing or duplicate DXMag UUID")
            result[uid] = State(f, uid, r["type"], r["sg"], moment, hull)
    return list(result.values())


def verify_original(path):
    """Optional audit of every projected UUID against the upstream NIMS CSV."""
    raw = pinned(path, ORIGINAL_HASH)
    expected = {s.uid: s for s in states()}
    for r in csv.DictReader(StringIO(raw.decode("utf-8-sig"))):
        state = expected.pop(r["UUID"], None)
        if state is None:
            continue
        n = int(r["number of atoms in the cell"])
        moment = 4 * abs(Decimal(r["total magnetization (muB/cell)"])) / n
        if ((r["composition"], r["type"], r["space group symbol"]) !=
                (state.formula, state.kind, state.sg)
                or abs(moment - state.moment) > Decimal("0.00000000021")
                or Decimal(r["hull distance (eV/atom)"]) != state.hull):
            raise ValueError(f"mismatch for {state.uid}")
    if expected:
        raise ValueError("missing projected UUIDs in upstream file")


def source(path):
    result = {}
    with path.open(encoding="utf-8", newline="") as stream:
        for r in csv.DictReader(stream):
            f, order, moment = r["formula"], r["ordering"], Decimal(r["muB_fu"])
            if f in result or order not in ("l21", "xa") or not moment.is_finite():
                raise ValueError("ambiguous external record")
            result[f] = (order, abs(moment))
    return result
