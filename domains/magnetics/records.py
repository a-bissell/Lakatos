"""Load signed and magnitude-only calculations into separate panels."""
import csv
import hashlib
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Optional


DATA = Path(__file__).with_name("data")
UNIT = 10_000  # ticks per Bohr magneton per formula unit
VALENCE = {
    "Sc": 3, "Ti": 4, "V": 5, "Cr": 6, "Mn": 7, "Fe": 8, "Ru": 8,
    "Co": 9, "Rh": 9, "Ni": 10, "Al": 3, "Ga": 3, "In": 3, "Tl": 3,
    "Si": 4, "Ge": 4, "Sn": 4, "Pb": 4, "P": 5, "As": 5, "Sb": 5,
}
MIRROR_SHA256 = "665becbf73df803de1029721dff443173c12c831e8c750ae412661341d767ea5"


def parse(formula):
    match = re.fullmatch(r"([A-Z][a-z]?)2([A-Z][a-z]?)([A-Z][a-z]?)", formula)
    if not match or not all(s in VALENCE for s in match.groups()):
        raise ValueError(f"unsupported X2YZ formula {formula!r}")
    return match.groups()


def ticks(value):
    try:
        x = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"invalid value {value!r}") from exc
    if not x.is_finite() or abs(x) > 100:
        raise ValueError(f"non-finite or out of range {value!r}")
    scaled = x * UNIT
    if abs(scaled - round(scaled)) > Decimal("1e-8"):
        raise ValueError("more than four significant decimal places")
    return round(scaled)


@dataclass(frozen=True)
class Row:
    formula: str
    moment: int
    source: str
    magnitude: bool = False
    polarization: Optional[int] = None  # hundredths of a percent, diagnostic only

    def __post_init__(self):
        parse(self.formula)
        if type(self.moment) is not int or (self.magnitude and self.moment < 0):
            raise ValueError("inconsistent moment")
        if self.polarization is not None and (
                type(self.polarization) is not int or not 0 <= self.polarization <= 10000):
            raise ValueError("invalid polarization")

    @property
    def features(self):
        return tuple(VALENCE[s] for s in parse(self.formula))

    @property
    def electrons(self):
        x, y, z = self.features
        return 2*x + y + z

    def predict(self, model):
        value = UNIT * model(self.features)
        return abs(value) if self.magnitude else value


def _unique(rows):
    if not rows or len({r.formula for r in rows}) != len(rows):
        raise ValueError("empty panel or duplicate formula within panel")
    return rows


def paper(path=DATA / "galanakis.csv"):
    with path.open(encoding="utf-8", newline="") as stream:
        rows = _unique([Row(r["formula"], ticks(r["signed_muB"]), r["table"])
                        for r in csv.DictReader(stream)])
    if any(r.source not in {"I", "I+III", "III", "IV", "V"} for r in rows):
        raise ValueError("unknown source table")
    train = [r for r in rows if r.source in {"I", "I+III", "III"}]
    challenge = [r for r in rows if r.source in {"IV", "V"}]
    return train, challenge


def external(path=DATA / "l21.csv"):
    with path.open(encoding="utf-8", newline="") as stream:
        rows = []
        for r in csv.DictReader(stream):
            pol, partial = divmod(ticks(r["polarization_pct"]), 100)
            if partial:
                raise ValueError("expected polarization to two decimal places")
            obs = Row(r["formula"], ticks(r["moment_muB"]), "matminer", True, pol)
            if obs.electrons != int(r["num_electron"]):
                raise ValueError(f"valence mismatch for {obs.formula}")
            rows.append(obs)
    return _unique(rows)


def project_csv(path):
    """Rebuild the normalized L21 subset from the pinned 1,153-row mirror."""
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != MIRROR_SHA256:
        raise ValueError("unrecognized raw CSV revision")
    reader = csv.DictReader(raw.decode("utf-8").splitlines())
    output = ["formula,num_electron,moment_muB,polarization_pct"]
    for r in reader:
        if (r["heusler type"], r["struct type"]) == ("Full Heusler", "L21"):
            value = ticks(r["mu_b"])
            pol = ticks(r["pol fermi"])
            if pol % 100:
                raise ValueError("unexpected polarization precision")
            output.append(f"{r['formula']},{int(r['num_electron'])},"
                          f"{value / UNIT:.4f},{pol / UNIT:.2f}")
    return "\n".join(output) + "\n"
