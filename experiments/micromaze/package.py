"""Write an offline research kit from an explicit list of files in the checkout."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    sections = {
        "domains": "__init__.py",
        "domains/micromaze": "__init__.py __main__.py cases.py campaign.py solver.py",
        "experiments/micromaze": ("README.md audit.py certify.py build.py "
                                  "viewer.html.in micromaze.html results.json check_viewer.js "
                                  "render_gif.py crossing.gif package.py junction.html "
                                  "junction.py pairwise.py theory.py theory-results.json "
                                  "check_junction.js"),
        "paper/micromaze": "one-bit.tex one-bit.pdf",
        "lakatos": "__init__.py engine.py oracle.py protocols.py schedule.py refuter.py",
        "tests": "test_micromaze.py test_micromaze_audit.py test_micromaze_junction.py",
    }
    files = {f"{folder}/{name}": (ROOT / folder / name).read_bytes()
             for folder, names in sections.items() for name in names.split()}
    files["README.md"] = (
        b"# Lakatos magnetic microrobot maze\n\n"
        b"Read [the research paper](paper/micromaze/one-bit.pdf), "
        b"open the [T-junction explorer](experiments/micromaze/junction.html) or "
        b"try [the original mazes](experiments/micromaze/micromaze.html) in a browser. "
        b"See [the experiment notes](experiments/micromaze/README.md) for the model, "
        b"results and reproduction commands. This kit contains only the required "
        b"parts of Lakatos.\n"
    )
    files["SHA256SUMS.txt"] = "".join(
        f"{sha256(v).hexdigest()}  {k}\n" for k,v in sorted(files.items())).encode("ascii")
    target = HERE / "micromaze-kit.zip"
    with ZipFile(target, "w") as archive:
        for k, v in sorted(files.items()):
            info = ZipInfo(k, date_time=(2026, 12, 21, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            archive.writestr(info, v, compress_type=ZIP_DEFLATED)
    with ZipFile(target) as archive:
        if archive.testzip() is not None or any(archive.read(k) != v for k,v in files.items()):
            raise RuntimeError("Archive verification failed")
    print("Verified", target.name, len(files), "entries")


if __name__ == "__main__":
    main()
