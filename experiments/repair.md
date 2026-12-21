# Repairing four overbroad gather claims

The subsequent [reset experiment](reset-repair.md) added an exact coverage
check to the generic loop. The original ledger remains reproducible.

Each starting claim says that every four-pile gather preserves a given
quantity after one round. The learner sees the score functions and
16-card simulator. It receives no target lists. All four claims failed.
The repaired sets matched the Phase 2 lists exactly, including all eight
symmetries of circular distance.

| Quantity | Control revisions | With witness replay | Allowed orders | Recovered rule |
| --- | ---: | ---: | ---: | --- |
| Binary parity | 4 | 2 | 4 | Preserve the two bit-parity classes |
| Ordinary digit gap | 12, exhausted | 3 | 2 | Identity or reversal |
| Circular digit distance | 3 | 1 | 8 | Rotations and reflections |
| Triple orientation | 1 | 1 | 12 | Even permutations |

## What changed after a failure

For ordinary distance the first witness used positions (0, 2) and order
(0, 1, 3, 2). The score changed from 2 to 3. Testing the same positions
against other orders exposed 15 additional failures. The proposed domain
sizes went from 24 to 8 to 4 to 2. A successful single witness replay
never counts as an exhaustive pass.

The [generic repair loop](../lakatos/repair.py) calls the existing refuter
on each proposal. It retains choices already checked exhaustively and
rules out choices with concrete counterexamples. Each proposal must
satisfy all accumulated evidence. It prefers more allowed choices, then
a shorter description, then lexicographic order. A revision may switch
between equally large sets. Repeated domains, inconsistent evidence and
the 12-revision budget have explicit stop conditions.

The [card adapter](../gather_repair.py) enumerates all 30 subgroups of
the four-symbol permutation group by breadth-first generator extension.
This is an explicit modeling assumption. The loop does not infer arbitrary
predicates or prove that every preserving set forms a subgroup. It operates
alongside the existing formula refitter. The rule names above are human
interpretations of the returned orders and generators.

## Independent validation

The [ledger](gather-repair.json) indexes orders from zero in lexicographic
order. Each history includes the proposed choices, generator indices,
remaining alternatives, verdict, case counts and counterexamples.
The control excludes only the killing choice. The replay variant also
tests the same positions against the remaining undecided orders.

The [acceptance test](../repair_acceptance.py) reconstructs the witnesses
using position arithmetic and separate score implementations. It tests
all tracked choices for each selected order and requires a counterexample
for every excluded order on both 16 and 64 cards. This guards against
vacuous or overly narrow repairs. The larger packet never informs the fit.
The refuter assigned ROBUST_CONJECTURE with exhaustive scope at those
two packet sizes. No general proof or novelty claim follows.

## Sensitivity to order

All four standard runs encountered the same first pile swap. A separate
[sensitivity experiment](repair-sensitivity.txt) shuffled the remaining
23 orders with seeds 0 through 19, retaining identity first. This varies
both the attack order and the final tie-break. The control recovered
79 of 80 target sets with 315 total revisions, counting the exhausted run.
Witness replay recovered 80 of 80 with 126 total revisions. Orientation
always took one revision, so replay added work for that example.

## Reproduce

From the repository root in the [baseline environment](README.md), run
`python gather_repair.py` for training, `python repair_acceptance.py` to
recompute and compare the complete saved ledger, and
`python repair_sensitivity.py` to reproduce the shuffled trials.
The acceptance script's optional `--record` creates a missing ledger and
refuses to overwrite an existing one.
