"""Rebuild the rotary proofs with Lean 4.37.1 and audit their dependencies.

Run with Python 3.9+ from any directory. Only .lean sources enter the build.
"""

import argparse
from graphlib import TopologicalSorter
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
REQUIRED = {
    "Rotary.budget_iff", "Rotary.deadline_iff", "Rotary.marker_bounds",
    "Rotary.lower_endpoint", "Rotary.upper_endpoint", "Rotary.endpoints_unbounded",
}
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
FORBIDDEN = re.compile(
    r"\b(?:sorry|sorryAx|mkSorry|admit|native_decide|axiom|constant|unsafe|partial|"
    r"opaque|extern|implemented_by|ofReduceBool|ofReduceNat)\b|\+native\b|"
    r"set_option\s+warningAsError\s+false"
)


def compile_all(lean, work, required):
    def run(*args):
        proc = subprocess.run([lean, *args], cwd=work, env=dict(os.environ, LEAN_PATH=str(work)),
                              encoding="utf-8", stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if proc.returncode:
            raise SystemExit(proc.stdout or f"Lean failed with exit code {proc.returncode}")
        return proc.stdout

    version = run("--version").strip()
    if not version.startswith("Lean (version 4.37.1,"):
        raise SystemExit(f"Expected Lean 4.37.1, got {version}")
    print(version, flush=True)
    graph = {}
    names = set(required)
    for path in sorted(HERE.glob("*.lean")):
        text = path.read_text(encoding="utf-8")
        bad = FORBIDDEN.search(text)
        if bad:
            raise SystemExit(f"{path.name} contains prohibited token {bad.group()!r}")
        (work / path.name).write_text(text, encoding="utf-8")
        # This project's modules use simple imports and namespace Rotary.
        graph[path.stem] = set(re.findall(r"^import\s+(\w+)", text, re.M)) - {"Std"}
        names.update("Rotary." + x for x in re.findall(r"^theorem\s+([\w']+)", text, re.M))

    modules = list(TopologicalSorter(graph).static_order())
    flags = ["-DwarningAsError=true"]
    for module in modules:
        if module not in graph:
            raise SystemExit(f"Missing source for {module}")
        run(*flags, "-o", module + ".olean", module + ".lean")
        print("Checked", module, flush=True)

    audit = [f"import {m}" for m in modules]
    audit.extend(f"#print axioms {name}" for name in sorted(names))
    (work / "RotaryAudit.lean").write_text("\n".join(audit) + "\n", encoding="utf-8")
    output = run(*flags, "RotaryAudit.lean")
    for name in sorted(names):
        match = re.search(r"^'" + re.escape(name) +
                          r"' (?:does not depend on any axioms|depends on axioms: \[([^]]*)\])$",
                          output, re.M)
        if not match:
            raise SystemExit(f"No dependency report for {name}\n{output}")
        deps = {s.strip() for s in (match[1] or "").split(",") if s.strip()}
        if deps - ALLOWED:
            raise SystemExit(f"{name} uses unexpected axioms {sorted(deps - ALLOWED)}")
        if name in required:
            print(match[0])
    print(f"PASS  {len(modules)} Lean modules rebuilt, {len(names)} dependency checks")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean", help="path to the Lean 4.37.1 executable")
    args = parser.parse_args()
    exe = shutil.which(args.lean)
    if not exe:
        parser.error("Lean not found. Supply --lean PATH.")
    with tempfile.TemporaryDirectory(prefix="rotary-") as tmp:
        compile_all(str(Path(exe).absolute()), Path(tmp), REQUIRED)


if __name__ == "__main__":
    main()
