"""Element-only inputs from matminer's Magpie tables. See data/elements.md."""
import csv
from dataclasses import dataclass
from hashlib import sha256

from .branch_data import GROUP
from .records import DATA

ELEMENT_SHA256 = "1d740f9bad0db9de796d90e6b90cd737122f0832ee15c682afda63e825ee04b2"
ATOMIC_NUMBER = {
    "Al": 13, "Si": 14, "P": 15, "Sc": 21, "Ti": 22, "V": 23, "Cr": 24,
    "Mn": 25, "Fe": 26, "Co": 27, "Ni": 28, "Cu": 29, "Zn": 30, "Ga": 31,
    "Ge": 32, "As": 33, "Ru": 44, "Rh": 45, "In": 49, "Sn": 50, "Sb": 51,
    "Tl": 81, "Pb": 82,
}
TABLES = ("Row", "CovalentRadius", "Electronegativity", "AtomicWeight",
          "NsValence", "NpValence", "NdValence", "NfValence")


@dataclass(frozen=True)
class Element:
    period: int
    radius: int  # covalent radius, pm
    chi: float  # Pauling
    mass: float  # relative atomic mass
    # Magpie includes some filled inner shells. Keep GROUP for electron counts.
    s: int
    p: int
    d: int
    f: int


def project_elements(directory):
    """Extract one line per atomic number from a local Magpie checkout."""
    tables = [(directory / f"{name}.table").read_text(encoding="utf-8").splitlines()
              for name in TABLES]
    lines = ["symbol,period,radius,chi,mass,s,p,d,f"]
    for symbol, z in ATOMIC_NUMBER.items():
        fields = [table[z - 1].strip() for table in tables]
        lines.append(",".join([symbol, *fields]))
    return "\n".join(lines) + "\n"


def load_elements(path=DATA / "elements.csv"):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != ELEMENT_SHA256:
        raise ValueError("unrecognized elemental projection")
    rows = csv.reader(raw.decode("ascii").splitlines())
    next(rows)
    elements = {
        symbol: Element(int(period), int(radius), float(chi), float(mass),
                        int(s), int(p), int(d), int(f))
        for symbol, period, radius, chi, mass, s, p, d, f in rows
    }
    if set(elements) != set(GROUP):
        raise ValueError("elemental projection must cover exactly the panel vocabulary")
    return elements
