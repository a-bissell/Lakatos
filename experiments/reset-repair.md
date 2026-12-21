# When a successful repair omits valid orders

The [follow-up experiment](expansion.md) learns an expression for this
restriction without the explicit positive control used below.

Start with 16 cards and four piles. Choose a single gather order, deal
and gather four times using that same order, and ask whether every card
returns to its starting position. Find **all** orders that do this.

The repair vocabulary contains all 30 subgroups of the 24 permutations.
The simulator and a separate position calculation each identified ten
valid orders. No subgroup can have size ten because ten does not divide
24. The engine detects the failure by comparing the verified set with
its vocabulary. It does not need this divisibility argument.

## Failure and correction

| Strategy | Earlier stopping rule | Exact coverage by default |
| --- | --- | --- |
| Exclude one order per failure | NO_CONSISTENT_DOMAIN | OUTSIDE_VOCABULARY after checking 18 unresolved orders |
| Replay each failing position | SURVIVED with four orders | OUTSIDE_VOCABULARY after checking six omitted orders |

Order IDs are zero-based indices into the lexicographic list in the
[replay ledger](reset-repair.json). The narrower fit contained 0, 7, 17
and 22. It omitted 2, 9, 16, 18, 21 and 23.

There is a concrete obstruction to closure. Treat each order as a map
from gather slot to pile. Both (0, 2, 1, 3) and (1, 0, 3, 2) restore the
deck. Applying the second map and then the first gives (2, 0, 3, 1).
Repeating this composed order four times reverses the entire deck.

## What the generic loop guarantees

At a surviving proposal or an exhausted hypothesis space,
[repair_domain](../lakatos/repair.py) reuses exhaustive passes and concrete
failures. It checks every remaining choice in the supplied finite universe.
A passing replay at one position does not settle that choice. The audit
costs at most one additional test per unresolved choice, separately from
the revision budget.

An unrepresentable nonempty set yields OUTSIDE_VOCABULARY with the
verified choices under `coverage.valid` and no `selected` repair.
An empty set yields EMPTY_DOMAIN. Sampled evidence yields
INCONCLUSIVE_SCOPE at the audit, and hitting the revision limit still
yields BUDGET_EXHAUSTED. Callers seeking only a sufficient subset can
explicitly use `require_exact=False`.

For seeds 0 through 19 the test relabels all 24 choices, including
identity, then runs both repair strategies. All 40 runs recover the same
ten choices and report the vocabulary limit. As a positive control only,
adding the verified ten-order set explicitly lets the learner select it.
This control does not demonstrate automatic rule synthesis.

## Why packet width matters

This is a post-experiment derivation. For a packet of 4^m cards, test
2m identical rounds. Write R for the pile-to-rank map and C(x) = 3 − x.
During m rounds a digit passes through R once and C on the other m − 1
rounds. Its full-cycle map is C^a R C^b with a + b = m − 1. Conjugating
by C^b gives C^(m−1) R. Thus the packet resets after two cycles exactly
when the square of that map is the identity. For odd m test R itself.
For even m test C composed with R.

Independent position arithmetic agrees for widths 1 through 4. The 16-
and 256-card sets coincide. The 64-card set differs despite also having
ten orders. This formula was neither supplied to the learner nor used
to decide its verdict.

## Reproduction

From the repository root in the [baseline environment](README.md), run
`python reset_repair.py` to compare a fresh experiment with the saved
ledger and run the controls. Run `python repair_acceptance.py` to check
the original four repairs. The [full regression run](reset-full.txt)
includes both scripts.
