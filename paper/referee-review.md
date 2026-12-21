# Internal referee review · 21 December 2026

Reviewed [version 1 source](reviewed-v1/switch-maxcut.typ) SHA-256
`06920596EFBE74474C8067151BB8A551AAB01D7FAA0B369317F99569B498A012`.
The [reviewed PDF](reviewed-v1/switch-maxcut.pdf) is archived alongside
the source. [Version 2](switch-maxcut.pdf) incorporates the revisions.
The reviewers were
separate AI agents with fresh contexts, using the same underlying model.
They did not receive one another's conclusions. This is an internal
check, distinct from external peer review.

## Mathematical decision — minor revision

[Referee one](referee-one.md) checked the local score, two-cut certificate,
regularity cancellation and reduction. [Referee two](referee-two.md)
focused on the freedom to exempt vertices other than the intended
clique, the unbalanced multipartite case and integer rounding.
Both reviewed both theorems and the variants with absolute values.
Neither found a counterexample to the theorems. Their finite checks
overlap and should not be added together as disjoint evidence.

Both flagged the same boundary case in the corollary. If the empty graph
counts as cubic, its MaxCut instance at threshold zero is a yes instance.
For positive t no number of copies has enough exterior vertices for
the prescribed triangle gain. The hardness conclusion survives because
excluding a trivial instance preserves NP-hardness.

**Suggested replacement for the last paragraph on page 3, after the
membership sentence**

> Start from MaxCut on nonempty simple cubic graphs [1, p. 133], with
> threshold 0 ≤ L ≤ |E(H)|. Connectivity is unrestricted. Use t+1
> disjoint copies of H and threshold (t+1)L. There are at least t
> vertices and the edge cap is at least the threshold. If mc(H) ≥ L
> the cubic formula gives a yes instance. Otherwise the attainable gain
> is at most (t+1)(L−1)+t = (t+1)L−1. The construction is polynomial
> for every fixed t.

## Additional adversarial search

The [independent optimizer](adversarial.py) avoids the proposed extremal
family entirely. Fix all terminal masks. The triangle gain is independent
of the exterior edges. Adding one exterior edge raises the optimal
exempted cut by zero or one, since every feasible choice receives zero
or one extra credit. Thus adding a positive edge cannot reduce the
excess and deleting a nonpositive edge cannot reduce it either. An
adversary may always take exactly the positive edges.

The script groups masks by triangle sign and positive response to each
of the 16 masks. The nine resulting types suffice even when repeated,
since vertices with identical response rows can be substituted one at
a time. Exterior relabeling leaves the objective unchanged. For each
multiset the script minimizes uncut edges over all exemptions and
two-colorings, stopping early at zero. Reversing a switch handles
negative four-clique changes while reversing the triangle sign.

Run `python -S paper/adversarial.py`. Across 48,620 multisets on zero
through nine vertices, signed and absolute worst excesses agreed with
Theorem 2 for every budget. At nine vertices the maxima in increasing
budget order were 5, 4, 3, 2, 1, 1, 0, 0, 0, 0. This particular reduction
does not preserve regularity. It tests the unrestricted theorem only.

## A methodological precedent

[Šámal's cubical coloring](https://arxiv.org/abs/0911.2589) studies
fractional coverings by cuts. [Benedetto Proença, de Carli Silva, Sato
and Tunçel](https://arxiv.org/abs/2311.15346) develop the weighted problem
and its dual relationship with MaxCut. The connection is explicit.
On unreserved edges take the nonnegative demand
max(0, σ(Xᵤ ∩ Xᵥ) − (b(u)+b(v))/2). Lemma 2 supplies a fractional
cover of these demands with weight one half on each of two cuts.
The treatment of reserved edges and cancellation of degree charges
complete the argument. Cite this context when describing the method.
The graph-specific demand, exact certificate and extremal gap still
require justification beyond the general cut-cover framework.

## Priority and citations

The [specialist report](referee-prior.md) identifies a significant
earlier result for Section 3. [Choi, Nakajima and Rim (1989)](https://doi.org/10.1137/0402004)
establish equality of the vertex and edge bipartization numbers for
graphs of maximum degree at most three. Let their common value be k.
After deleting t vertices, any odd cycle transversal in the remainder
can be extended by those vertices to one of the original graph.
Conversely, deleting up to t members of a minimum transversal realizes
the lower bound max(0,k−t), with arbitrary extra deletions if t exceeds k.
Apply their equality again on the remaining subcubic graph. This yields
the residual edge cost used in the manuscript. Keep the self-contained
proof and credit the precedent. Transferring this cost to the attachment
objective on cubic exteriors uses Theorem 1.
