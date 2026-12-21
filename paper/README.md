# Four-clique gains under triangle-constrained switches

[Second-round review of Version 2 and Corollary 2](round2-review.md)

[Skeptical referee review and proposed revisions](referee-review.md)

[Seven-page Version 3](switch-maxcut.pdf) · [Editable Typst](switch-maxcut.typ) · [Independent audit](verify.py) · [Original research note](../experiments/switch-frontier.md)

Version 3 gives the signed saturation criterion in Theorem 3, replaces
the balancing argument with greedy reinsertion, derives Corollary 2 using
Theorem 3, and places the clique-join construction in the literature on
vertex bipartiteness. See the [saturation priority review](saturation-priority.md).
The reviewed [Version 2 PDF](reviewed-v2/switch-maxcut.pdf) and
[source](reviewed-v2/switch-maxcut.typ) are archived.

Version 2 addresses the [referee reports](referee-review.md). Corollary 1
now excludes empty source graphs and proves the one-unit separation in
the reduction. Corollary 2 proves the equivalent bipartization extremum
in both directions. Section 6 credits the subcubic bipartization result
and explains the connection to weighted fractional cut covers.
The [reviewed PDF](reviewed-v1/switch-maxcut.pdf) and
[reviewed source](reviewed-v1/switch-maxcut.typ) preserve version 1.

Draft dated 21 December 2026. Author names and affiliations are intentionally
unset. No submission, outside review or publication priority is implied.

## Lean verification

**Theorems 1, 2 and 3 are verified end to end.** Run
`python -S paper/check_lean.py` from the repository root with Lean
4.37.1 installed. The [runner](check_lean.py) uses elan when available,
builds all four files in a fresh temporary directory with warnings treated
as errors, then reloads the compiled theorems and checks their axiom lists.
The proof uses only Lean's Std library.

### Theorem 1

[Theorem1.lean](Theorem1.lean) uses the graph and clique-count definitions
of Theorem 3. The following declarations are checked on a fresh import.

- `Switch.T1.unrestricted` proves existence of all three optima and the
  lower bounds for every exterior. Each credited edge meets the exempt
  set or crosses the cut. The Boolean disjunction counts it once.
- `Switch.T1.theorem1` proves that a single integer is the attained maximum
  for the exempted cut, signed gain and absolute gain on a regular exterior.
  The signed objective requires Δ₃ = t. The absolute objective allows
  either sign of Δ₃ and optimizes |Δ₄|.
- `Switch.T1.regularMaxima` uses equality of neighbor counts. The lemma
  `degree_eq` identifies those counts with incidence degrees.
- `Switch.T1.maxCut` eliminates the exempt set at t = 0. Its cut objective
  counts edges with differently colored endpoints directly.

The proof covers every integer budget from zero through the exterior
order, both optional terminal edges and the empty graph. The lower
construction paints the exempt vertices with 5 and the remaining
vertices with 7 or 13. For the reverse inequality, `reserve` selects
exactly t vertices of the majority sign. The two local cuts then have
zero net vertex charge. The weighted handshake identity converts the
endpoint sum into a sum over vertices, where regularity makes it vanish.
The better cut attains at least the signed gain. Swapping terminals 1
and 2 negates both changes, giving the absolute version.

### Theorem 2

[Switch.T2.theorem2](Theorem2.lean) proves that the greatest excess
over all simple exteriors of order m is ⌊((s − 1)² + 6)/12⌋, where
s = m − t. The subtraction takes place in the integers even at s = 0.
The Boolean parameter selects the signed or absolute objective. Each
inner optimum and the outer maximum must be attained.

The formal proof counts same-color pairs directly. Each class of size n
contributes n(n − 1) to twice the pair count.

- `excess` reserves t vertices and keeps the neutral coloring fixed.
  It splits the remaining positives to bring the two active color
  classes as close in size as possible. Subtracting the neutral pair
  count bounds the loss. `bound` also handles a negative four-clique
  change by reversing the switch.
