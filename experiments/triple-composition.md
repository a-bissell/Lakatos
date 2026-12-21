# Phase 6 — Can Lakatos compose a proof?

**Yes, within an exact linear proof language.** Given the statistic
“number of induced triples with exactly one edge”, the search derived
the sharp change **3(N−4)** under one legal two-edge switch. None of
the seven individual premises sufficed. Even after merging related
premises into four stronger rules, every pair failed.

## Reproduction and scope

Run from the repository root with SymPy installed.

    python -m domains.graphs.composition
    python triple_composition.py
    python check_all.py --only "autonomous triple theorem composition"

The [graph model](../domains/graphs/composition.py) receives j, the
number of edges in a three-vertex induced subgraph. It receives no
target bound, weights, fitted observations or order of application.
The designer chose this problem, the triple-count coordinates and the
premises. The [composer](../lakatos/composition.py) searches subsets in
order of increasing size and solves for exact rational weights. A
dependent subset cannot be minimal since a dependence eliminates a
nonzero weight. This exponential search is intended for small libraries.

Six premises are homogeneous equations. The seventh, TriangleExtrema,
is a placeholder for a signed quantity whose sharp range must be
proved. The solver first expresses the requested change as a multiple
of this quantity. The [theorem selector](clique-selection.md) then
derives the clique bound from the edit, specialized to k = 3. The
[checker](../domains/graphs/composition_checker.py) replays the clique
certificate and verifies the linear identity without using the solver.
The search assumes one source of sharp extrema. It does not compose
unrelated upper bounds or assume that separate maxima coincide.

## Reconstructed proof

Let T_j count unordered triples inducing exactly j edges in a simple
undirected graph. Let Δ mean after minus before. Each legal switch
replaces 01 and 23 with absent edges 02 and 13 on distinct vertices.
The maximum ranges over all graphs and legal switches at fixed N ≥ 4.

Every edge lies in N−2 triples. Every pair of edges sharing a center
lies in exactly one triple. With m edges and degrees d_v this gives

    T₁ + 2T₂ + 3T₃ = (N−2)m
         T₂ + 3T₃ = sum_v choose(d_v, 2).

The switch fixes N, m and every labeled degree. Both right sides
therefore have zero change. The engine found the following weights.

| Premise | Weight for ΔT₁ |
| --- | ---: |
| Edge incidence identity | 1 |
| Edge count preserved | 1 |
| Wedge incidence identity | −2 |
| Degrees preserved | −2 |
| Signed triangle change | 3 |
| Partition of all triples | 0 |
| Vertex count preserved | 0 |

Subtract twice the second change equation from the first to obtain
**ΔT₁ = 3ΔT₃**. The triangle certificate gives |ΔT₃| ≤ N−4.
Both signs are attainable. Start with only 01 and 23 among the
terminals. Make the exterior complete, joining every exterior vertex
to exactly 0 and 2 for gain or exactly 0 and 1 for loss. Each exterior
vertex contributes one triangle of the chosen sign. At N = 4 both
changes are zero.

Running the same search for all four coordinates gives the joint law

    (ΔT₀, ΔT₁, ΔT₂, ΔT₃) = (−1, 3, −3, 1) ΔT₃.

| Induced triple | Sharp absolute change | Minimum premises in the seven-row library |
| --- | ---: | ---: |
| Empty | N−4 | 7 |
| One edge and an isolated vertex | 3(N−4) | 5 |
| Two-edge path | 3(N−4) | 3 |
| Triangle | N−4 | 1 |

## Controls and interpretation

- Removing any of the five used premises prevented a proof of the
  one-edge result. Removing either unused premise preserved it.
- Merging each incidence identity with its conservation law eliminates
  the three auxiliary coordinates. The compact search required three
  rules. All six pairs failed. Renaming the rules preserved the weights.
- The checker counts centers and edges on all eight labeled local
  patterns. Summing over triples lifts this to arbitrary N. The
  double-counting interpretations above and signed scaling are trusted
  mathematical steps. Six corrupted proofs were rejected.
- [Direct validation](../triple_composition.py) counted induced triples
  from edge masks on all 186,264 directed switches for N = 4, 5, 6.
  All four identities and both extrema agreed at every size.
- The graph oracle logged the exact match, left a wrong multiplier
  unmatched and abstained on a partial-sample declaration.

Minimality concerns the encoded rows and linear operations. Edge count
preservation itself follows from degree preservation with handshaking,
which the solver did not use as a rewrite. No claim of historical
originality or absolute proof minimality follows from this experiment.
