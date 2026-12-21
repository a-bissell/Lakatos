# Can the oracle derive the clique bound from a prior theorem?

**Yes, within a supplied proof strategy.** The graph oracle classified
the frozen conjecture as an exact match to a consequence of the
single-edge recurrence. This explains the mathematics without settling
who first published the sharp specialization.

## Reproduce

Run from the repository root. The first command uses only Python's standard
library. The second needs the proof environment with SymPy.

    python -S -m domains.graphs.recurrence
    python clique_corollary.py

The [derivation](../domains/graphs/recurrence.py) receives the removed
and inserted edges. The [comparison harness](../clique_corollary.py)
finishes deriving before opening the [frozen conjecture](clique-model.json)
or importing the checker. It does not read the earlier certificate,
training observations as inputs to search, or graph samples.

## What the engine was given

We supplied the [single-edge theorem and its interpretation](clique-provenance.md),
the strategy of deleting both sides to reach a common graph, counting
external subsets, and trying a complete exterior with uniform attachments.
The earlier result was known to the designer. Finding a relevant paper,
inventing the proof strategy and reasoning about arbitrary theorem text
remain outside the oracle's scope.

## What it computed

For each deletion uv the recurrence counts cliques of size k−2 in the
common neighborhood of u and v. The search checks for a deletion order
with no terminal common neighbor even when all unchanged terminal edges
are present. This makes each recurrence term a sum over the same
external cliques. An external clique contributes to an edge exactly
when it is joined to both endpoints.

The run produced the following signed endpoint masks. Bit i denotes
terminal i. Negative terms come from the starting graph.

| Deleted edge | Mask | Sign |
| --- | ---: | ---: |
| 01 | 3 | −1 |
| 23 | 12 | −1 |
| 02 | 5 | +1 |
| 13 | 10 | +1 |

Across the 16 possible contact masks, only 3 and 12 contribute −1,
and only 5 and 10 contribute +1. All others cancel. The largest
magnitude is one. The edit touches four vertices and the recurrence
removes two endpoints, giving at most **choose(N−4, k−2)** external
subsets. A nonclique contributes zero. An empty index set gives zero.

The engine selected contacts 3 and 5 for loss and gain respectively.
Making the exterior complete with that attachment realizes the selected
contact for every nonempty external subset. This gives both extrema
for N ≥ 4 and 3 ≤ k ≤ N. The nonempty requirement excludes k = 2.

## How suppression is earned

The [graph recognizer](../domains/graphs/known.py) accepts a
`CliqueSwitchBound` only for the global sharp absolute change over
all legal switches. It requires structural equality of expression and
domain. The existing factor search translates the signed terms for
the [independent checker](../domains/graphs/clique_checker.py), which
reconstructs the clique polynomials for four terminal configurations,
checks 64 contact cases and verifies both aggregate inequalities and
constructions. The shared oracle logs the theorem and witnesses under
`SingleEdgeCliqueRecurrence`. A match means mathematical dependence,
not evidence of exact prior publication.

| Control | Outcome |
| --- | --- |
| Frozen expression and full domain | MATCHED |
| Doubled bound, wrong rank, or changed lower limits | NOT_MATCHED |
| Partial sampling declaration | ABSTAIN |
| Move one edge from 01 to 02 | Derived choose(N−3, k−2) |
| One-sided deletion or surviving internal common neighbor | Derivation rejected |
| Missing or repeated term, erased contact values or witnesses | Checker rejected |

The alternate edit tests the derivation only. Certification currently
covers the two-edge switch. The search accepts edits on two through
five consecutive labels and requires both signs to attain equal
magnitude. Algebraically equivalent expressions in other forms can
still pass through unmatched.
