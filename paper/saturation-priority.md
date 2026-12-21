# Signed saturation — priority review, 21 December 2026

**Assessment.** No exact predecessor was located in the material examined.
The reduction from matching changes to a four-label constraint is the
specific contribution to emphasize. Once those labels are available,
the threshold follows readily from the definition of vertex bipartization.
Theorem 3 is useful for explaining the isolate condition, with limited
evidence for originality as a separate result.

## What would count as a match?

For a fixed simple exterior G, optimize over the terminal attachments of
a single legal two-edge switch. Require the signed four-clique increase to
equal the number of exterior edges. The attainable signed triangle changes
are precisely the integers from τ(G) − i(G) through |V(G)|. An earlier
result phrased in terms of terminal neighborhoods, constrained labeling
or weighted homomorphisms could imply this without using the word
“saturation”. A minimum-cost result alone needs an additional argument to
establish all intermediate values.

## The closest reduction

Represent the terminal neighborhoods as masks. Normalize positives to 5,
negatives to 3, and neutrals with first-cut color zero to 7, the other
neutrals to 13. This preserves the vertex sign and every positive edge
by [the local certificate](Switch.lean). All four labels are themselves
valid masks. Thus saturated assignments have exactly the same attainable
costs as homomorphisms into this four-vertex target:

| Mask | Allowed adjacent masks | Cost |
| --- | --- | ---: |
| 5 | 5, 7, 13 | 1 |
| 7 | 5, 13 | 0 |
| 13 | 5, 7 | 0 |
| 3 | none | −1 |

The three nonisolated target vertices form a triangle with one loop.
On the nonisolated source vertices, the preimage of 5 must be an odd
cycle transversal. Conversely, after choosing any transversal the rest
can map to 7 and 13. A minimum transversal therefore attains the least
cost there. Each source isolate can take cost −1, 0 or 1 independently.
Enlarging a transversal one vertex at a time and varying the isolate
costs proves the interval property. Adding one to all label costs would
make them nonnegative while translating every total by |V(G)|.

## Comparison with prior work

- [Minimum cost homomorphisms](https://arxiv.org/abs/cs/0602038) supplies
  the general cost model. The relevant part here is the formulation,
  not a claim that its restricted target classes cover this mixed-loop target.
- [Chitnis, Egri and Marx, p. 2](https://arxiv.org/pdf/1308.1068#page=2)
  identify odd cycle transversal with deletion to a two-colorable graph.
  [Esmer et al., p. 20](https://arxiv.org/pdf/2210.10677#page=20)
  explicitly describe a universal target color for vertex deletion.
  These are substantial precedents for the role of mask 5. The cited
  passages do not derive the signed switch masks or the isolated
  negative color.
- [Chen, Wu and Deng, Proposition 1](https://match.pmf.kg.ac.rs/electronic_versions/Match78/n1/match78n1_103-120.pdf#page=3)
  establish the clique-join family for monotone indices under a vertex
  bipartiteness constraint. This concerns the extremal graph part of
  Corollary 2. See the [earlier priority analysis](round2-prior.md).
- [Nishimura, pp. 4–6](https://arxiv.org/pdf/1704.01951#page=4) and
  [Cooper, Dyer and Greenhill](https://arxiv.org/abs/2301.08499)
  provide triangle-constrained switching context. Their connectivity
  and sampling questions differ from attaining every exterior edge's
  maximum contribution in a single move.

## Search scope

Public web searches and arXiv text checks included these queries.

- `"2-switch" "triangle" "odd cycle transversal" clique graph degree preserving graph swaps`
- `"triangle-preserving" "4-clique" graph rewiring subgraph changes switches maximum`
- `"vertex bipartization" "isolated vertices" maximum cut "triangles" switching extremal signed`
- `"odd cycle transversal" "homomorphism" deletion looped triangle K2 vertex deletion`
- `"exact cost" graph homomorphism "minimum cost homomorphism" K3 loop bipartite deletion`
- `site:arxiv.org "minimum cost homomorphism" undirected graphs loops dichotomy`

This is a targeted public-source review, not a systematic search of
subscription indexes or a priority certificate. The most plausible
alternative terminology is the set of costs attained by homomorphisms
to a partially reflexive target. The research team knew the proposed
formula before this search.
