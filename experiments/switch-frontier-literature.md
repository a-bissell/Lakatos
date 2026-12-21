# Switch extremal questions — literature screen, 2026-12-21 UTC

**Provisional result.** I found no direct statement of the sharp signed
change in four-cliques conditional on a signed triangle change with the
exterior graph fixed. In particular I found no identification of its
zero-triangle-change case on a regular exterior with MaxCut. The
switch-to-cut reduction is the most promising candidate for further
priority review. The hardness of MaxCut, the single-edge clique identity,
and the simple subcubic reinsertion argument all have precedents.
This is a limited negative search result. It cannot establish priority.

## Scope

One legal switch replaces a matching on four distinct terminals by
another matching of previously absent edges. The exterior H is the
induced graph off those terminals. A fixed exterior still allows the
terminal-to-exterior incidences to vary across the instances optimized
over. Each individual operation preserves every degree. Requiring a
common degree sequence across instances is a stronger constraint.

The main comparison is between **differences** in subgraph counts at
two adjacent realizations. A global inequality between counts in one
graph cannot generally be subtracted at two endpoints. Preserving the
number of triangles also allows destroyed triangles to be replaced,
unlike preserving their labeled set. Signed and absolute changes,
triangle-free endpoints, arbitrary multi-step switching, and switching
all edges across a cut are different hypotheses.

## Primary sources screened

- [Earlier single-edge review](clique-provenance.md) documents Hoede
  and Li's single-edge recurrence and Fukami and Takahashi's signed
  triangle terms. These explain local counting steps. Use the
  single-edge identity only, given the counterexample to the more
  general expansion recorded there.
