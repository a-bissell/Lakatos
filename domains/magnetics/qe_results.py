"""Read one completed, collinear Mn2TiSn PWscf vc-relax calculation.

QEXSD stores Hartree atomic units. Use the final output, never an intermediate
ionic step or the pre-refresh enthalpy. See QE's PW guide, section 3.4.
"""
from math import isfinite, sqrt
from pathlib import Path
import re
import xml.etree.ElementTree as ET

BOHR_A = 0.529177210903
HA_MEV = 27211.386245988
HA_BOHR3_KBAR = 294210.15697
CELL_TOL_A = 1e-6
FORCE_LIMIT = 0.0005  # Ry/Bohr per Cartesian component
STRESS_LIMIT = 0.5   # kbar on the only free cell coordinate
SPECIES = ["Mn"] * 4 + ["Ti"] * 2 + ["Sn"] * 2


def _one(node, path):
    items = node.findall(path)
    if len(items) != 1:
        raise ValueError(f"expected one {path} in {node.tag}")
    return items[0]


def _numbers(node, n=1, factor=1.0):
    values = [float(s.replace("D", "E").replace("d", "e")) * factor
              for s in (node.text or "").split()]
    if len(values) != n or not all(map(isfinite, values)):
        raise ValueError(f"expected {n} finite values in {node.tag}")
    return values


def _flag(node, path):
    value = (_one(node, path).text or "").strip().lower()
    if value not in ("true", "false", "1", "0"):
        raise ValueError(f"invalid flag {path}")
    return value in ("true", "1")


def _read_qexsd(path, calculation):
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        raise ValueError(f"unreadable QEXSD file {path}") from exc
    for node in root.iter():
        node.tag = node.tag.rsplit("}", 1)[-1]
    if root.tag != "espresso" or root.get("Units") != "Hartree atomic units":
        raise ValueError("expected QEXSD in Hartree atomic units")
    status = root.findall("exit_status") + root.findall("status")
    if len(status) != 1 or (status[0].text or "").strip() != "0":
        raise ValueError("missing or unsuccessful PWscf exit status")
    creator = _one(root, "general_info/creator")
    version = creator.get("VERSION", "").strip()
    if creator.get("NAME") != "PWSCF" or not version:
        raise ValueError("missing PWSCF version")
    control = _one(_one(root, "input"), "control_variables")
    if (_one(control, "calculation").text or "").strip() != calculation:
        raise ValueError(f"expected {calculation}")
    return root, version


def _read_xml(path):
    root, version = _read_qexsd(path, "vc-relax")
    return _one(root, "output"), version


def _structure(output, period):
    structure = _one(output, "atomic_structure")
    atoms = _one(structure, "atomic_positions").findall("atom")
    if (structure.get("nat") != "8" or [a.get("name") for a in atoms] != SPECIES
            or any(int(a.get("index", i)) != i for i, a in enumerate(atoms, 1))):
        raise ValueError("expected ordered Mn4 Ti2 Sn2 atoms")
    positions = [_numbers(a, 3, BOHR_A) for a in atoms]
    cell = [_numbers(_one(structure, f"cell/a{i}"), 3, BOHR_A) for i in (1, 2, 3)]
    d, c = period / sqrt(2), cell[2][2]
    expected = [[d, d, 0], [-d, d, 0], [0, 0, c]]
    if (not isfinite(period) or period <= 0 or c <= 0 or
            any(abs(x-y) > CELL_TOL_A for a, b in zip(cell, expected) for x, y in zip(a, b))):
        raise ValueError("cell violates the fixed (001) geometry")
    return cell, positions


def _moments(output):
    mag = _one(output, "magnetization")
    if not _flag(mag, "lsda") or _flag(mag, "noncolin") or _flag(mag, "spinorbit"):
        raise ValueError("expected collinear spin-polarized output")
    # 'absolute' is the integral of the absolute spin density, not |M|.
    total = _numbers(_one(mag, "total"))[0]
    sites = mag.findall("Scalar_Site_Magnetic_Moments/SiteMagnetization")
    if sites and (len(sites) != 8 or any(
            int(s.get("atom", i)) != i or s.get("species", el).strip() != el
            for i, (s, el) in enumerate(zip(sites, SPECIES), 1))):
        raise ValueError("inconsistent site moments")
    return total / 2, [_numbers(s)[0] for s in sites] or None


def _basis_shift(log, etot):
    """Reconcile the refreshed SCF with XML. Report the signed basis change."""
    if len(re.findall(r"(?m)^[ \t]*JOB DONE\.[ \t]*$", log)) != 1:
        raise ValueError("expected one completed PWscf run")
    parts = re.split(r"(?i)final scf calculation at the relaxed structure", log)
    if len(parts) != 2 or "JOB DONE." not in parts[-1]:
        raise ValueError("missing final SCF at the relaxed structure")
    pattern = r"(?im)^[ \t]*![ \t]+total energy\s*=\s*(\S+)\s+Ry\b"
    before, after = [re.findall(pattern, part) for part in parts]
    if not before or len(after) != 1:
        raise ValueError("expected a final total energy before and after basis refresh")
    old, new = (float(s.replace("D", "E")) for s in (before[-1], after[0]))
    if not isfinite(old) or not isfinite(new) or abs(new - 2*etot) > 1e-7:
        raise ValueError("inconsistent final energy in pw.out and XML")
    return (new-old) * HA_MEV / 16


def read_result(directory: Path, period: float):
    """Return c and Cartesian positions in Å, signed μB/f.u. and meV/atom.

    Incomplete or incompatible outputs raise ValueError. A completed run
    that misses a convergence check returns converged=False for diagnosis.
    """
    try:
        log = (directory / "pw.out").read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise ValueError("missing pw.out") from exc
    output, version = _read_xml(directory / "scratch/mn2tisn.save/data-file-schema.xml")
    etot = _numbers(_one(output, "total_energy/etot"))[0]
    shift = _basis_shift(log, etot)
    cell, positions = _structure(output, period)
    moment, sites = _moments(output)
    info = _one(output, "convergence_info")
    electronic = _flag(info, "scf_conv/convergence_achieved")
    ionic = _flag(info, "opt_conv/convergence_achieved")
    forces = _numbers(_one(output, "forces"), 24, 2.0)
    max_force = max(map(abs, forces))
    zz = _numbers(_one(output, "stress"), 9, HA_BOHR3_KBAR)[-1]
    converged = electronic and ionic and max_force <= FORCE_LIMIT and abs(zz) <= STRESS_LIMIT
    return dict(version=version, c=cell[2][2], moment=moment, energy=etot * HA_MEV / 8,
                converged=converged, electronic_converged=electronic, ionic_converged=ionic,
                cell_angstrom=cell, positions_angstrom=positions, site_moments_muB=sites,
                stress_zz_kbar=zz, max_force=max_force, max_force_unit="Ry/Bohr",
                basis_shift_meV_atom=shift)