- `sharp` takes p = ⌊s/3⌋ isolates, a clique of size p + t and two
  balanced independent parts totaling s − 2p vertices. For every
  exemption set, at least s − p vertices of the join remain.
  `witnessBound` counts their same-color pairs and subtracts all
  missing pairs in the original two parts. This proves sharpness
  directly without the manuscript's exchange argument.

### Theorem 3

The declaration [Switch.T3.theorem3](Theorem3.lean) quantifies over all
orders m, all simple graphs on Fin m, both independent optional terminal
edges and every integer t. It proves that an attachment with signed
triangle change t and four-clique gain equal to the exterior edge count
exists exactly when τ(G) − i(G) ≤ t ≤ m. No regularity, positive-order
or nonnegative-gain assumption is needed. The four terminal labels
fix the orientation of the switch as in the manuscript.

### Proof dependencies

The local certificate in [Switch.lean](Switch.lean) is reused. The local
score is computed from the two added and two deleted pairs. The kernel
checks the two-cut inequality for every pair of masks and reservation
flags, even flags irrelevant to the graph problem. The canonical map
preserves vertex scores and sends positive edges to positive edges.
The converse for arbitrary original masks is unnecessary. The four
representatives encode the exact allowed pairs after normalization.
Induction on the edge list proves that attaining the list length as
total score is equivalent to scoring one everywhere.

The graph-level proof in [Theorem3.lean](Theorem3.lean) proceeds as follows.

1. `full` builds the two adjacency relations on the disjoint union of
   terminals and exterior vertices. `simple` proves symmetry and absence
   of loops. `enumeration` proves that each vertex occurs exactly once.
   The definition `count` excludes or includes each vertex in turn,
   restricting later choices to common neighbors when including it.
   The exterior edge count uses the same recursion at size two.
2. `terminals` checks the four-vertex base cases. Induction over the
   exterior via `step`, `three` and `four` derives the score identities
   for arbitrary sizes. `fours` converts equality into a condition on
   every edge. `adjacency`, `isolated_iff`, `proper_iff` and `edge_count`
   relate the edge list to the adjacency representation.
3. `tau` is the least deletion count admitting a proper two-coloring
   of the remainder. `necessary` deletes positive vertices, uses a
   cut bit on the others and charges every negative vertex to an isolate.
4. `initial` gives isolates mask 3, deleted nonisolates mask 5 and
   the two remaining classes masks 7 and 13. Its gain is at most
   τ − i and necessity forces equality. `successor` changes a single
   mask from 3 to 7 or from a neutral label to 5. This preserves
   saturation and increases the gain by one. `reach` iterates the
   construction up to any requested t. This is an existence proof.
   The choice of minimum transversal is noncomputable.
5. `theorem3` combines both directions with the universal gain upper
   bound. The kernel reports only `propext`, `Classical.choice` and
   `Quot.sound`. There are no placeholders, added axioms or native
   evaluation.

## Literature update

This second pass extends the [initial search log](../experiments/switch-frontier-literature.md).
An exact precedent must allow the terminal incidences to vary while fixing
the exterior, or give a provably equivalent formulation. A theorem on
adjacent degree realizations could also subsume the statement without
using this terminology. I found no such match in the material examined.

