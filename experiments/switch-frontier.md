# Clique changes at fixed triangle gain and the maximum cut of the exterior

Research note, 21 December 2026. The [literature screen](switch-frontier-literature.md)
found related work on switching and bipartization. Priority remains open.

## Abstract

Fix a graph H outside the four terminals of a degree-preserving switch.
Among terminal attachments that preserve the triangle count, the largest
gain in four-cliques is exactly MaxCut(H) whenever H is regular. Prescribing
a triangle gain t ≥ 0 gives a version of MaxCut with t vertices exempted.
Two explicit cuts prove the upper bound. For arbitrary H on m vertices
the largest possible excess over this cut bound is the nearest integer to
(m−t−1)²/12. We also determine sharp signed changes of higher clique
counts at every feasible triangle change when H may vary.

## Setting and local identity

All graphs are finite, simple and undirected. Start with a fixed induced
exterior H on m vertices. Add terminals 0,1,2,3 and replace the edges
01,23 by absent edges 02,13. Edges 03,12 are optional and unchanged.
Each exterior vertex v has a terminal neighborhood X(v) encoded by the
sum of 2^i over its members. We optimize over these attachments. Each
individual move preserves all labeled degrees. Different choices of
attachments may have different degree sequences.

Write Δ_k for the signed change in the number of k-vertex complete
subsets, after minus before. Define σ(X) to be +1 for 02 or 13 (masks
5,10), −1 for 01 or 23 (masks 3,12), and zero otherwise. For r ≥ 1,

    Δ_(r+2) = Σ_{U an r-clique of H} σ(⋂_{v in U} X(v)).

Indeed a changing clique must contain a changed edge. A third terminal
is impossible since in either graph a perfect matching is absent.
For a common neighborhood of size three one old and one new edge
cancel, and for size four both pairs cancel. This is the
[single-edge argument](clique-provenance.md). In particular Δ₃ is
the sum of vertex signs and Δ₄ is the sum of edge scores.

## 1. A cut formula for regular exteriors

For 0 ≤ t ≤ m put

    M_t(H) = max Δ₄ subject to Δ₃ = t,
    F_t(H) = max_{|T|=t} (edges meeting T + MaxCut(H−T)).

Count an edge meeting both endpoints in T once. A cut need not have
equally sized parts. Equivalently |E(H)|−F_t(H) is the fewest edges
that must be removed after t vertex deletions to leave a bipartite graph.

**Theorem 1.** For every H, M_t(H) ≥ F_t(H). For regular H equality
holds. In particular M_0(H) = MaxCut(H) on regular graphs.
The formula also gives max |Δ₄| when |Δ₃| = t on regular graphs.

**Construction.** Give vertices of T mask 5. Give the two color classes
of a maximum cut of H−T masks 7 and 13. All edges meeting T and all
crossing edges score +1. Every other edge scores zero. Only vertices
of T contribute to Δ₃.

**Upper bound.** Given arbitrary attachments of triangle gain t,
reserve any t positive vertices as T. Set b(v) = 0 on T and
b(v) = σ(X(v)) elsewhere. Then Σ_v b(v) = 0.

Color each unreserved vertex twice using this table. Read the two
bits of its code as colors in two cuts of H−T.

    mask   0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15
    code  01 01 01 00 01 01 01 00 01 01 01 00 11 11 11 00

Let c_i(uv) be one if uv meets T or crosses cut i, zero otherwise.
The local certificate is

    2 σ(X(u) ∩ X(v)) ≤ c_1(uv) + c_2(uv) + b(u) + b(v).       (1)

Here is a direct verification. For an edge meeting T the two credits
are automatic, and an unreserved negative endpoint prevents any gain.
For unreserved pairs the following cases suffice.

- Two positives supply two units. A positive and a negative cannot gain.
  Two equal negatives lose one, and opposite negatives differ in both bits.
- Positive and neutral can gain only if the neutral contains the positive
  pair. Such a neutral has at least three terminals, hence a constant
  code that differs from 01 in one bit.
- Negative and neutral need one differing bit unless they lose one.
  Equality of codes here means a neutral of size at least three that
  contains the negative pair, so they do lose one.
