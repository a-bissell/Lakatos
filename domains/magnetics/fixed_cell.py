"""Read fixed-site, fixed-cell collinear Mn2TiSn SCFs from the Task 6 decks."""
from math import hypot, isclose, isfinite
from pathlib import Path
import re

from .qe_results import (CELL_TOL_A, HA_BOHR3_KBAR, HA_MEV, SPECIES, _flag,
                         _moments, _numbers, _one, _read_qexsd, _structure)


def _check_settings(inputs, fields, grid):
    """Check the electronic protocol, converting XML energy scales from Ha to Ry."""
    mesh = _one(inputs, "k_points_IBZ/monkhorst_pack")
    actual = [mesh.get(k) for k in ("nk1", "nk2", "nk3", "k1", "k2", "k3")]
    if actual != grid or grid[3:] != ["1", "1", "1"]:
        raise ValueError("XML k-point grid or shifts mismatch")
    smear = _one(inputs, "bands/smearing")
    if (fields.get("restart_mode") != "'from_scratch'"
            or inputs.findtext("control_variables/restart_mode", "").strip() != "from_scratch"
            or inputs.findtext("dft/functional", "").strip() != "PBE"
            or fields.get("occupations") != "'smearing'"
            or inputs.findtext("bands/occupations", "").strip() != "smearing"
            or fields.get("smearing") != "'mv'" or (smear.text or "").strip() != "mv"):
        raise ValueError("expected a fresh PBE calculation with cold smearing")
    scales = {"degauss": float(smear.get("degauss", "nan")),
              "ecutwfc": _numbers(_one(inputs, "basis/ecutwfc"))[0],
              "ecutrho": _numbers(_one(inputs, "basis/ecutrho"))[0]}
    for name, value in scales.items():
        if not isclose(2*value, float(fields.get(name, "nan")), rel_tol=1e-12):
            raise ValueError(f"XML {name} mismatch")


def _check_deck(inputs, output, data):
    """Match settings, starting polarization and both XML geometries to the deck."""
    params, cards = data.decode("ascii").split("ATOMIC_SPECIES\n")
    species, cards = cards.split("CELL_PARAMETERS angstrom\n")
    vectors, cards = cards.split("ATOMIC_POSITIONS crystal\n")
    atoms, grid = cards.split("K_POINTS automatic\n")
    fields = dict(re.findall(r"(?m)^\s*([\w()]+)\s*=\s*(\S+)", params))
    _check_settings(inputs, fields, grid.split())
    if (fields.get("calculation") != "'scf'" or fields.get("nspin") != "2"
            or fields.get("nat") != "8" or fields.get("ntyp") != "3"
            or not _flag(inputs, "spin/lsda") or _flag(inputs, "spin/noncolin")
            or _flag(inputs, "spin/spinorbit")):
        raise ValueError("expected collinear spin-polarized SCF")
    elements = [row.split() for row in species.splitlines()]
    species_node = _one(inputs, "atomic_species")
    declared = species_node.findall("species")
    if (species_node.get("ntyp") != "3" or len(declared) != 3
            or any(len(row) != 3 for row in elements)
            or [row[0] for row in elements] != ["Mn", "Ti", "Sn"]):
        raise ValueError("expected three atomic species")
    for i, ((name, _, pseudo), item) in enumerate(zip(elements, declared), 1):
        spin = float(fields.get(f"starting_magnetization({i})", "nan"))
        if (item.get("name") != name or item.findtext("pseudo_file", "").strip() != pseudo
                or not isclose(_numbers(_one(item, "starting_magnetization"))[0], spin,
                               rel_tol=0, abs_tol=1e-10)):
            raise ValueError("XML species or starting spin mismatch")

    cell = [list(map(float, row.split())) for row in vectors.splitlines()]
    sites = [row.split() for row in atoms.splitlines()]
    if (len(cell) != 3 or any(len(v) != 3 for v in cell)
            or any(len(row) != 4 for row in sites) or [row[0] for row in sites] != SPECIES):
        raise ValueError("expected three cell vectors and eight ordered atomic positions")
    cart = [[sum(float(f)*x for f, x in zip(site[1:], column)) for column in zip(*cell)]
            for site in sites]
    period = hypot(*cell[0])
    for node in (inputs, output):
        actual, positions = _structure(node, period)
        if any(not isclose(x, y, rel_tol=0, abs_tol=CELL_TOL_A)
               for a, b in zip(cell + cart, actual + positions) for x, y in zip(a, b)):
            raise ValueError("XML cell or positions differ from fixed input")
    return actual, positions


def _check_log(log, etot, moment, iterations):
    """Check the sole final energy, signed cell moment and SCF iteration count."""
    parts = re.split(r"(?m)^[ \t]*JOB DONE\.[ \t]*$", log)
    if len(parts) != 2 or parts[1].strip("\n\r \t=-"):
        raise ValueError("expected one completed PWscf run")
    final = re.split(r"(?m)^[ \t]*![ \t]+total energy\s*=\s*(\S+)\s+Ry\b", parts[0])
    if len(final) != 3:
        raise ValueError("expected a single SCF total energy")
    _, energy, tail = final
    result = re.findall(r"(?m)^[ \t]*total magnetization\s*=\s*(\S+)\s+Bohr mag/cell", tail)
    counts = re.findall(r"convergence has been achieved in\s+(\d+)\s+iterations?", tail)
    if len(result) != 1 or counts != [str(iterations)]:
        raise ValueError("missing final moment or inconsistent SCF iteration count")
    # Energies are printed in Ry. The signed total is rounded to 0.01 μB per cell.
    if (not isclose(float(energy.replace("D", "E")), 2*etot, rel_tol=0, abs_tol=1e-7)
            or not isclose(float(result[0]), 2*moment, rel_tol=0, abs_tol=.00500001)):
        raise ValueError("inconsistent final energy or magnetization in pw.out and XML")


def read_fixed(directory: Path, data: bytes):
    """Read one electronically converged SCF, reporting all mechanical residuals.

    The caller verifies the receipt and deck bytes. The cell and Cartesian
    coordinates are in Å, signed moment in μB/f.u. and energy in meV/atom.
    """
    try:
        log = (directory / "pw.out").read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise ValueError("missing pw.out") from exc
    root, version = _read_qexsd(directory / "scratch/mn2tisn.save/data-file-schema.xml", "scf")
    output = _one(root, "output")
    conv = _one(output, "convergence_info/scf_conv")
    iterations = int((_one(conv, "n_scf_steps").text or "").strip())
    if iterations < 1 or not _flag(conv, "convergence_achieved"):
        raise ValueError("SCF failed to converge")
    cell, positions = _check_deck(_one(root, "input"), output, data)
    etot = _numbers(_one(output, "total_energy/etot"))[0]
    moment, sites = _moments(output)
    _check_log(log, etot, moment, iterations)
    forces = _numbers(_one(output, "forces"), 24, 2.0)
    zz = _numbers(_one(output, "stress"), 9, HA_BOHR3_KBAR)[-1]
    energy = etot * HA_MEV / 8
    if not isfinite(energy):
        raise ValueError("non-finite energy per atom")
    return dict(version=version, c=cell[2][2], moment=moment, energy=energy,
                electronic_converged=True, iterations=iterations, cell_angstrom=cell,
                positions_angstrom=positions, site_moments_muB=sites, stress_zz_kbar=zz,
                max_force=max(map(abs, forces)), max_force_unit="Ry/Bohr")