**Triangle constraints.** Following reference 13 of
[Nishimura, pp. 4–6](https://arxiv.org/pdf/1704.01951#page=4) led to
[Tabourier, Roth and Cointet, §3.3](https://lioneltabourier.github.io/assets/pdf/Tabourier_Generating_Random_Graphs.pdf#page=10).
Fixed triangle count as a sampling constraint clearly predates this work.
Nishimura also distinguishes the stronger triangle sequence constraint.
Our neutral-mask observation fixes per-vertex triangle counts on the
exterior only. The main result allows compensating triangle gains and
losses there. [Cooper, Dyer and Greenhill](https://arxiv.org/pdf/2301.08499#page=1)
distinguish triangle-biased sampling and moves changing the triangle
set. A change of set permits zero net count. Their
[regular-graph paper](https://arxiv.org/abs/2012.12972) concerns regularity
of the whole graph. In our theorem regularity concerns the exterior alone.

**Cut side.** The objective after fixing exemptions is ordinary MaxCut.
Its deficit counts edges to delete to obtain bipartiteness. Optimizing
over exemptions minimizes this deficit after vertex deletion. At deficit
zero the least budget is the odd cycle transversal number. None of these
reformulations is a priority claim. The hardness premise is
[Alimonti and Kann, §4](https://par.cse.nsysu.edu.tw/resource/paper/2016/160607/Some%20APX-completeness%20results%20for%20cubic%20graphs.pdf#page=7).
The paper proves its own threshold reduction and uses no approximation
hardness claim for the new problem.

**Method.** The two-cut table is a distribution on maps from 16 labels
to bits. This suggests a search under valued constraint satisfaction,
including [Cohen et al., §2.2](https://arxiv.org/pdf/1608.01628#page=5).
Here the input payoff is an intersection score adjusted by vertex charges
and the output payoff is a cut. Applying the table requires a global
balance condition. The methodological analogy alone supplies neither
the specific table nor the irregularity extremum.

Representative additional web and arXiv-targeted queries included

- `"2-switch" "triangles" "4-cliques" graphlets preserving clustering rewiring`
- `"exactly" triangles degree sequence connected switches Nishimura`
- `"Generating constrained random graphs using multiple edge switches" triangle`
- `"mixed bipartization" graph vertex edge bipartization problem`
- `max cut complete multipartite graphs maximum cut formula bipartite subgraph`
- `"max-cut" "odd cycle transversal" equivalence cubic graph`
- `"fractional polymorphism" weighted graph valued constraint satisfaction fractional homomorphism`

The review used public search and accessible text, including backward
citation tracing. It was not an exhaustive citation-index search. The
most important remaining priority risk is an equivalent extremal result
phrased as a constrained graph labeling problem. Independent referee
review and citation searches through MathSciNet and zbMATH would help.

## Proof audit

1. Repeated endpoint labels must be allowed even though the graph has
   no loops. The verifier includes them. It generates both full graphs
   from edges and uses no search code or stored response table to count.
2. The 16 ordinary and four reserved types give 400 ordered cases, or
   210 unordered with repetition. All passed, with 122 ordered equalities.
   The zero sum of unreserved charges cancels only after weighting by
   exterior degrees. This is precisely where regularity enters.
3. Negating both changes by reversal handles absolute objectives.
   The signed theorem optimizes positive triangle gain. It does not give
   the signed optimum at a prescribed negative triangle gain.
4. In the excess proof, uncut-edge cost is monotone under adding edges
   by restricting any cut. The balancing inequality also covers empty
   classes. The added clique vertices must avoid the negative isolates.
   The exemption exchange preserves or reduces the number of uncut edges.
5. The verifier enumerates all splits through s = 100 using a second
   MaxCut calculation. Independent part vertices have identical
   neighbors, so moving each class intact to a best side never decreases
   a cut. The paper instead proves balancing and rounding for all s.
6. The hardness proof assumes simple cubic inputs, possibly disconnected.
   The full graph need not be cubic. Evaluating a specified attachment
   is polynomial. Choosing an attachment is the decision problem.
7. The standalone audit enumerates all 33,868 labeled graphs of orders
   zero through six. It computes the minimum vertex deletions by testing
   colorings after deletions in increasing order, then minimizes uncut
   edges for eligible graphs and checks the reverse attachment construction.
   The maximum edge costs by order are 0, 0, 0, 0, 1, 1, 2.

These computations complement the formal results listed under
[Lean verification](#lean-verification). The corollaries
remain outside that audit.

## Reproduction

From the repository root, run with Python 3.11 or later.

    python -S paper/verify.py
    python -S paper/round2-check.py
    python -S paper/round2_test.py
    python -S -m domains.graphs.cut_search
    python switch_frontier.py
    python check_all.py --slow --only "switch manuscript|switch frontier"

The standalone Python scripts use only the standard library. The switch frontier script checks
209 exterior isomorphism classes through six vertices, including 21
regular ones. Rebuild the PDF with Typst 0.15.2 and Libertinus Serif.

    typst compile paper/switch-maxcut.typ paper/switch-maxcut.pdf
