#set document(title: "Four-clique gains under triangle-constrained switches")
#set page(paper: "us-letter", margin: (x: 1.06in, y: 0.96in),
  header: context if counter(page).get().first() > 1 [
    #text(size: 9pt, fill: luma(90))[FOUR-CLIQUE GAINS UNDER SWITCHES #h(1fr) Research draft]
    #line(length: 100%, stroke: 0.4pt + luma(170))
  ], numbering: "1")
#set text(font: "Libertinus Serif", size: 11.8pt)
#set par(justify: true, leading: 0.64em)
#set heading(numbering: "1.")
#show heading: set text(fill: rgb("#183e51"), size: 15pt)
#let mc = math.op("mc")
#let gap = math.op("gap")
#let end = h(1fr) + $square.stroked$
#align(center)[
  #text(size: 22pt, weight: "bold", fill: rgb("#183e51"))[Four-clique gains under triangle-constrained switches]

  Revised research draft · Version 2 · 21 December 2026
]
#v(6pt)
*Abstract.* Fix a graph $H$ on the vertices outside a two-edge switch.
We optimize over attachments to the four terminals, prescribing a gain
of $t >= 0$ triangles. For regular $H$ the maximum gain in four-cliques
equals the maximum number of edges covered by a cut together with $t$
exempt vertices. At $t=0$ this is exactly MaxCut. A pair of explicit
colorings gives a constructive upper bound. For arbitrary $m$-vertex
exteriors the largest possible excess over the cut value is the nearest
integer to $(m-t-1)^2/12$. On $m-t$ vertices this is also the largest
edge bipartization number among graphs with at least as many isolates
as vertices in a minimum odd cycle transversal. We give sharp examples and
prove NP-completeness of attachment selection even for cubic exteriors.

= The optimization problem

Let $H$ be a finite simple graph on $m$ vertices. Add four terminals
$0,1,2,3$ with edges $01,23$ present and $02,13$ absent. Allow either
status for $03,12$. An attachment assigns to each exterior vertex $v$
a set $X_v subset.eq {0,1,2,3}$ of terminal neighbors. The switch
replaces $01,23$ by $02,13$, keeping every other adjacency fixed.
Write $Delta_j$ for the number of $j$-cliques after the switch minus
the number before, counting vertex subsets. The switch preserves every
degree. The degree sequence may vary across attachments.

Write $mc(H)$ for the maximum number of edges crossing a bipartition.
For an integer $0 <= t <= m$, define
$ M_t(H) &= max { Delta_4 : Delta_3 = t }, \ F_t(H) &= max_(T subset.eq V(H), |T|=t)
    (|E(H)| - |E(H-T)| + mc(H-T)). $
Thus an edge meeting $T$ receives one credit, even if both endpoints
belong to $T$. All other edges receive credit only when cut.

*Theorem 1.* $M_t(H) >= F_t(H)$, with equality if $H$ is regular.

*Theorem 2.* Put $s=m-t$. Among all simple graphs on $m$ vertices,
$ max_H (M_t(H)-F_t(H)) = floor((s-1)^2/12 + 1/2). $
Both theorems also hold with $M_t$ replaced by the maximum of
$|Delta_4|$ subject to $|Delta_3|=t$.

#pagebreak()
= Local scores and the two cuts

Encode a terminal subset by the mask $sum_(i in X) 2^i$. Define
$sigma$ to be $+1$ on masks 5 and 10, $-1$ on 3 and 12, and zero
elsewhere. Call these three types positive, negative and neutral.

*Lemma 1.* For every attachment,
$ Delta_3 = sum_(v in V(H)) sigma(X_v), quad
  Delta_4 = sum_(u v in E(H)) sigma(X_u ∩ X_v). $
*Proof.* Every changed clique contains a changed edge. In either
terminal graph a perfect matching is absent, so a third terminal
cannot belong to that clique. For each exterior vertex or exterior
edge, count the new and old terminal pairs inside its common terminal
neighborhood. A set of three terminals contains one pair of each
matching and the full set contains two of each. Only the indicated
two-element masks contribute. #end

For the lower bound, choose $T$ and a cut realizing $F_t$. Attach mask
5 to $T$ and masks 7 and 13 to the two sides. Their intersection is 5.
Lemma 1 gives $Delta_3=t$ and $Delta_4=F_t$. For example, a five-cycle
with alternating masks 7 and 13 except at the closing edge gains four
four-cliques with zero net triangle change.

