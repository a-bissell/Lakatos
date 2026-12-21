# Independent referee report on Four-clique gains under triangle-constrained switches

**Verdict.** Both theorems hold as stated, including the absolute versions. I found no gap in the extremal construction or the matching upper bound. One boundary convention in the NP-completeness corollary merits a small edit. This review covers the mathematics and the reduction, assuming the quoted cubic MaxCut hardness result. It does not assess priority or verify the bibliography.

## Theorem 2

The strongest potential obstruction is that the optimizer of \(F_t\) may exempt vertices other than the intended clique vertices. The exchange works. Start with a simultaneous minimizer of the residual uncut count over exemptions and colors. If a nonclique vertex is exempt, at least one of the \(p+t\) clique vertices remains. Replace that clique vertex in the residual graph by the exempt vertex, keeping its color. Among the other residual vertices every neighbor of the replacement was a neighbor of the removed vertex. This holds even for an isolate. No new uncut edge can appear under this identification. Iteration gives an optimizer with precisely \(t\) clique exemptions. The residual graph is exactly \(J\). The enlarged graph scores one per edge and its net triangle gain is \((p+t)-p=t\).

For the upper bound, the reserved set may have **either** sign after orienting the four-clique gain. Its incident edges each score at most one. Outside it, each negative mask is isolated in the positive-edge graph. The only positive neutral pairs are \(7,13\) and \(11,14\), so a single bipartition accommodates all neutral gains. Completing the remaining positive vertices to a clique and adding every allowed cross edge gives a spanning supergraph. For each coloring its uncut count only increases under completion, hence the same holds for the minimum. A maximum cut of the positive-edge graph gives a feasible lower bound on the residual credit in \(F_t\), even when some original edges carry negative scores.

An independent check of balancing uses the equivalent expression
\[
f(J)\le {p\choose2}+pz-\left(\lfloor h^2/4\rfloor-\lfloor z^2/4\rfloor\right).
\]
When \(a\le\lceil h/2\rceil\), place \(a\) on the larger side and \(b\) on the smaller. Both fit and clique vertices fill the vacancies. No cut on the active vertices can do better. When \(a>\lceil h/2\rceil\), separating \(a\) leaves only \({p\choose2}+pb\) uncut edges. The floor difference in parentheses is a sum of \(p\) increments \(\lceil x/2\rceil\) for \(z\le x<h\), each at most \(a\). This proves the bound directly. Balanced parts attain it, including when either part is empty.

Writing \(Q=(s-1)^2/12\), expansion gives \(4g_s(p)=2(s-1)p-3p^2+\epsilon(s-p)-\epsilon(s)\). Thus every value is at most \(Q+1/4\), and the nearest integer to \((s-1)/3\) gives at least \(Q-1/3\). The chosen integer is nonnegative and at most \(s/3\) by the distance bound. The interval contains the integer maximum and lies strictly within half a unit of \(Q\), resolving rounding. For \(s=0,1\) the construction has \(p=0\), and every edge is automatically credited. For \(t=0\) the exchange is vacuous.

## Theorem 1 and consequences

For terminal indicators \(x_i\), the signed contribution factors as \((x_0-x_3)(x_2-x_1)\). The absent matching rules out three terminals in a clique. Applying the factorization to intersections recovers both local identities for all optional terminal edge choices. Swapping labels 1 and 2 after reversal preserves both optional pairs and negates both gains. This allows an absolute objective even if the two gains originally had opposite signs.

The code inequality handles all signs. Outside the reserved set, two positives pay the full charge. Opposite signs cancel and cannot gain. Two negatives either lose one or differ in both bits. A neutral gaining with a positive differs in one bit from its code. A neutral matching a negative code contains that negative pair and loses one with it. Other negative-neutral pairs have distance at least one. The two gaining neutral pairs have distance two. On reserved edges both credits are certain and at most one charge can be negative, which precludes a gain. Regularity cancels the remaining sum exactly. Masks 5, 7, 13 realize the lower bound even on edges internal to the exempt set.

The cubic identity follows because a single deletion lowers the uncut minimum by at most one and an endpoint of an optimal uncut edge achieves one whenever the minimum is positive. The amplification has the required strict margin of one in the no case. **Minor edit.** Specify a nonempty cubic source graph. Under a convention that admits the empty cubic graph, the empty instance with threshold zero is a yes instance, but copying it cannot realize positive fixed \(t\). Restricting the source to nonempty graphs preserves hardness. Alternatively map that exceptional instance to \(t+1\) copies of \(K_4\) with threshold zero.

## Independent finite checks

I ran two fresh enumerations without using the manuscript verifier.

* For \(0\le m\le5\), I enumerated all \(16^m\) mask assignments and deduplicated by the nonnegative triangle gain and the vector of signed scores on all vertex pairs. Sign reversal covers negative triangle gains. I summed the scores on each labeled graph and independently optimized credit over all disjoint choices of exemptions and one cut side. All 1,100 graphs passed the lower bound and all 28 regular graphs passed equality for both objectives. The maximum excess vectors in increasing order of \(t\) were all zero through three vertices, then \((1,0,0,0,0)\) and \((1,1,0,0,0,0)\) for both objectives.
* For all 1,547 triples \(0\le t\le m\le24,\ 0\le2p\le m-t\), I enumerated residual counts of clique vertices, the two parts, and isolates in the balanced construction. For every feasible residual count I enumerated the counts on one cut side. Each side with counts \(i,j,k\) in the three active groups contributes \({i\choose2}+i(j+k)+jk\) uncut edges. The minimum over both exemptions and cuts always equaled \(g_s(p)\), and maximizing over \(p\) gave the stated integer in every case.
