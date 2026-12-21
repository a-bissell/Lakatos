# Priority review of Corollary 2

I reviewed version 2 of *Four-clique gains under triangle-constrained switches*. I found no earlier statement of the isolate-constrained maximum or its equality with the switch excess. **The formula has weak standalone novelty.** A standard vertex insertion argument gives a sharp, more general inequality, and published results already cover the extremal graph reduction and the relevant cut computation. The part worth emphasizing is how the signed masks convert a switch into this specific budget and realize every admissible graph in reverse. Retain the draft's caution about priority.

## How close earlier results come

1. Chen, Wu and Deng, [*The Extremal Values of Some Monotonic Topological Indices in Graphs with Given Vertex Bipartiteness*](https://match.pmf.kg.ac.rs/electronic_versions/Match78/n1/match78n1_103-120.pdf#page=3), MATCH 78 (2017), 103–120, Proposition 1(ii), pp. 105–106, give the same completion to \(K_p\vee K_{a,b}\) for connected graphs of order \(h\) with vertex bipartiteness at most \(p\), for strictly edge-increasing indices. The hypotheses matter. Remove \(p=\tau(G)\) isolates, connect any remaining components by bridges, and use the index \((h^2+1)f+|E|\). Bridges preserve both parameters by independently orienting the component cuts, including after vertex deletion. The index strictly increases on adding edges and comparisons prioritize the integer \(f\). For \(p>0\) the remaining order \(h=s-p\) satisfies \(h\ge p+2\), since any two vertices induce a bipartite graph. The case \(p=0\) is trivial. Thus the cited proposition already yields the family in Section 4 for the graph problem. It does not select balanced parts for this objective. Cite it if retaining the completion argument.

2. Huanyi Zhou, [*Asymptotic Rank of Weighted Graph Tensors via Completely Positive Bounds*](https://arxiv.org/pdf/2610.34273#page=63), Theorem 6.10 and proof, gives the whole-part subset-sum computation for MaxCut of complete multipartite graphs. The [arXiv record](https://arxiv.org/abs/2610.34273) dates v3 to 11 November 2026, before the draft date. For part sizes \(a,b,1,\ldots,1\), \(a\ge b\), a subset closest to half has size \(\lceil h/2\rceil\) if \(a\le\lceil h/2\rceil\) and size \(a\) otherwise. This recovers the two cut values. Together with Proposition 1 this leaves a short optimization over part sizes and \(p\). Neither cited result supplies the switch correspondence.

3. [Zaslavsky's signed graph notes](https://people.math.binghamton.edu/zaslav/Oldcourses/581.F14/course-notes.pdf#page=73), Lemma D.10, Proposition D.11 and Theorem D.13, cover the half-degree observation, the all-negative MaxCut translation and Petersdorf's unrestricted complete-graph extremum. The latter yields the first term of the difference below. Subtracting two unrestricted upper bounds would be invalid. The extension argument supplies the difference. [García-Vázquez (2016)](https://idus.us.es/items/4d7580ec-4aa6-4e16-a264-132434232318) uses the paired frustration terminology but addresses line graphs and vertex lower bounds.

## Independent shortcut and significance

For any graph \(A\) of order \(h\) and any \(p\)-set \(S\), define \(B(k)=\lfloor(k-1)^2/4\rfloor\). Then

\[
 f(A)-f(A-S)\le \sum_{j=h-p}^{h-1}\lfloor j/2\rfloor=B(h)-B(h-p).
\]

Extend an optimal cut of \(A-S\) one vertex at a time. With \(j\) vertices present, one side costs at most half the new vertex's current degree, rounded down. The sum telescopes. The same proof works for signed frustration by counting unsatisfied incident edges under the two possible labels.

Removing \(p\) isolates and taking \(S\) to be a minimum transversal gives \(f(G)\le B(s-p)-B(s-2p)=g_s(p)\). Equality for each feasible positive \(p\) follows by deleting the edges internal to two balanced parts of a fixed \(s-2p\) vertex subset of \(K_{s-p}\). This removes exactly \(B(s-2p)\) edges, so the original frustration \(B(s-p)\) can fall by at most that amount. The remaining graph has transversal number exactly \(p\) because the two nonempty parts and the clique give a \(K_{p+2}\) by selecting one vertex per part. Add the isolates. The draft's integer optimization now applies unchanged. The same proof bounds the positive-edge graph directly in Section 4, where only a transversal of size \(p\) is needed.

This argument extends the cheaper-side step already in Section 3. It explains why even a previously unpublished rounding formula would offer limited independent evidence of originality.

## Search scope and limitations

I searched the public web using combinations of “vertex bipartiteness” and “edge bipartiteness” with bounds, “given vertex bipartiteness” with maximum edges and join, “bipartite edge frustration” with “bipartite vertex frustration”, “frustration index” with “frustration number” and maximum degree, “odd cycle transversal” with “edge bipartization” and isolates, “isolated vertices” with “max cut” and n²/12, “maximum frustration” with Petersdorf, and “maximum cut” with “complete multipartite graphs” and whole parts. The search covered the equivalent order budget \(h+\tau(A)\le s\) through fixed-order bounded-transversal results, since padding with isolates preserves both costs. I checked the main proposition and cut proof in public PDFs. Some related publisher results were visible only as abstracts or snippets. I did not search subscription citation indexes or systematically cover non-English sources. A differently indexed deletion inequality could settle the graph portion directly. No claim of first publication follows from this search.