For the converse assume $|Delta_3|=t$. Reserve $t$ vertices of the
majority sign as $T$, taking the empty set if $t=0$. Put $b(v)=0$
on $T$ and $b(v)=sigma(X_v)$ elsewhere. Thus $sum_v b(v)=0$.
On the remaining vertices take two cuts, one per bit of the following
codes. Let $c_i(e)$ indicate that $e$ meets $T$ or crosses cut $i$.

#align(center)[
  #table(columns: 3, stroke: none, inset: (x: 14pt, y: 4pt),
    table.hline(), [*Masks*], [*First cut*], [*Second cut*], table.hline(),
    [3, 7, 11, 15], [0], [0],
    [12, 13, 14], [1], [1],
    [All remaining masks], [0], [1], table.hline())
]

*Lemma 2.* Every edge $u v$ satisfies
$ 2 sigma(X_u ∩ X_v) <= c_1(u v) + c_2(u v) + b(u) + b(v). $
*Proof.* An edge meeting $T$ has both credits. If its score is positive,
neither endpoint is negative. Otherwise the two credits more than cover
the possible negative charge. For an edge outside $T$, the sum of
credits is the Hamming distance of its two codes.

#pagebreak()
Two positives supply two units of charge. A positive and a negative
cannot score positively, and their charges cancel. Equal negative
masks score $-1$, while distinct negative masks differ in both bits.

A positive and a neutral can gain only if the neutral contains the
positive pair. Such a neutral has at least three terminals, so its
code differs from 01 in one bit. A negative and a neutral cannot gain.
If their codes coincide, the neutral contains the negative pair, giving
score $-1$. Otherwise one differing bit suffices. Finally, the only
neutral pairs with a gain are 7 with 13 and 11 with 14. Both differ
in two bits. #end

*Proof of Theorem 1.* Let $C_i=sum_(e in E(H)) c_i(e)$. Summing
Lemma 2 gives
$ Delta_4 <= (C_1+C_2)/2 + 1/2 sum_(v in V(H)) op("deg")_H(v) b(v). $
For regular $H$ the last sum vanishes. Hence the better of these
two cuts credits at least $Delta_4$ edges, and neither credits more
than $F_t(H)$. Reversing the switch and interchanging terminal labels
1 and 2 negates both changes. This also proves the absolute version. #end

= Consequences

Given an attachment, the two cuts can be extracted in linear time.
Conversely the lower-bound construction translates a cut with exempt
vertices to an attachment in linear time. At $t=0$ the two optimization
problems therefore reduce to each other without loss on regular graphs.

Regularity may be dropped if every exterior vertex must retain its own
triangle count. Indeed, this means that all masks are neutral. The
degree correction vanishes term by term, and the lower construction
at $t=0$ uses only neutral masks. This restriction does not prescribe
triangle counts at the terminals.

Put $f(H)=|E(H)|-mc(H)$, the minimum number of uncut edges. Then
$F_t(H)=|E(H)|-min_(|T|=t) f(H-T)$. For maximum degree at most
three, reinserting one vertex into an optimal cut on the cheaper side
adds at most one uncut edge. When $f(H)>0$, deleting an endpoint of
an uncut edge of an optimal cut reduces $f$ by at least one. Iterating
and using Theorem 1 gives, for cubic $H$,
$ M_t(H) = min(|E(H)|, mc(H)+t). $

*Corollary 1.* For any fixed integer $t >= 0$, deciding whether a cubic
exterior admits an attachment with $Delta_3=t$ and $Delta_4 >= L$
is NP-complete. Indeed Lemma 1 verifies a witness in polynomial time.
Start from MaxCut on nonempty simple cubic graphs [1, p. 133] with
$0 <= L <= |E(H)|$. Excluding the trivial empty instance preserves
hardness. Connectivity is unrestricted. Take $t+1$ disjoint copies
and threshold $(t+1)L$. There are at least $t$ vertices and the edge
cap is at least the threshold. MaxCut adds over components, so
$mc(H) >= L$ yields a yes instance. Otherwise the gain is at most
$(t+1)(L-1)+t=(t+1)L-1$. Copying is polynomial for fixed $t$. #end

#pagebreak()
= The sharp excess for arbitrary exteriors