- [Cooper, Dyer and Greenhill, Triangle processes on graphs with given
  degree sequence](https://arxiv.org/abs/2301.08499) study a switch
  chain biased toward high triangle counts and another restricted by
  changes of the set of triangles. Their [discussion of disjoint
  complete components](https://arxiv.org/pdf/2301.08499#page=25)
  explicitly counts 2(d−1) triangles destroyed by a switch in that
  example. This is a local extremal precedent in degree coordinates.
  It does not answer the conditional four-clique optimization in the
  passages inspected.
- [Bannink, van der Hofstad and Stegehuis, Switch chain mixing times
  through triangle counts](https://arxiv.org/pdf/1711.06137#page=1)
  use triangles in an analysis of graph sampling. The distribution of
  counts along a chain differs from the attainable joint change in one
  step.
- [Jaume et al., 2-switch: transition and stability on graphs and
  forests](https://arxiv.org/pdf/2004.11164#page=19), Theorem 5.25,
  study stability of the maximum clique size. That parameter differs
  from the number of complete subsets of a prescribed size. The word
  stability there also differs from characterizing near-equality cases.
- [Frohmader, A Kruskal-Katona Type Theorem for Graphs](https://arxiv.org/abs/0710.3960)
  gives bounds between clique counts in one graph. [Keevash, Shadows
  and intersections](https://arxiv.org/pdf/0806.2023#page=2), Theorem
  2, concerns stability for a shadow inequality. Neither result in the
  inspected material provides the second-largest switch change or a
  prescribed difference between two consecutive clique counts.
- [Generating random graphs with prescribed graphlet frequency bounds
  derived from probabilistic networks](https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0328639),
  section 3.1, uses edge swaps and annealing to approximate desired
  graphlet frequencies. [Jerrum and Meeks, The parameterised complexity
  of counting even and odd induced subgraphs](https://arxiv.org/abs/1410.3375)
  study the induced edge-parity statistic as a counting problem.
  Neither inspected passage identifies a sharp parity-versus-moment
  tradeoff under one switch.
- [Alimonti and Kann, Some APX-completeness results for cubic graphs](https://doi.org/10.1016/S0304-3975(98)00158-3),
  *Theoretical Computer Science* 237 (2000), 123–134, section 4.
  The publisher abstract states APX-completeness of MaxCut even for
  cubic graphs. The indexed text of section 4 distinguishes an
  intermediate multigraph reduction from the target simple graphs.
  Use the cubic result for hardness. A value identity suffices for
  exact threshold hardness. Transferring approximation guarantees
  requires checking solution extraction and objective scaling too.
- [Choi et al., Coordination three heals, coordination four is hard](https://arxiv.org/pdf/2610.41277#page=4),
  arXiv preprint, Theorems 7–8. Reinserting a deleted vertex with
  at most three neighbors creates at most one additional monochromatic
  edge when the cheaper color is chosen. They obtain an independent
  odd cycle transversal result under a no-K₄-component condition.
  Independence is an additional restriction. See below for the simpler
  unrestricted argument.

## Related formulation for further searching

Write m = |E(H)|, MC for maximum cut size and f(H) = m − MC(H).
For a set T of vertices, counting every edge meeting T once plus a
maximum cut in H−T gives m − f(H−T). Maximizing over |T| = t is thus
equivalent to minimizing the edge budget needed to make H bipartite
after deleting t vertices. At t = 0 this gives MaxCut. The first t
at which all m edges are credited is the minimum odd cycle transversal
size. These equivalences describe the optimization problem once a
switch reduction has been proved. They do not prove that reduction.

For maximum degree at most three, f(H−v) ≥ f(H)−1 by reinsertion.
If f(H) is positive, remove an endpoint of any uncut edge of an
optimal cut. The restricted cut has at most f(H)−1 uncut edges.
Iterating gives minimum residual frustration max(0, f(H)−t), hence
the value min(m, MC(H)+t). This elementary deduction also covers K₄
since the deleted vertices need not be independent. For any fixed
nonnegative integer t, taking t+1 disjoint copies of a cubic instance
and dividing the value by t+1 with downward rounding recovers the
original MaxCut. This argument assumes disconnected exteriors allowed.

## Search log

General web search and arXiv full-text retrieval were screened by title,
abstract, and relevant passages when accessible. Some primary works
were accessible through indexed extracts only. No exhaustive citation
index, thesis archive or paywalled full-text review was performed.
Complementation connects independent-set changes to clique changes on
the complementary exterior. A dedicated follow-up should search
weighted bipartization, local graph statistics in network sampling,
and joint attainable regions under degree constraints in specialist
indexes. Record any exact matches with their hypotheses.

### Web queries

- `"2-switch" "number of cliques" stability second largest count change`
- `"edge swap" "clique counts" change degree preserving rewiring sensitivity`
- `"switching" "number of independent sets" fixed degree sequence 2-switch`
- `"2-switch" stability graphs clique number subgraph counts`
- `"switch chain" triangles change in number degree sequence common neighbors`
- `"edge swap" sensitivities differential privacy triangle count degree preserving`
- `"degree preserving" "motif" edge swaps induced subgraph count changes graphlets`
- `"second maximum" number of cliques Kruskal Katona stability clique count graphs`
- `"induced subgraphs" counts "2-switch" degree sequence graphlets`
- `site:arxiv.org "triangle process" given degree sequence switch`
- `graphlet counting dynamic edge changes four vertex graphlets induced subgraphs ORCA`
- `site:arxiv.org stability Kruskal Katona clique count stability near extremal Lovasz`
- `"triangle count" "switch" "degree sequence" extremal graphs locally maximal clustering Fukami`
- `"cliques" "switch chain" triangle preserving degree sequence K4 counts`
- `"triangle-preserving" "edge swaps" cliques graphlets motifs fixed triangles`
- `"degree sequence" "preserving the number of triangles" switch cliques triangle count`
- `"induced" "odd number of edges" graph four vertices Krawtchouk Fourier Seidel switching`
- `"clique counts" "triangle counts" joint inequalities extremal cliques fixed triangles Kruskal Katona`
- `site:arxiv.org "preserving the number of triangles" switch Martin Dyer`
- `site:arxiv.org "triangle-preserving" switching degree sequence fixed triangles random graph 3K`
- `site:arxiv.org graph "odd number of edges" induced k-vertex even subgraph counts parity`
- `site:arxiv.org clique vectors Kruskal Katona number of cliques graph Frohmader`
- `"preserving the number of triangles" "Dyer" graph degree sequence arxiv fixed`
- `"fixed number of triangles" degree sequence switching random clustered graph sampling arxiv`
- `"clustering" preserving triangles "rewiring" degree sequence Orsini 2.5k triangle clustering arxiv`
- `"change statistics" "edge swap" "cliques" ERGM fixed degree triangle`
- `"graph sensitivities" triangle count "edge rewiring" clique counting switch`
- `"triangle-preserving" "2-switch" graph sampling clique counts higher order`
- `"4-cliques" "double-edge swaps" triangles motifs network rewiring preserving clustering`
- `"graphlets" "triangle" "edge swaps" graphlet preserving rewiring exact degree sequence`
- `"maximum cut" cubic graphs NP hard simple cubic graphs Alimonti Kann Berman exact maximum cut`
- `"maxcut" triangle-preserving "4-cliques" degree preserving switch`
- `"maximum cut" "cliques" "2-switch" graphs triangle changes switch network`
- `"max cut" deleting k vertices maximize remaining cut incident edges odd cycle transversal partial bipartization`
- `"maximum cut" "triangle count" degree preserving rewiring switching clique number graph`
- `simple cubic MaxCut hardness "Max-Cut" APX complete cubic graphs theorem 4 Alimonti Kann DOI`
- `"Some APX-completeness results for cubic graphs" doi 237 Alimonti`
- `"mixed" "bipartization" vertex edge deletion graph parameterized odd cycle transversal`
- `"mixed" "odd cycle transversal" vertices edges graph bipartite deletion budget`
- `"bipartite" "k vertices and" "edges" mixed graph deletion bipartization`
- `"MaxCut" "4-cliques" maximum change "switch" common neighbors degree preserving`
- `"edge bipartization" "cubic graphs" vertex bipartization equal transversal`
- `"odd cycle transversal" "cubic" "max cut" equal subcubic graphs decycling`
- `"subcubic" "bipartization" edge vertex odd cycle transversal equals MaxCut`
- `subcubic graphs vertex frustration index equals frustration number bipartite edge vertex deletion degree 3 theorem`

### arXiv full-text queries

- `"degree sequence" AND "triangle counts" AND "switch" AND "cliques"`
- `"switch" AND "clique counts" AND "triangle counts"`
- `"2-switch" AND "number of triangles"`
- `"maximum change" AND "cliques" AND "edge swap"`
