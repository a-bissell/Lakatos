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
                                  "check_junction.js twins.py twins_audit.py twins_sites.py "
                                  "twins-results.json two-junctions.html check_twins.js "
                                  "indispensable.py installed_audit.py installed-results.json "
                                  "four-detectors.html check_four.js "
                                  "delay_solver.py latency.py latency_audit.py "
                                  "latency-results.json latency.html check_latency.js"),
        "paper/micromaze": ("one-bit.tex one-bit.pdf two-junctions.tex two-junctions.pdf "
                            "indispensable.tex indispensable.pdf latency.tex latency.pdf"),
        "lakatos": "__init__.py engine.py oracle.py protocols.py schedule.py refuter.py",
        "tests": ("test_micromaze.py test_micromaze_audit.py test_micromaze_junction.py "
                  "test_micromaze_twins.py test_micromaze_installed.py "
                  "test_micromaze_latency.py"),
    }
    files = {f"{folder}/{name}": (ROOT / folder / name).read_bytes()
             for folder, names in sections.items() for name in names.split()}
    files["README.md"] = (
        b"# Lakatos magnetic microrobot maze\n\n"
        b"Start with [When Is Sensor Latency Free?](paper/micromaze/latency.pdf) "
        b"and [the latency map](experiments/micromaze/latency.html). In Controller's Eye, "
        b"try Why UP at 8? and Why RIGHT at 14? Switch to Actual positions to compare. "
        b"See [the audit instructions](experiments/micromaze/README.md) "
        b"to reproduce the computations with Python.\n\n"
        b"For fixed installations, see [the installed detector result](paper/micromaze/indispensable.pdf) "
        b"and [the five-site simulator](experiments/micromaze/four-detectors.html). "
        b"Try Wrong stem, then Two blanks. The result refutes the conjecture on page 7 "
        b"of the earlier two-junction draft.\n\n"
        b"See [the two-junction paper](paper/micromaze/two-junctions.pdf) "
        b"and [the offline explorer](experiments/micromaze/two-junctions.html). "
        b"Choose scale 4 and height 1. Try Last overlap and Past overlap.\n\n"
        b"For background, read [the T-junction paper](paper/micromaze/one-bit.pdf), "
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
            info = ZipInfo(k, date_time=(2026, 12, 22, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            archive.writestr(info, v, compress_type=ZIP_DEFLATED)
    with ZipFile(target) as archive:
        if archive.testzip() is not None or any(archive.read(k) != v for k,v in files.items()):
            raise RuntimeError("Archive verification failed")
    print("Verified", target.name, len(files), "entries")


if __name__ == "__main__":
    main()
