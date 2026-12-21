# Proof audit of Version 2

**Verdict.** Corollary 2 is correct in both directions. I found no required mathematical correction in the proofs. The audit covers the internal arguments, taking the cited hardness of cubic MaxCut as an input. I did not check bibliographic claims.

## Corollary 2

In fact the proof gives a stronger pointwise statement

$$M_0(G)=|E(G)| \quad\Longleftrightarrow\quad i(G)\geq \tau(G).$$

For necessity, equality forces every edge to score one, so the positive-edge spanning graph is the original graph. The negative vertices are isolated and the positive vertices are a transversal. Their cardinalities coincide. For sufficiency, a minimum transversal avoids all isolates, so choosing equally many isolated negative vertices always works. The three possible kinds of edges have intersections of mask 5. This includes edges internal to the transversal and does not require the transversal to be independent.

For an unsaturated optimum the same necessity argument applies to its spanning positive-edge graph \(L\). Keeping every vertex matters for the isolate count. Since \(M_0(H)\leq |E(L)|\) and \(\operatorname{mc}(H)\geq\operatorname{mc}(L)\), the excess on \(H\) is bounded by \(f(L)\). The converse construction realizes each admissible graph's value on that same graph. Empty graphs, empty transversals, and surplus isolates cause no exception.

## Independent extremal argument

The balancing argument in Section 4 is valid. A shorter upper bound works directly on \(L\). Start with a proper two-coloring of the \(z\) neutrals and leave the negative isolates aside. Insert positive vertices one at a time on the side with fewer already colored neighbors. After \(j\) insertions the next vertex adds at most \(\lfloor(z+j)/2\rfloor\) uncut edges. Thus, with \(h=z+p\),

$$f(L)\leq\sum_{j=0}^{p-1}\lfloor(z+j)/2\rfloor
=\lfloor (h-1)^2/4\rfloor-\lfloor (z-1)^2/4\rfloor=g_s(p).$$

Indeed \(D(x)=\binom{x}{2}-\lfloor x^2/4\rfloor=\lfloor(x-1)^2/4\rfloor\) satisfies \(D(x+1)-D(x)=\lfloor x/2\rfloor\), including at zero. The balanced join has \(\binom{h}{2}-\binom{z}{2}+\lfloor z^2/4\rfloor\) edges and cuts at most \(\lfloor h^2/4\rfloor\), forcing equality. The manuscript's exchange argument for the enlarged clique remains necessary for positive \(t\). It works because all surviving neighbors of the returned vertex were neighbors of the displaced clique vertex.

The parity term in the completed square has the stated sign. Rounding \(p\) gives an attainable integer within one third of the target, and every candidate lies at most one quarter above it. This proves nearest-integer optimality even at \(s=0,1\).

## Other checks

- Either missing matching excludes a terminal triangle. The local count remains valid for either status of both optional edges. Reversal and relabeling preserve those statuses. For the absolute version, reversal may change the triangle sign, which is allowed by the stated constraint.
- I checked all 400 ordered pairs of the 16 ordinary and four reserved mask states independently. None violated Lemma 2. Degree weighting cancels on regular exteriors because reservation leaves zero total charge.
- The subcubic reinsertion argument bounds the improvement per deletion by one. Restricting an optimal cut after deleting an endpoint of an uncut edge attains this improvement until the graph is bipartite. The copy reduction retains a one-unit decision gap and its threshold respects the edge cap.
- Independently enumerating all labeled graphs on zero through six vertices gave admissible graph counts of 1, 1, 2, 7, 45, 476, and 8374, with maxima of 0, 0, 0, 0, 1, 1, and 2. I tested whether removing exactly the isolate count of vertices could leave a bipartite induced subgraph, allowing the removal of isolates as padding. I also tested 60,116 join parameter choices through \(s=110\) by placing the two parts opposite each other and optimizing the clique split. This always met the greedy upper bound or improved it, with equality for balanced parts.

The pointwise equivalence and shorter bound are optional editorial suggestions.
