"""Export Mn2TiSn (001) starting cells and collinear spin seeds for a DFT test."""
import argparse
import csv
from io import StringIO
import json
from math import sqrt
from pathlib import Path

from .challenge_data import ORIGINAL_HASH, pinned
from .records import DATA

PROJECTION_HASH = "e46d4633ee7d986c07a2c7aab391af0041736b74c1e7095c731aa11ddd9925c8"
SOURCE = DATA / "strain_seeds.csv"
IDS = (
    "d1dac882-60e9-419c-9da6-d8ea84ec8ddb",
    "0654f0a6-8c66-4e30-b720-31a29db20989",
    "1655479a-cec3-4e43-a349-1540f71caf0c",
)
FIELDS = ("UUID", "composition", "type", "space group symbol", "cell",
          "positions", "numbers", "local magnetization")


def project(path):
    """Extract the three regular seeds without changing the DXMag atom order."""
    raw = pinned(path, ORIGINAL_HASH)
    found = {}
    for r in csv.DictReader(StringIO(raw.decode("utf-8-sig"))):
        uid = r["UUID"]
        if uid in IDS:
            if uid in found:
                raise ValueError("duplicate DXMag seed")
            found[uid] = [r[f] for f in FIELDS]
    if set(found) != set(IDS):
        raise ValueError("missing DXMag seed")
    stream = StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(found[uid] for uid in IDS)
    return stream.getvalue().encode()


README = """# Mn₂TiSn · (001) strain test

These 27 starting points contain no new DFT results. The 9 square in-plane
periods run from 4.21 to 4.29 Å in 0.01 Å steps. Compare all three regular
Heusler seeds at each period. The cubic-like and two tetragonal names in
the manifest describe the source structures before imposing the in-plane cell.

## Question to test

At 4.21 Å the illustrative elastic model favors the tetragonal-like family.
At 4.29 Å it favors the cubic-like family. Run all three seeds at both
endpoints first. A common final state, a loss of moment contrast or an
unchanged energy ordering would challenge the proposed mechanism. Check
the [hexagonal competitor seen in bulk](https://doi.org/10.1063/1.3672395)
separately before making a film-growth prediction.

## Geometry and spins

Each POSCAR uses 8 atoms (2 formula units), Mn₄Ti₂Sn₂, in DXMag order.
The in-plane period is the length of each of the first two cell vectors
along [110] and [−110]. Their square axes are rotated 45° from the
conventional cubic axes. The corresponding cubic edge is √2 times that
period. Each starting cell retains its own original c and fractional
positions. The percentage in the manifest is relative to that seed’s
own relaxed in-plane length.

MAGMOM is a one-line INCAR fragment seeded from the signed, site-projected
DXMag moments. They are initial guesses. Their sum can differ from the
total cell moment. This kit omits POTCAR, KPOINTS and complete INCAR files.
See [POSCAR](https://vasp.at/wiki/index.php/POSCAR) and
[MAGMOM](https://vasp.at/wiki/index.php/MAGMOM).

## Validation protocol

Use consistently converged spin-polarized settings and matching Mn, Ti, Sn
potentials. Start each seed independently without reusing magnetic restart
files from other seeds. Hold both in-plane vectors fixed and relax c along
[001] and all internal coordinates. The supplied files alone do not enforce
these constraints. Check the final cell, forces and out-of-plane stress.
Try additional spin alignments and moment scales to test for missed states.

At each common in-plane period compare converged energies per atom, c,
site moments and the absolute cell moment divided by two in μB per formula
unit. Keep failed runs and branches that collapse to the same solution.
Refine any apparent energy crossing and verify it against numerical error.
A crossing alone does not establish a switchable film or phase stability.

## Provenance

Adapted from the [NIMS Spin Theory Group DXMag Computational HeuslerDB](
https://www.nims.go.jp/group/spintheory/database/), ternary release
2026-09-16, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
See [Xiao and Tadano (2025)](https://doi.org/10.1016/j.actamat.2025.121312).
The manifest identifies the original records and the imposed changes.
"""


def seeds(original=None):
    data = pinned(SOURCE, PROJECTION_HASH, normalize=True)
    if original is not None and project(original) != data:
        raise ValueError("seed projection differs from the DXMag release")
    return list(csv.DictReader(StringIO(data.decode("ascii"))))


def generate(out, original=None):
    """Create a new directory. Reject any existing destination before writing."""
    rows = seeds(original)
    out.mkdir(parents=True, exist_ok=False)
    manifest = StringIO()
    table = csv.writer(manifest, lineterminator="\n")
    table.writerow(("directory", "source_uuid", "source_space_group", "period_A",
                    "source_period_A", "biaxial_strain_pct", "initial_c_A"))
    for hundredths in range(421, 430):
        period = hundredths / 100
        d = period / sqrt(2)
        for row in rows:
            uuid = row["UUID"]
            path = f"a{period:.2f}/{uuid[:8]}"
            directory = out / path
            directory.mkdir(parents=True)
            # All three pinned cells share these [110], [-110], [001] axes.
            cell = json.loads(row["cell"])
            reference = sqrt(2) * cell[0][0]
            c = cell[2][2]
            positions = json.loads(row["positions"])
            lines = [f"Mn2TiSn (001) {period:.2f} A {uuid[:8]}", "1.0",
                     f"{d:.14f} {d:.14f} 0", f"{-d:.14f} {d:.14f} 0", f"0 0 {c:.8f}",
                     "Mn Ti Sn", "4 2 2", "Direct"]
            lines.extend(" ".join(map(str, xyz)) for xyz in positions)
            (directory / "POSCAR").write_bytes(("\n".join(lines) + "\n").encode("ascii"))
            spins = " ".join(map(str, json.loads(row["local magnetization"])))
            (directory / "MAGMOM").write_bytes(f"MAGMOM = {spins}\n".encode("ascii"))
            table.writerow((path, uuid, row["space group symbol"], f"{period:.2f}",
                            f"{reference:.10f}", f"{100*(period/reference-1):.8f}", f"{c:.8f}"))
    (out / "manifest.csv").write_bytes(manifest.getvalue().encode("ascii"))
    (out / "README.md").write_bytes(README.encode("utf-8"))
    return 9 * len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="new directory to create")
    parser.add_argument("--verify-original", type=Path, help="NIMS DXMag 2026-09-16 CSV")
    args = parser.parse_args()
    try:
        count = generate(args.out, args.verify_original)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Generated {count} Mn2TiSn starting points in {args.out}")


if __name__ == "__main__":
    main()
