# Lakatos development roadmap

Can the same engine discover structure, find counterexamples and repair
conjectures in two distinct mathematical domains? Keep the current engine
and use the cards results as regression controls.

## 1. Complete — Establish a reproducible baseline

Record the Python environment, dependencies, commands, per-check timings
and verdicts in [experiments](experiments/README.md). Reconcile the
[queue](tasks.md) with implemented checks and review apparent duplicates.
Exit when a clean checkout reproduces the fast and slow ledgers, including
blind recovery of theorem #2 and its boundary counterexample.

## 2. Exit criterion met — Expand invariant search

The [first three-card experiment](experiments/triples.md) recovered a pair-law corollary. Compare against v2
on identical pilot inputs and budgets. Count candidates, duplicates,
survivors and runtime. Keep the no-hints guard and test survivors on
held-out configurations with an independent exhaustive checker.
The [weighted and modular trials](experiments/consequences.md) found only
pair-law consequences. The [multi-round experiment](experiments/multiround.md)
explains why arbitrary gathers constrain all fixed returns.
The [restricted search](experiments/restricted.md) independently verified
relationships beyond v2 while preserving blind rediscovery. Composite
quantities and further hypothesis relaxation remain optional follow-ups.

## 3. Finite-domain repair validated

The [four gather repairs](experiments/repair.md) meet the replay criterion
for finite domains. The ledger records claims, failures, revisions and
independent retests. The bounded search filters by evidence, maximizes
coverage and breaks ties by description length. This is a separate path
from parametric refitting. The [deck reset experiment](experiments/reset-repair.md)
detects when no subgroup describes the full valid set. The
[expansion experiment](experiments/expansion.md) triggered a bounded
permutation-expression search and inferred the width dependence.
The [cross-radix validation](experiments/radix-transfer.md) transferred
the four-pile constant to three, five and six piles under an affine
assumption. The [active reset experiment](experiments/active-reset.md)
selects minimum-cost tests from prediction disagreements, then updates
the candidate set from observations. Logging parametric revisions remains open.
Keep ROBUST_SAMPLED, ROBUST_CONJECTURE and THEOREM distinct throughout.

## 4. Graph transfer validated

The [graph adapter](domains/graphs/) runs the shared engine without core
changes. It recovered the degree-sum identity, tested switch invariants,
repaired an overly broad rewiring rule and selected a distinguishing
graph. The [transfer report](experiments/graphs.md) records the domain
contract, bounded evidence and limitations.

## 5. First controlled campaigns completed

The [protocol](experiments/campaign-plan.md) fixed budgets and validation
sizes before execution. The [cross-domain report](experiments/campaign.md)
records outcomes, costs, counterexamples and limitations. The
[mathematical review](experiments/campaign-arguments.md) separates
signature-only explanations from consequences of the actual moves.
External priority remains open. Phase 6 covers the clique certificate.

## 6. Generalize and validate candidate laws

The [clique experiment](experiments/clique-discovery.md) recovered a
recurrence and a closed form from graph measurements. Both passed the
exhaustive eight-vertex test and sampled checks through fourteen vertices.
The [proof search and certificate](PROOF_clique.md) establish the bound
and both attaining constructions under the repository's proof convention.
The [provenance review](experiments/clique-provenance.md) classifies
the result as a corollary of a known clique-polynomial identity.
The [recurrence experiment](experiments/clique-corollary.md) now
reproduces that classification automatically for the frozen conjecture.
The [selector](experiments/clique-selection.md) chooses between two
successful derivations and checks the shorter one against the conjecture.
The [composition experiment](experiments/triple-composition.md) combines
incidence identities, switch invariants and certified triangle extrema.
The [originality campaign](experiments/originality-campaign.md) produced
a two-cut certificate, a conditional edge-profile theorem and an exact
depth algorithm for the card model. External priority remains open.
