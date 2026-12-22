"""Independent collinear Mn2TiSn film relaxations using Quantum ESPRESSO."""
from hashlib import sha256
import json
from math import sqrt
from pathlib import Path
from urllib.request import urlopen

from .strain_kit import seeds

BASE = "https://pseudopotentials.quantum-espresso.org/upf_files/"
# Species order matches the eight-atom DXMag structures. PAW, scalar PBE.
POTENTIALS = (
    ("Mn", 54.938044, 15, "Mn.pbe-spn-kjpaw_psl.0.3.1.UPF",
     "138c054b28b6869efc6439afef9224390592af57ff6f5f8c043bedd89dd4ab7c"),
    ("Ti", 47.867, 12, "Ti.pbe-spn-kjpaw_psl.1.0.0.UPF",
     "6f97c81d27b063715dac8214c3d983608c1cc1a2d7f9a4b00eea25c67d1ffd7e"),
    ("Sn", 118.710, 14, "Sn.pbe-dn-kjpaw_psl.1.0.0.UPF",
     "eb7ea00897161918812d50217c791eac0abea1d8cdee8655f6d1a294bb9c8a77"),
)
PERIODS = (4.21, 4.29)
# Wavefunction, density and smearing width in Ry. Half-shifted grids.
PROFILES = {
    "pilot": (55, 600, 0.02, (4, 4, 4)),
    "baseline": (70, 700, 0.015, (8, 8, 6)),
    "tight": (85, 850, 0.01, (12, 12, 8)),
}


def digest(data):
    return sha256(data).hexdigest()


def potentials(folder, fetch=False):
    if fetch:
        folder.mkdir(parents=True, exist_ok=True)
    for _, _, _, name, expected in POTENTIALS:
        path = folder / name
        if not path.exists() and fetch:
            with urlopen(BASE + name, timeout=90) as response:
                data = response.read()
            if digest(data) != expected:
                raise ValueError(f"unexpected download for {name}")
            with path.open("xb") as f:
                f.write(data)
        if digest(path.read_bytes()) != expected:
            raise ValueError(f"incorrect pseudopotential {path}")


def deck(row, period, profile):
    return make_input(row, period, PROFILES[profile])


def make_input(row, period, settings, *, scf=False):
    """Render identical atom, species and electronic cards for either job type."""
    cutoff, rho, width, grid = settings
    cell = json.loads(row["cell"])
    pos = json.loads(row["positions"])
    spins = json.loads(row["local magnetization"])
    labels = ["Mn"]*4 + ["Ti"]*2 + ["Sn"]*2
    if row["numbers"] != "[25 25 25 25 22 22 50 50]" or len(pos) != len(spins) or len(pos) != 8:
        raise ValueError("expected ordered Mn4 Ti2 Sn2")
    start = []
    for i, (label, _, valence, _, _) in enumerate(POTENTIALS, 1):
        values = {m for x, m in zip(labels, spins) if x == label}
        if len(values) != 1:
            raise ValueError("inequivalent moments require distinct species")
        start.append(f" starting_magnetization({i}) = {values.pop()/valence:.12f}")
    species = [f"{x} {mass} {name}" for x, mass, _, name, _ in POTENTIALS]
    positions = [x + " " + " ".join(f"{v:.14f}" for v in xyz) for x, xyz in zip(labels, pos)]
    d = period/sqrt(2)
    relax = [
        "&IONS", " ion_dynamics = 'bfgs'", "/",
        "&CELL", " cell_dynamics = 'bfgs'", " cell_dofree = 'z'",
        " press = 0.0", " press_conv_thr = 0.25", "/",
    ]
    calculation = "scf" if scf else "vc-relax"
    return "\n".join([
        "&CONTROL", f" calculation = '{calculation}'", " restart_mode = 'from_scratch'",
        " prefix = 'mn2tisn'", " outdir = './scratch/'", " pseudo_dir = '../../pseudo/'",
        " tstress = .true.", " tprnfor = .true.", " disk_io = 'low'",
        *([] if scf else [" nstep = 60"]),
        " etot_conv_thr = 1.0d-5", " forc_conv_thr = 2.0d-4", "/",
        "&SYSTEM", " ibrav = 0", " nat = 8", " ntyp = 3", " nspin = 2",
        *start, f" ecutwfc = {cutoff}", f" ecutrho = {rho}",
        " occupations = 'smearing'", " smearing = 'mv'", f" degauss = {width}", "/",
        "&ELECTRONS", " conv_thr = 1.0d-8", " mixing_beta = 0.35",
        " electron_maxstep = 160", "/",
        *([] if scf else relax),
        "ATOMIC_SPECIES", *species, "CELL_PARAMETERS angstrom",
        f"{d:.14f} {d:.14f} 0", f"{-d:.14f} {d:.14f} 0", f"0 0 {cell[2][2]:.8f}",
        "ATOMIC_POSITIONS crystal", *positions,
        "K_POINTS automatic", " ".join(map(str, grid)) + " 1 1 1", "",
    ]).encode("ascii")


def jobs(profile):
    for period in PERIODS:
        for row in seeds():
            seed = row["UUID"][:8]
            yield f"a{period:.2f}-{seed}", row, period, deck(row, period, profile)
