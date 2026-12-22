"""Project DXMag into two energy-ranked screens without imputing missing moments."""
from collections import Counter, defaultdict
import csv
from dataclasses import asdict, dataclass
from decimal import Decimal
import gzip
from hashlib import sha256
from io import StringIO
import json
from math import dist
import re

from .challenge_data import ORIGINAL_HASH, pinned
from .records import DATA

WINDOWS = DATA / "state_windows.json.gz"
CUBIC = "Fm-3m"
SYMMETRY = {"full": {CUBIC, "I4/mmm"}, "inverse": {"F-43m", "I-4m2"}}
PANELS = ("regular", "all")
FORMULA = re.compile(r"([A-Z][a-z]?)2([A-Z][a-z]?)([A-Z][a-z]?)")
# Keep contrasts down to 0.5 muB and energy separations up to 20 meV/atom.
# Convert inputs exactly before applying the inclusive cuts.
SCALE = 10**9


def scaled(value, factor=1):
    v = Decimal(value) * factor * SCALE
    if not v.is_finite():
        raise ValueError("nonfinite state")
    return round(v)


def geometry(cell, n):
    """Per-atom volume and the length of the in-plane (001) repeat in angstrom."""
    (a, b, c), (d, e, f), (g, h, i) = cell
    volume = abs(a*(e*i-f*h) - b*(d*i-f*g) + c*(d*h-e*g)) / n
    # Four-atom fcc primitive cells have the in-plane vector last.
    # In the eight-atom tetragonal representation it is first.
    vec = cell[2] if n == 4 else cell[0]
    p = dist(vec, (0, 0, 0))
    if volume <= 0 or p <= 0 or abs(vec[2]) > 1e-3:
        raise ValueError("unexpected cell orientation")
    second = (a-d, b-e, c-f) if n == 4 else cell[1]
    if (abs(second[2]) > 1e-3 or abs(dist(second, (0, 0, 0)) - p) > 1e-3
            or abs(sum(x*y for x, y in zip(vec, second))) > 1e-3):
        raise ValueError("expected square basal metric")
    return round(p, 10), round(volume, 10)


@dataclass(frozen=True)
class State:
    uid: str
    kind: str
    sg: str
    n: int
    energy: int              # scaled meV per atom
    magnitude: int | None    # scaled muB per formula unit
    hull: float              # reported meV per atom
    p: float                 # square repeat, angstrom
    v: float                 # volume per atom, angstrom cubed
    phonon: str
    fixmag: str
    local: list

    @property
    def m(self):
        return None if self.magnitude is None else self.magnitude / SCALE


def parse_state(r):
    n = int(r["number of atoms in the cell"])
    kind, sg = r["type"], r["space group symbol"]
    if sg not in SYMMETRY[kind] or n not in (4, 8):
        raise ValueError("unexpected structure")
    moment = r["total magnetization (muB/f.u.)"]
    total = r["total magnetization (muB/cell)"]
    if bool(moment) != bool(total) or (moment and
            abs(Decimal(moment)*n - Decimal(total)*4) > Decimal("1e-9")):
        raise ValueError("inconsistent moment units")
    p, v = geometry(json.loads(r["cell"]), n)
    loc = json.loads(r["local magnetization"])
    if loc and len(loc) != n:
        raise ValueError("local moment count mismatch")
    return State(r["UUID"], kind, sg, n, scaled(r["energy (eV/atom)"], 1000),
                 abs(scaled(moment)) if moment else None,
                 round(float(r["hull distance (eV/atom)"])*1000, 9), p, v,
                 r["phonon stable (commensurate)"], r["fixmag"], loc)


def rank(rows, panel):
    if panel not in PANELS:
        raise ValueError("unknown panel")
    order = sorted((r for r in rows if panel == "all" or r.sg == CUBIC),
                   key=lambda r: (r.energy, r.uid))
    if not order or (len(order) > 1 and order[0].energy == order[1].energy):
        raise ValueError("missing or tied energy minimum")
    return order


def contrasts(rows, max_gap=10, min_change=1):
    """Reference must be the energy minimum, even when its moment is missing."""
    ref = rows[0]
    if ref.magnitude is None:
        return
    for alt in rows[1:]:
        if (alt.magnitude is not None and alt.energy-ref.energy <= max_gap*SCALE
                and abs(alt.magnitude-ref.magnitude) >= min_change*SCALE):
            yield ref, alt


def project(path):
    """Check the entire release. Keep exact windows and coverage counts offline."""
    raw = pinned(path, ORIGINAL_HASH)
    groups = defaultdict(list)
    ids = set()
    for row in csv.DictReader(StringIO(raw.decode("utf-8-sig"))):
        uid = row["UUID"]
        if not uid or uid in ids:
            raise ValueError("duplicate or blank UUID")
        ids.add(uid)
        formula = row["composition"]
        atoms = FORMULA.fullmatch(formula)
        if (row["type"] in SYMMETRY and atoms and len(set(atoms.groups())) == 3):
            groups[formula].append(parse_state(row))

    coverage = {k: Counter() for k in PANELS}
    windows = {}
    for formula, batch in sorted(groups.items()):
        selected = {}
        for panel in PANELS:
            rows = rank(batch, panel)
            c = coverage[panel]
            c["compositions"] += 1
            c["rows"] += len(rows)
            c["missing_rows"] += sum(r.magnitude is None for r in rows)
            ref = rows[0]
            c["missing_minimum"] += ref.magnitude is None
            c["measured_minimum"] += ref.magnitude is not None
            c["comparable"] += (ref.magnitude is not None and
                                any(r.magnitude is not None for r in rows[1:]))
            c["comparable_10"] += (ref.magnitude is not None and any(
                r.magnitude is not None and r.energy-ref.energy <= 10*SCALE for r in rows[1:]))
            # Store every pair needed for sensitivity sweeps, plus its context.
            for a, b in contrasts(rows, 20, .5):
                selected[a.uid], selected[b.uid] = a, b
        if selected:
            # Preserve minima so filtering a second time never promotes a runner-up.
            for panel in PANELS:
                r = rank(batch, panel)[0]
                selected[r.uid] = r
            if formula == "Mn2TiSn":
                selected = {r.uid: r for r in batch}
            windows[formula] = [asdict(r) for r in rank(selected.values(), "all")]
    return dict(source=ORIGINAL_HASH, rows=len(ids), coverage=coverage, windows=windows)


def serialize(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def load(path=WINDOWS):
    content = gzip.decompress(path.read_bytes())
    obj = json.loads(content)
    if obj["source"] != ORIGINAL_HASH:
        raise ValueError("unrecognized DXMag release")
    groups = {f: [State(**r) for r in batch] for f, batch in obj.pop("windows").items()}
    return groups, dict(**obj, projection=sha256(content).hexdigest())