- Two neutrals can gain only with masks 7 and 13, or 11 and 14.
  Both combinations differ in both bits.

Summing (1) over edges first credits the average of the two exempted
cuts. Bounding that average by the optimum yields

    Δ₄ ≤ F_t(H) + ½ Σ_v deg_H(v) b(v).                          (2)

Regularity cancels the correction. One of the two cuts therefore pays
for the entire gain. This gives a linear-time extraction of a cut with
exemptions from any proposed attachment. For Δ₃ = −t reserve t negative
vertices instead. Every incident score is nonpositive, so (1) still
holds. Reversing the switch handles a negative Δ₄. □

**A tempting shortcut fails.** At t = 0 take four disjoint triangles,
each labeled 5,7,13, and a disjoint four-cycle alternating 3 and 12.
The exterior is 2-regular and scores 12. Keeping the neutral colors
and independently tossing fair coins for all signed vertices would
credit only 10 edges in expectation. The two negative types need
correlation in this example. The table handles it without randomness.

**Complexity.** For maximum degree at most three, inserting a deleted
vertex on its cheaper side leaves at most one more uncut edge.
Conversely, deleting an endpoint of an uncut edge in an optimal cut
removes at least one uncut edge until none remain. Hence for cubic H,

    M_t(H) = min(|E(H)|, MaxCut(H) + t).

