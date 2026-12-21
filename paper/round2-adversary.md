# Independent adversarial review of version 2

**Verdict.** Corollary 2 is correct, including orders zero and one. Its strongest contribution is the link to attachments. The numerical extremum follows quickly from an elementary vertex insertion argument. I would retain the corollary, shorten Section 4 and avoid asserting priority for the graph bound.

## A sharper statement for a fixed exterior

For every 0 ≤ t ≤ m,

    M_t(G) = |E(G)|  iff  τ(G) ≤ i(G) + t.

Indeed, attaining the edge count forces every edge to score +1. Every negative vertex is isolated and the positives form a transversal because all remaining nontrivial edges run between opposite neutral colors. There are t more positives than negatives. Conversely, if τ ≥ t, assign mask 5 to a minimum transversal and mask 3 to τ − t isolates. A minimum transversal avoids isolates. If τ < t, enlarge the transversal arbitrarily to size t and assign mask 5 to it, using no negatives. In both cases color the remaining vertices with 7 and 13. This proves the equivalence even for edgeless graphs. At t = 0 it explains exactly why the isolate constraint occurs. For a general attachment the proof of Corollary 2 correctly passes to the spanning positive-edge graph, where the deleted edges cannot increase the cut value.

## Short proof of the graph extremum

Put D(n) = floor((n−1)²/4) = binom(n,2) − floor(n²/4) for n ≥ 0. The maximum f among n-vertex graphs with τ ≤ k, for 0 ≤ k ≤ n, is exactly

    D(n) − D(n−k).

Start with a proper two-coloring after deleting k vertices. When j vertices have been colored, adding one on its cheaper side costs at most floor(j/2) = D(j+1) − D(j). Sum. For equality join a k-clique to a balanced complete bipartite graph on n−k vertices. Its edge count is binom(n,2) − D(n−k), and any cut has at most floor(n²/4) edges.

Remove p designated isolates of L in Section 4 and use n = s−p, k = p. The displayed difference is exactly the draft's g_s(p). This bypasses completion and the unbalanced case. Keep the balanced example, exchange argument for exemptions and final integer rounding. The same proof gives f(G) ≤ D(s−i(G)) − D(s−i(G)−τ(G)) without any isolate constraint.

## Computation

[round2_test.py](round2_test.py) enumerates all labeled graphs through order seven. It marks all subgraphs of complete bipartite cuts, then computes minimum edge and vertex deletion counts separately by trying each first deletion on nonbipartite graphs. This avoids using the join formula or greedy insertion to compute the scores. All graphs passed the last inequality above. At order seven, 229,664 of 2,097,152 graphs met the isolate condition and their largest f was 3. The maxima for orders zero through seven were 0, 0, 0, 0, 1, 1, 2, 3. This computation checks the graph side only.

## Literature and originality

The closest direct source I located was Yarahmadi et al., [The bipartite edge frustration of composite graphs](https://www.sciencedirect.com/science/article/pii/S0166218X10001538/pdf). See Theorems 6–7 for bipartite joins and the paragraph after Corollary 9 for an upper bound on general joins. The latter reduces the problem to joining optimal bipartite remainders. Here one can already get the required upper bound by cutting the clique evenly and aligning its larger side with the smaller bipartition class. The vertex insertion proof above makes the connection even simpler.

Related searches covered complete multipartite MaxCut, joins, odd cycle transversals and both kinds of bipartite frustration. [Fallat and Fan](https://www.sciencedirect.com/science/article/pii/S0024379511007580) discuss the two parameters under the names vertex and edge bipartiteness. [Yarahmadi and Ashrafi](https://www.sciencedirect.com/science/article/pii/S0893965911001911) study extremal vertex frustration. I found no direct statement of the isolate-constrained extremum or its switch interpretation in the material checked. Some searches exposed only abstracts. The search cannot establish originality.