*Proof of Theorem 2.* Reverse the switch if necessary so that
$Delta_4 >= 0$. Reserve $T$ as in Lemma 2. Among the $s$ remaining
vertices there are $p$ of each nonzero sign and $z=s-2p$ neutrals.
Let $L$ consist of the positive-scoring edges of $H-T$. Crediting
every edge meeting $T$ and choosing a maximum cut of $L$ gives
$ Delta_4 - F_t(H) <= |E(L)| - mc(L) = f(L). $
No positive edge touches a negative vertex. Positive edges between
neutrals form a bipartite graph by the last case of Lemma 2. Thus $L$
is a subgraph of the join of a $p$-clique and $K_(a,b)$, together
with $p$ isolates, where $a+b=z$ and $a >= b$. Denote this graph by
$J$. Adding edges cannot reduce the minimum number of uncut edges,
so $f(L) <= f(J)$.

*Balancing the parts.* Write $h=p+z$. When $a <= ceil(h/2)$, put
the two parts opposite each other and distribute the clique vertices
to balance the $h$ vertices. Every crossing edge is present, so this
cut attains $floor(h^2/4)$. Otherwise separating the larger part from
the rest cuts $a(h-a)$ edges. In this case
$ floor(h^2/4)-a(h-a) <= floor(z^2/4)-a b, $
since $floor(x^2/4)-a(x-a)$ has forward difference
$ceil(x/2)-a <= 0$ for $z <= x < h$. Either way
$ f(J) <= g_s(p) := binom(p,2)+p z+floor(z^2/4)-floor(h^2/4), $
with equality at balanced $a,b$.

*Attainment.* Take balanced $J$ and enlarge its clique by $t$ vertices,
joining these vertices to both parts but leaving the $p$ isolates
isolated. Give the enlarged clique mask 5, the parts masks 7 and 13,
and the isolates mask 3. The triangle gain is $t$ and every edge
scores one. Exempting $t$ clique vertices minimizes residual uncut
edges. Indeed, exchange any exempt vertex outside the enlarged clique
with a nonexempt clique vertex, assigning the returning vertex the
displaced vertex's color. Every remaining neighbor of the returning
vertex was adjacent to the displaced vertex. The exchange cannot
increase the uncut count. Repeating yields the claimed exemption,
so the excess is exactly $g_s(p)$.

#pagebreak()
*Integer optimization.* Let $epsilon(x)$ be the remainder of $x$
modulo two. Expanding the floors gives
$ g_s(p) = (s-1)^2/12 - 3/4 (p-(s-1)/3)^2
             + (epsilon(s-p)-epsilon(s))/4. $
Thus the maximum is at most $(s-1)^2/12+1/4$. Choose the integer
nearest $(s-1)/3$. It lies in $[0,floor(s/2)]$ even for $s=0,1$,
and its distance is at most $1/3$. The shortfall from $(s-1)^2/12$
is at most $1/12+1/4=1/3$. Integrality proves the result. #end

The smallest strict example at zero triangle gain is a triangle
and an isolate. Masks 5, 7 and 13 on the triangle and 3 on the
isolate give three gains against a maximum cut of two.

= An equivalent bipartization extremum

For a graph $G$, let $i(G)$ count isolated vertices and $tau(G)$
be the minimum size of an odd cycle transversal, a vertex set whose
deletion makes $G$ bipartite. The minimum number of edges whose
deletion makes $G$ bipartite is $f(G)$ from Section 3. Indeed, deleting
the uncut edges of any cut suffices, and every bipartite remainder
admits a cut containing all its edges.

*Corollary 2.* For every integer $s >= 0$,
$ max_(|V(G)|=s, i(G) >= tau(G)) f(G)
  = max_(|V(H)|=s) (M_0(H)-mc(H))
  = floor((s-1)^2/12 + 1/2). $

*Proof.* Fix an $s$-vertex exterior $H$ and an attachment attaining
$M_0(H)$. Form the spanning graph $L$ of positive-scoring edges as
in Section 4. There are equally many positive and negative vertices,
say $p$ of each. All negatives are isolated in $L$. Deleting the
positives leaves a bipartite graph by Lemma 2's neutral-pair analysis.
Hence $tau(L) <= p <= i(L)$. Since $M_0(H) <= |E(L)|$ and
$mc(H) >= mc(L)$, the switch excess is at most $f(L)$.

Conversely, let $i(G) >= tau(G)$ and take a minimum transversal $S$.
It contains no isolate, since removing an isolate from $S$ would
preserve bipartiteness of the remainder. Choose $|S|$ isolates as $R$.
Use $G$ as exterior. Assign mask 5 to $S$, mask 3 to $R$, and masks
7 and 13 to the two sides of a bipartition of $G-(S union R)$.
The signs cancel. Every edge within $S$, from $S$ to the remainder,
or across the bipartition scores one. Thus $M_0(G)=|E(G)|$ and the
excess equals $f(G)$. Theorem 2 at $t=0$ completes the proof. #end

