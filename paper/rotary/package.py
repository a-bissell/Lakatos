"""Create a portable snapshot of this experiment with a fixed file list."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KIT = HERE / "rotary-research-kit.zip"


def inputs():
    parts = {
        "domains": "__init__.py",
        "domains/rotary": "__init__.py __main__.py solver.py design.py campaign.py",
        "tests": "test_rotary_solver.py test_rotary_design.py",
        "lakatos": "__init__.py engine.py oracle.py protocols.py refuter.py schedule.py",
        "paper/rotary": ("README.md rotary-homing.pdf rotary-homing.tex arcs.tex literature.md "
                         "Rotary.lean Blank.lean BlankPath.lean MarkerLower.lean Mirror.lean "
                         "Collision.lean SharpPlus.lean Spacing.lean SpacingBuild.lean "
                         "SpacingTrack.lean SpacingPolicy.lean Small.lean MarkerUpper.lean "
                         "MarkerBounds.lean verify_lean.py check.py check_budget.py "
                         "results.json verify.py package.py"),
        "paper/rotary/bench": ("README.md rotary-targets.pdf rotary-targets.tex bench.py "
                               "generate.py rotary8.h replay.c one_error.py"),
    }
    for directory, names in parts.items():
        for name in names.split():
            yield directory + "/" + name


def main():
    files = {path: (ROOT / path).read_bytes() for path in inputs()}
    files["README.md"] = (
        b"# Rotary homing research kit\n\n"
        b"Open [the paper](paper/rotary/rotary-homing.pdf) or "
        b"[the reproduction guide](paper/rotary/README.md).\n\n"
        b"From this directory run \x60python -B -S paper/rotary/verify.py\x60 "
        b"with Python 3.9 or newer. To check the general marker theorem, run "
        b"\x60python -B -S paper/rotary/verify_lean.py\x60 with Lean 4.37.1 on PATH. "
        b"The kit contains the subset of Lakatos "
        b"needed for this experiment. No physical test has been performed.\n"
    )
    files["SHA256SUMS.txt"] = "".join(
        f"{sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items())
    ).encode("ascii")
    with ZipFile(KIT, "w") as out:
        for name, data in sorted(files.items()):
            member = ZipInfo(name, (2026, 12, 21, 0, 0, 0))
            member.external_attr = 0o100644 << 16
            out.writestr(member, data, compress_type=ZIP_DEFLATED)
    with ZipFile(KIT) as saved:
        if saved.testzip() is not None or saved.namelist() != sorted(files):
            raise ValueError("archive verification failed")
        for name, content in files.items():
            if saved.read(name) != content:
                raise ValueError(name)
    print(KIT.name, len(files), "entries", KIT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