The decision problem with input H and threshold L, asking if some
attachment has Δ₃ = 0 and Δ₄ ≥ L, is NP-complete even for cubic H.
Membership follows by checking the masks. Hardness follows from
[cubic MaxCut](https://doi.org/10.1016/S0304-3975(98)00158-3) by
the identity reduction. For any fixed positive t use t+1 disjoint
copies and threshold (t+1)L for 0 ≤ L ≤ |E(H)|. This concerns choosing
attachments. Evaluating a specified switch is easy.

## 2. Exact worst excess without regularity

**Theorem 2.** For s = m−t,

    max_{|V(H)|=m} (M_t(H) − F_t(H)) = nearest_integer((s−1)²/12).

The same worst excess holds for the absolute objective with |Δ₃| = t.
Reverse the switch to take Δ₄ ≥ 0 and reserve vertices of the majority
sign. All arguments below permit either reserved sign for the upper bound.

For example, at t = 0 a triangle plus an isolated vertex scores 3
with labels 5,7,13 on the triangle and 3 on the isolate. Its maximum
cut has size 2. The extra unit is best possible for m = 4.

**Reduction.** Reserve T as before. Among the remaining vertices let
p be the number of positives, also the number of negatives. There
are z = s−2p neutrals. No positive-scoring edge touches a negative.
The positive edges between neutrals are bipartite by the mask pairs
in the last case of (1). Thus outside T the positive edges form a
subgraph of J consisting of a p-clique joined to a complete bipartite
graph with part sizes a,b summing to z, and p additional isolates.

For a graph L put f(L) = |E(L)|−MaxCut(L). This is the minimum number
of uncut edges and is monotone under adding edges. Credit all edges
meeting T and cut the positive edges outside T as well as possible.
Since ignored negative edges can only reduce the score,

    Δ₄ − F_t(H) ≤ f(positive edges outside T) ≤ f(J).

**Balancing.** Write a ≥ b and h = p+z. If a ≤ ceil(h/2), keep the
two parts opposite and distribute the clique vertices to give a
balanced cut of the h nonisolated candidates. Every crossing edge is
present, so the cut attains floor(h²/4). The edge count is maximal
at balanced a,b. Otherwise separating the larger part gives a cut of
size a(h−a). Its shortfall from floor(h²/4) is at most
floor(z²/4)−ab, since floor(x²/4)−a(x−a) is nonincreasing from z
through h ≤ 2a. This proves the same upper bound in both cases,
attained at balanced a,b.

    f(J) ≤ g_s(p) = C(p,2) + pz + floor(z²/4) − floor((p+z)²/4).

**Attainment with exemptions.** Start with balanced J and add t vertices
forming a clique joined to all p+z active vertices. Keep the p negative
isolates isolated. Give the enlarged clique mask 5, the two parts
masks 7 and 13 and the isolates mask 3. Every edge scores +1 and the
triangle gain is t. Exempting t clique vertices minimizes residual
uncut edges. Indeed, if a nonclique vertex is exempt and a clique
vertex is not, swap them and give the returning vertex the displaced
vertex's color. Its neighbors among remaining vertices form a subset
of the displaced vertex's neighbors. This proves optimality, including
when the returning vertex is isolated. The excess is exactly g_s(p).

**Rounding.** Write ε(x) = x mod 2. Expanding the floors gives

    g_s(p) = (s−1)²/12 − 3/4 (p−(s−1)/3)² + (ε(s−p)−ε(s))/4.

The maximum exceeds the first term by at most 1/4. Choosing p nearest
to (s−1)/3 gives distance at most 1/3 and a shortfall at most 1/3.
This p lies in [0,floor(s/2)], including p = 0 for s = 0,1.
Integrality proves the asserted nearest integer. □

## 3. Higher cliques when the exterior may vary

**Theorem 3.** For −m ≤ t ≤ m, r ≥ 2 let z = m−|t|. With C(a,r)
zero for a < r, the maximum of Δ_(r+2) subject to Δ₃ = t is

    U_r(m,t) = C(m+min(t,0),r) − C(floor(z/2),r) − C(ceil(z/2),r).

The minimum is −U_r(m,−t) by reversal. For fixed t one construction
attains all upper bounds simultaneously in r. A second attains all
lower bounds.

**Proof.** Suppose there are d negatives and p = d+t positives.
A contributing gain cannot include a negative. Split the m−d−p
neutrals by whether they contain both terminals 0 and 3. No all-neutral
gain is monochromatic. In the first class both terminals survive.
In the second class a neutral containing 02 must also contain 1, and
a neutral containing 13 must also contain 2. Neither intersection
can be exactly the desired pair.

With class sizes a,b this leaves at most C(m−d,r)−C(a,r)−C(b,r)
possible gains. Discrete convexity of C(x,r) makes balanced sizes
optimal. Increasing d by one removes one vertex from each balanced
class when the step is feasible. The resulting change in this upper
bound is

    −C(m−d−1,r−1) + C(a−1,r−1) + C(b−1,r−1) ≤ 0,

by counting subsets in disjoint blocks. Indeed a,b ≥ 1 at a feasible
step, (a−1)+(b−1) ≤ m−d−1 and r−1 ≥ 1. Thus take
d = max(0,−t). Isolate the negatives in H and make all remaining
vertices a clique. Use masks 3 for negatives, 5 for positives and
7,13 for the balanced neutral classes. Every allowed subset gains
one and there are no losses. □

For four-cliques all integer values between the endpoints occur.
In a maximizing construction every exterior edge contributes zero
or one. Remove scoring edges one at a time without changing Δ₃.
Reverse the construction for the other sign.

## Computational evidence and attribution

The research team proposed the cut objective, the conservation correction
language and the extremal constructions. A separate review caught the
independent-rounding error and the need to keep negative isolates
disconnected from the exempt clique. The [search](../domains/graphs/cut_search.py)
found the displayed two-cut palette and coefficient 1/2 without a
supplied palette. It tests equal-weight mixtures and a single degree
correction. One deterministic mask coloring cannot satisfy these
local inequalities. The checker tests all 210 unordered pairs with
repetition of the 16 labels plus four reserved types. The graph-level
summation and extremal arguments are mathematical proofs by hand.

Run from the repository root with Python 3.11 or later.

    python -S -m domains.graphs.cut_search
    python switch_frontier.py

The [validation script](../switch_frontier.py) enumerates all 209
unlabeled exteriors on zero through six vertices, including 21 regular
ones, and all response-distinct attachment vectors. Masks are merged
only if they have identical intersections scored against all 16 masks.
The separate full-graph counter checks witnesses and random graphs
through N = 12. Of 704 candidate rounded shifted squares, only
round((s−1)²/12) matched the optimized g_s values at s = 0,...,17.
The script tested s = 18,...,1000 separately. That sequence test
uses the reduced optimization, not an exhaustive enumeration of
large graphs. The proof of Theorem 2 explains why it works.
