# The Exact Cost of Hidden Starts in Minimally Sensed Robotic Systems

[Research draft](rotary-homing.pdf) · [LaTeX](rotary-homing.tex) · [Two-run proof](arcs.tex) · [Prior work](literature.md) · [Bench protocol](bench/README.md)

This is a working manuscript about one bidirectional rotary indexer. It has
no public byline, submission or claim of publication priority. No physical
trial has been performed. The setup assumes known direction, exact motion,
a settled detent at startup and equal command durations. A tick can be a
hold. The endpoint must be home at a common deadline. Home may be visited
and left earlier. Each move uses the entire history of binary readings.

## Try it

From the repository root or the root of the extracted kit, use Python 3.9+
with no required packages. Print [the four discs](bench/rotary-targets.pdf)
at actual size. Put a pointer at 12 o'clock. Align any slot under the pointer,
type the bit before each step and rotate the disc as directed.

```sh
python -B -S paper/rotary/bench/bench.py --disc C
python -B -S paper/rotary/bench/bench.py --disc D --one-error
```

The first run takes four ticks. The second takes seven and allows one
incorrect reading, including on the first tick. Check the final position
independently. The [C header](bench/rotary8.h) implements only the ideal
disc C controller. No code drives a motor.

## Explore the domain

```sh
python -m domains.rotary --n 8 --marks 1 3 4
python -m domains.rotary --n 12 --marks 3 --delay 5
python -m domains.rotary --n 8 --marks 0 4
python -m domains.rotary --n 34 --marks 0 5 11 14 16 --json
python -m domains.rotary.campaign
```

The first command lists all traces for the nominal controller. The second
reveals position after five steps. The third shows a periodic obstruction.
In JSON a null horizon indicates impossibility. The campaign is a replay
of two proposed conjectures on exact measurements. The output is recorded
in [results.json](results.json). A null minimum means no marking reaches
the full-information deadline, even though slower controllers exist.

```python
from domains.rotary import horizon, solve
from domains.rotary.design import arc_horizon, minimum_layout, sparse_layout

assert arc_horizon(12, (3,), delay=5) == 8
assert len(minimum_layout(38)) == 6
marks = sparse_layout(128)
assert horizon(128, marks) == 64
assert len(solve(128, marks).replay()) == 128
```

The exact minimum search can be exponential. Use the sparse construction
for large wheels. The general solver also searches over sets of positions,
so no polynomial runtime for arbitrary layouts is claimed.

## Evidence and limits

| Claim | Basis |
| --- | --- |
| Decisions on possible position sets, full-sensing lower bound and one mark at home with arbitrary disclosure | Mathematical arguments and Lean 4 |
| Small odd exceptions and the three-mark classification at eight | Lean 4 kernel checks and a separate bottom-up Python search |
| All one-arc delay curves | Proof in Section 3 and 44,870 Python comparisons through 17 detents |
| Logarithmic mark budget within one, with infinitely many cases at either endpoint for each parity | Sections 5–7 and [the general Lean theorem](MarkerBounds.lean), including 35 base layouts and 86 finite gap constructions |
| First even logarithmic prediction failure at 34 and decrease from 38 to 40 | Lakatos refutation replay and a second search over all smaller budgets |
| One flipped reading | Separate exhaustive finite model for eight slots, no missed steps or other faults |

The classification of exactly which other sizes require the extra mark is
open in this draft. The general two-run delay formula remains outside
the Lean proof. The output of [the finite checker](check.py) includes
all 10,216 costs from 1,016 layouts, with exact disclosure at delays 0
through n and with no disclosure. [The second budget checker](check_budget.py)
uses plain lists without reflection, periodicity or gap pruning. It
independently excludes 806,694 smaller layouts at 34, 36, 38 and 40.

## The general marker theorem in Lean

Let `m = n // 2` be the full-information deadline. For `n ≥ 3`, a
[layout](MarkerUpper.lean) is a list of distinct marked detents in range
with a [binary policy](Rotary.lean) that homes every start in exactly
`m` ticks. A minimum supplies both a layout and a proof that no smaller
layout succeeds. The count is the number of marked detents, independent
of how many boundaries separate marked and blank runs.

Write `B = floor(log₂ m) + 1 + n % 2`. The theorem `budget_iff`
identifies this with the paper's ceiling formula. The following results
are in [MarkerBounds.lean](MarkerBounds.lean) under namespace `Rotary`.

| Theorem | Statement |
| --- | --- |
| `deadline_iff` | A layout exists exactly when the size is outside 3, 5, 7 and 9. |
| `marker_bounds` | For every such size, the minimum is B or B + 1. |
| `lower_endpoint` | At m = 3·2ᵈ − 6 with d ≥ 4, the minimum is B. |
| `upper_endpoint` | At m = 2ʲ − 1 with j ≥ 3, the minimum is B + 1. |
| `endpoints_unbounded` | For either parity and any size threshold, each count occurs above that threshold. |

For example, both 14 and 15 detents give seven ticks. The minimum
counts are four and five. At 84 and 85 detents the deadline is 42 ticks
and the minimum counts are six and seven.

The [lower bound](MarkerLower.lean) follows the policy branch that sees
only blanks. It grows an interval of marks on the integer line one mark
at a time. This proves the count without the paper's sorted-gap argument.
At equality the walk must go straight until its last observation.
[Reflection](Mirror.lean) and a [pair of indistinguishable starts](SharpPlus.lean)
rule out equality on the upper family. The [construction](MarkerUpper.lean)
combines [finite witnesses](Small.lean) and [general spacings](SpacingBuild.lean)
with a [proof of the controller](SpacingPolicy.lean).

## Reproduce the results

Run from the repository or kit root with assertions enabled.

```sh
python -B -S paper/rotary/verify.py
python -B -m unittest discover -s tests -p "test_rotary_*.py"
python -B -S paper/rotary/verify_lean.py
cc -std=c99 -Wall -Wextra -Werror -pedantic paper/rotary/bench/replay.c -o replay
./replay
```

The first command also regenerates the header in memory for comparison,
checks the two conjecture refutations, tests the error model and replays
the hand-operated presets. Lean, a C compiler and a TeX distribution are
only needed for their respective independent steps. Put Lean 4.37.1 on
PATH or supply `--lean /path/to/lean` to [verify_lean.py](verify_lean.py).
With elan, use `elan run leanprover/lean4:v4.37.1 python -B -S paper/rotary/verify_lean.py`.
The runner copies only Lean sources to a temporary directory. It rebuilds
all 14 modules with warnings as errors, using Std alone, and checks theorem
dependencies against `propext`, `Classical.choice` and `Quot.sound`.

For the PDFs, change to paper/rotary, run
`pdflatex -halt-on-error rotary-homing.tex` twice, then change to bench
and run `pdflatex -halt-on-error rotary-targets.tex`. Both use Latin
Modern and TikZ. The kit includes the Lakatos Python modules used here,
the domain, the two rotary test files and these paper sources.

## Research provenance

The starting question and delayed-information comparison derive from
Alexander Bissell's hidden-starts manuscript. AI assistants developed this
draft, code, arguments and computational checks in the Lakatos workspace.
The two conjectures and parameter ranges in the campaign were specified
after exploratory runs. The existing Lakatos engine scheduled and refuted
those candidates. This is not a blind discovery experiment. The refuter
does not certify the mathematical proofs. Independent human mathematical
review, a broader priority check and physical validation remain outstanding.
