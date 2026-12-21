# Phase 6 — Autonomous theorem selection

**Two proofs succeeded.** Lakatos selected single-edge deletion for
the sharp change in k-clique count under one legal two-edge switch.
Vertex deletion recovered the same formula and both equality examples
when the single-edge rule was withheld.

## Protocol

Run from the repository root with the project Python environment.

    python -S -m domains.graphs.selection
    python clique_selection.py
    python check_all.py --only "clique theorem selection"

The first command uses only standard-library dependencies. The
[selector](../domains/graphs/selection.py) receives the edit and a
library. Its goal is a sharp two-sided change in clique counts for
variable k. It receives no expression, witness, measured maximum or
preferred theorem identifier. The [test](../clique_selection.py)
loads the frozen model and checker after selection and removal trials.

We supplied the rules and fixed the comparison metric before running
the experiment. Count signed external-neighborhood terms generated
before collecting equal terms. For a branch-dependent method use
the largest cost across optional-edge configurations, allowing each
configuration its best deletion order. The count measures one aspect
of proof length. It excludes search time and shared checking steps.
The selector requires agreement of normalized proofs and a unique
minimum cost. Ambiguity or no supported proof triggers abstention.

## Results

| Library entry | Result for a two-edge switch |
| --- | --- |
| Common neighbors for triangles | Scope filter, k = 3 only |
| Vertex clique recurrence | Sharp, 10 terms in the worst branch |
| Separate bounds on gains and losses | Bound of 2 per external subset cannot be attained |
| Independent-set deletion | Scope filter, different statistic |
| Single-edge clique recurrence | Sharp, 4 terms, selected |

Three entries have executable strategies. The two scope filters are
metadata only. Complementation and generalization from a fixed k
are outside this search. The designer knew the prior result.

**Edge route.** [Single-edge deletion](clique-corollary.md) gives
two gains and two losses. Each term counts external cliques joined
to both endpoints. The four signed endpoint masks are +5, +10, −3, −12.

**Vertex route.** Partition cliques into those avoiding v and those
containing v. Removing v from the second class gives a clique in its
neighborhood, hence C(F) = C(F−v) + z C(F[N(v)]). Apply this identity
to both graphs, stopping when the residual graphs agree. Recursively
expand the containing branches, retaining the selected terminals as a
mask. Each leaf counts external cliques adjacent to that mask. The
search tries 24 orders for each of four optional-edge configurations.
After cancellation all configurations give the same four signed terms.

**Shared conclusion.** The [aggregation code](../domains/graphs/recurrence.py)
checks all 16 possible contact masks. The largest absolute contribution
is one. There are four edited vertices and two required endpoints per
term, giving **choose(N−4, k−2)** for N ≥ 4 and 3 ≤ k ≤ N. A complete
exterior joined uniformly to terminals 0 and 2 gives the gain, or 0 and
1 gives the loss. Both routes passed the [polynomial checker](../domains/graphs/clique_checker.py).
It certifies the resulting identities and constructions. The selection
cost and intermediate search history are outside the checker.

## Controls

- All 120 library orders selected the same theorem. Replacing theorem
  names with numeric labels preserved the winning strategy.
- Removing edge deletion left vertex deletion as a checked proof.
  Removing both, supplying an empty library or duplicating the cheapest
  proof under another name caused abstention.
- Relocating just one edge made the separate gain/loss bound sharp.
  It tied edge deletion at two terms. With edge deletion withheld it
  won and produced choose(N−3, k−2). This tests selection only. The
  independent certificate checker covers the two-edge switch.

The [graph oracle](../domains/graphs/known.py) records the comparison
in its match witness. The [prior literature verdict](clique-provenance.md)
stands. Selection among encoded rules does not establish priority.
