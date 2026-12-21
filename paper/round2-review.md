# Version 2 referee synthesis

**Decision: mathematical claims supported, revise the originality discussion.**
No reviewer identified a counterexample to Corollary 2 or a necessary
correction to its proof. The extremal number has an elementary direct
derivation. Its apparent absence from the searched literature alone
would be a weak reason to present it as a standalone discovery.

The [source](reviewed-v2/switch-maxcut.typ) reviewed has SHA-256
`54916329833B77F253BFB6B01401FA6587E17C2B0F78E05D7F3388BBC37806D3`.
The [proof referee](round2-proof.md), [adversarial referee](round2-adversary.md)
and [priority referee](round2-prior.md) worked in separate AI contexts
using the same underlying model. These are internal reports.

## Why the equivalence holds

Retaining all vertices in the positive-edge graph L is essential.
At zero triangle gain the p positive vertices leave a bipartite
remainder when deleted, and the p negative vertices are isolated in L.
Thus L is eligible, and the excess on the original exterior is at most
the edge bipartization number of L. Conversely every eligible graph
can attain a gain on every edge. The transversal need not be independent:
two positive endpoints carrying mask 5 still score one. The two directions
establish equality of maxima. They do not assert equality of the two
objectives on arbitrary ineligible graphs.

## Stronger pointwise statement suggested for revision

For a fixed exterior G on m vertices and a signed integer t in [−m,m],
an attachment with Δ₃ = t and Δ₄ = |E(G)| exists **if and only if**

    τ(G) ≤ i(G) + t.

Here τ is the minimum vertex bipartization number and i counts isolates.
Necessity follows since every edge must gain one. All d negative
vertices are isolated and the p positive vertices form an odd cycle
transversal, hence τ ≤ p = d+t ≤ i+t.

For sufficiency, if τ ≥ t, give a minimum transversal mask 5 and choose
τ−t isolates for mask 3. The two sets are disjoint by minimality. If
τ < t, extend that transversal to t vertices and give all of them mask
5, with no negative vertices. In either case the remaining graph is
bipartite. Color its sides with masks 7 and 13. Every edge now scores
one and the sign sum is t. This also covers edgeless graphs and t < 0.
The negative-t version extends the manuscript's notation only for this
existence statement. It does not compute every nonsaturated optimum.

## Independent shortcut to the extremal value

Let D(x) = floor((x−1)²/4) for integers x ≥ 0. In an eligible graph
of order s set p = τ, discard p isolates, and put h = s−p, z = s−2p.
Color the z vertices outside the transversal bipartitely. Reinsert the
p transversal vertices one by one on the cheaper side. Inserting into
a graph of j vertices costs at most floor(j/2) uncut edges. Therefore

    f ≤ Σ_{j=z}^{h−1} floor(j/2) = D(h) − D(z) = g_s(p).

The shift by one in D matters. For h = 3 and z = 2 the sum is 1.
Since D(x) = C(x,2) − floor(x²/4), the balanced join in Section 4
has C(h,2) − D(z) edges and every cut has at most floor(h²/4)
crossing edges. This gives the matching lower bound. Section 4's
rounding argument now gives the number in Corollary 2. This derivation
needs no switch theorem. It can also replace Section 4's balancing
argument when applied to L. Keep the exemption exchange for positive t.

## Priority and changes recommended

1. Cite [Chen, Wu and Deng, Proposition 1(ii)](https://match.pmf.kg.ac.rs/electronic_versions/Match78/n1/match78n1_103-120.pdf#page=3)
   for the clique-join reduction under a vertex bipartiteness budget.
   Their connected, strictly monotone setting requires the qualification
   in the priority report. The isolate condition, sharp evaluation and
   attachment correspondence are separate steps.
2. State the pointwise criterion before Corollary 2. Present the extremum
   as an application. Keep Theorem 1 and its two-cut proof central.
3. Use the greedy bound or add it as an independent check. Avoid
   a priority claim for the join construction or the extremal number.

## Reproduction

Run from the repository root with assertions enabled.

- `python -S paper/round2_test.py` computes deletion costs by recursion.
  At order seven it checked all 2,097,152 labeled graphs. Of these
  229,664 qualified and their maximum cost was three.
- `python -S paper/round2-check.py` checks the telescoping identity
  through s = 1000 and signed saturation on 437,894 graph/gain pairs
  through six vertices. It computes feasible gains by propagating
  positive pair supports to all spanning subgraphs, independently
  computing τ by partial two-colorings.

The tests overlap with earlier enumerations. The general conclusions
depend on the arguments above, not extrapolation from finite tests.