For explicit maximizers take $p$ nearest to $(s-1)/3$ and use the
balanced graph $J$ of Section 4. Its $p$ designated isolates suffice
because deleting the $p$ clique vertices leaves a bipartite graph.

#pagebreak()
= Related work and verification

*Switches.* Hoede and Li [2, Corollary 3.6, single-edge case] express a clique
polynomial increment using a common neighborhood. Lemma 1 derives
the required local counts directly. Fukami and Takahashi [3] analyze
clustering under a switch. Tabourier et al. [6, §3.3] sample graphs
with fixed triangle count. Nishimura [4] investigates disconnected
realization spaces with triangle constraints, and Cooper, Dyer and
Greenhill [5] study triangle-sensitive switch chains. Preserving a
triangle count permits simultaneous losses and gains. Here we optimize
over attachments for a single move on a fixed exterior.

*Bipartization.* Choi, Nakajima and Rim [7] showed $tau(G)=f(G)$ for
graphs of maximum degree three. This implies the interpolation in
Section 3. Deleting $t$ vertices can lower $tau$ by at most $t$, since
the deleted vertices extend a residual transversal to one in $G$.
Deleting from a minimum transversal, then deleting extra vertices if
necessary, attains $max(0,tau(G)-t)$. Apply [7] again to the residual
graph. Theorem 1 transfers this cost to switch gains for cubic exteriors.
Corollary 2 allows arbitrary degrees and imposes an isolate condition.

*Cut covers.* Šámal [8] studies fractional covering by cuts. Benedetto
Proença et al. [9] relate weighted cut covering to MaxCut. On unreserved
edges Lemma 2 gives a fractional cover of demands
$max(0,sigma(X_u ∩ X_v)-(b(u)+b(v))/2)$ using weight one half on each
cut. Reserved edges receive full credit. Regularity cancels the degree
correction when all edge inequalities are summed.

*Verification.* The verifier checks 2,048 six-vertex instances, 400 ordered
type pairs, the integer optimization through $s=100$ and Corollary 2
through six vertices. The cut table was found computationally. Research
and drafting used AI assistance. This draft makes no claim of priority.

#text(size: 9.8pt)[
  #set par(leading: 0.48em, spacing: 0.65em)
  *References*

  [1] P. Alimonti and V. Kann. #link("https://doi.org/10.1016/S0304-3975(98)00158-3")[Some APX-completeness results for cubic graphs]. Theoretical Computer Science 237 (2000), 123–134.

  [2] C. Hoede and X. Li. #link("https://ris.utwente.nl/ws/files/32066349/clinique.pdf")[Clique polynomials and independent set polynomials of graphs]. Discrete Mathematics 125 (1994), 219–228.

  [3] T. Fukami and N. Takahashi. #link("https://www.cc.okayama-u.ac.jp/imelab/pdf/nolta2011fukami_takahashi.pdf")[Controlling clustering coefficient of graphs by means of 2-switch method]. NOLTA (2011), 64–67.

  [4] J. Nishimura. #link("https://arxiv.org/abs/1704.01951")[Swap connectivity for two graph spaces between simple and pseudo graphs and disconnectivity for triangle constraints]. arXiv:1704.01951 (2017).

  [5] C. Cooper, M. Dyer and C. Greenhill. #link("https://arxiv.org/abs/2301.08499")[Triangle processes on graphs with given degree sequence]. arXiv:2301.08499 (2023).

  [6] L. Tabourier, C. Roth and J.-P. Cointet. #link("https://lioneltabourier.github.io/assets/pdf/Tabourier_Generating_Random_Graphs.pdf#page=10")[Generating constrained random graphs using multiple edge switches]. Journal of Experimental Algorithmics 16 (2011).

  [7] H.-A. Choi, K. Nakajima and C. S. Rim. #link("https://doi.org/10.1137/0402004")[Graph bipartization and via minimization]. SIAM Journal on Discrete Mathematics 2 (1989), 38–47.

  [8] R. Šámal. #link("https://arxiv.org/abs/0911.2589")[Cubical coloring — fractional covering by cuts and semidefinite programming]. arXiv:0911.2589 (2009).

  [9] N. Benedetto Proença, M. K. de Carli Silva, C. M. Sato and L. Tunçel. #link("https://arxiv.org/abs/2311.15346")[A primal-dual extension of the Goemans–Williamson algorithm for the weighted fractional cut-covering problem]. arXiv:2311.15346 (2023).
]
