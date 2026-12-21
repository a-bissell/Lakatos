# Phase 1 baseline

Source revision `330913c52106e65938b6139ba448b0509ec3b9b7` on Windows x64.
Use CPython 3.11.9 and run these PowerShell commands from the repository
root in a fresh checkout. UTF-8 mode applies to the runner and its children.

```powershell
py -3.11 -m venv .venv
$env:PYTHONUTF8 = "1"
.\.venv\Scripts\python.exe -m pip install sympy==1.14.0 mpmath==1.3.0
.\.venv\Scripts\python.exe check_all.py -j 4
.\.venv\Scripts\python.exe check_all.py --slow -j 4
```

The full run includes the fast checks. Compare verdicts and counts first.
The runs overlapped, so timings indicate scale only.

| Run | Source | Result |
| --- | --- | --- |
| [Fast](fast.txt) | Clean git archive | 37/37 passed in 19 s |
| [Full](baseline.txt) | Working tree with unchanged Python sources | 41/41 passed in 101 s |
| [Full reproduction](clean-full.txt) | Clean checkout of the unmodified Git index via git checkout-index | 41/41 passed in 100 s |

Only the first two runs overlapped. The reproduction preceded the expanded
oracle audit and the [three-card comparison](triples.md).

The invariant ledger checks blind recovery of theorem #2, its corollary
and a counterexample at (N, b, rounds) = (9, 2, 1) after dropping the
packet-size restriction. See [the acceptance tests](../invariants_acceptance.py).

## Repository review

Keep the root engine.py and refuter.py scripts. They provide card-specific
wiring and compatibility imports for the generic modules in lakatos/.
The cards adapters live in domains/cards/. See [FRAMEWORK.md](../FRAMEWORK.md)
for the split and [tasks.md](../tasks.md) for remaining coverage gaps.

The earlier [files/deck_sim.py](../files/deck_sim.py) accompanies the
original prompt. No active Python script references that path. Keep it
as historical material and edit only the [root harness](../deck_sim.py).
The root acceptance scripts and audits check distinct contracts. The battery
exercises the refuter across the library and each proof script checks a
different result. The numbered trick scripts serve as regression fixtures.
No scripts were removed.

The expanded library audit now evaluates all 2,704 card/target combinations
for each of t18 through t23 and all ordered distinct choices for t16 and
t17. Run it from the repository root with
`python library_known_audit.py` using the environment above.

## Recording future experiments

Use a new directory per experiment. Record the question, revision, environment,
command, configuration bounds, budget and seed if sampled. Save the original
verdicts and timings alongside counts at each filter, witnesses, repairs,
verification scope and limitations. Link the comparison run and state which
variable changed. Keep the original baseline files intact.
