# Phase 6 literature and provenance review

**2026-12-21 — KNOWN-FAMILY.** The sharp switch bound is an elementary
corollary of an established single-edge clique identity. I found no
explicit statement of the same all-k maximum with equality witnesses
in the sources reviewed. Record this as a machine recovery and proof
of a specialization. The evidence does not establish publication
priority or support a claim of original mathematics.

## Question and inclusion criteria

Count every k-vertex complete subset in a simple undirected graph,
including subsets of larger cliques. A legal switch replaces edges
01 and 23 by absent edges 02 and 13 on four distinct vertices.
For N ≥ 4 and 3 ≤ k ≤ N, maximize the absolute change over all graphs
on N vertices and all legal switches. The result is C(N−4,k−2), with
C(a,b) the binomial coefficient, zero for b > a.

An exact match must imply this maximum directly, including sharpness,
under equivalent hypotheses. Each switch preserves degrees, but the
maximum ranges across degree sequences. Clique number, maximal clique
counts and cliques in a graph of realizations answer different questions.

## Evidence and derivation

1. Hoede and Li, [Clique polynomials and independent set polynomials
   of graphs](https://ris.utwente.nl/ws/files/32066349/clinique.pdf#page=8),
   *Discrete Mathematics* 125 (1994), 219–228, p. 226, Corollary 3.6,
   last display, give the single-edge recurrence. Teimoori Faal
   [restates it](https://dergipark.org.tr/en/download/article-file/1516066#page=3)
   on p. 25, Lemma 2.3, equation (3).
2. Ibrahim's [2019 preprint](https://arxiv.org/pdf/1910.11196#page=3)
   gives a counterexample to the broader expansion in Theorem 3.4.
   Deleting two edges of a triangle illustrates the danger of counting
   one destroyed clique twice. Only the single-edge case is needed here.
3. Fukami and Takahashi, [Controlling Clustering Coefficient of Graphs
   by Means of 2-Switch Method](https://www.cc.okayama-u.ac.jp/imelab/pdf/nolta2011fukami_takahashi.pdf#page=2),
   NOLTA 2011, p. 65, proof of Theorem 1, analyze the four triangle
   gain and loss terms for this move. This precedes our k = 3 reasoning.
   Their objective is clustering, and this passage does not state the
   all-k extremum.

Write c_j(F) for the number of j-cliques. Taking coefficients in the
single-edge recurrence gives, for an edge uv of F,

    c_k(F) − c_k(F−uv) = c_{k−2}(F[N_F(u) ∩ N_F(v)]).

Indeed, removing u and v from each lost clique gives a bijection
onto the indicated common-neighborhood cliques. This proves the
identity independently of any multi-edge expansion.

Delete 01 then 23 from G, and 02 then 13 from the switched graph G′.
Both paths end at the same graph H. At each deletion neither remaining
terminal can be a common neighbor of the endpoints, since the opposite
matching is absent. All external adjacencies stay fixed. Subtract the
two telescoping sums for G′−H and G−H, grouping by the same external
(k−2)-clique U. Put x_i = 1 if i sees every vertex of U and 0 otherwise.
Its contribution to c_k(G′) − c_k(G) is

    x_0 x_2 + x_1 x_3 − x_0 x_1 − x_2 x_3 = (x_1 − x_2)(x_3 − x_0).

Each factor has magnitude at most one. There are at most C(N−4,k−2)
choices of U. For equality make all external vertices a clique and
join each to exactly 0 and 2 for gain, or exactly 0 and 1 for loss.
Start with only 01 and 23 among terminals. Since U is nonempty, every
term has the desired sign. When k > N−2 the sum is empty and both
constructions attain zero. At k = 2 edge count is invariant.

The cancellation and equality examples complete the deduction here.
The cited recurrence alone states no switch maximum.

## Provenance of the computation

- The [Phase 5 campaign](campaign.md) and subsequent analysis supplied
  the earlier result. Failure of the local theorem library to explain
  it measured library coverage.
- The [Phase 6 learner](clique-discovery.md) searched a supplied grammar.
  The designer knew the result. The learner received neither the target
  formula nor prior maxima. The [frozen model](clique-model.json) and
  held-out checks document recovery within that experiment.
- The [proof and certificate](../PROOF_clique.md) document the search
  templates, checked algebra, constructions and trusted counting steps.
  The external recurrence above provides a separate retrospective
  derivation. [Commit 663e1c4](https://github.com/a-bissell/Lakatos/commit/663e1c4d59931e19502d8f306b75c2fe1fab795c)
  records the combined work before this review. One snapshot cannot
  independently date each step or establish historical priority.

## Search scope and decision rule

Representative web searches on the review date included
`"2-switch" "number of cliques" k-cliques graph edge swaps`,
`"complete subgraphs" "double edge swap" clique count change rewiring`,
`"binom{n-4}{k-2}" cliques degree preserving switch`,
`"independent sets" "2-switch" number independent k-sets graph`,
`"clustering coefficient" "single 2-switch" triangles graph` and
`graph "clique polynomial" edge deletion common neighborhood recurrence difference`.
The independent-set search uses graph complementation, which reverses
the switch. arXiv full-text searches included
`"2-switch" AND "cliques" AND "degree sequence"` and
`"clique polynomial" AND "edge" AND "Hoede"`.

Confidence is high in the deduction, limited in the negative search
finding. Formula indexing, alternate terminology and inaccessible
full texts can hide equivalent statements. No exhaustive citation
index or subscription database review was performed. Reclassify as
KNOWN if a source explicitly establishes the equivalent sharp theorem.
Before any priority claim, check forward citations and specialist
indexes for equivalent extremal and independent-set formulations.
