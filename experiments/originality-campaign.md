# Phase 6 research register — 21 December 2026

**Lead result.** Preserving the triangle count in one degree-preserving
switch still allows the four-clique count to change. Fix the exterior
graph H and optimize the attachments to the four terminals. If H is
regular, the maximum possible gain is exactly MaxCut(H).

For example, take H to be a five-cycle. Its best cut has four edges.
Join one color class to terminals 0,1,2 and the other to 0,2,3. Replace
01 and 23 by 02 and 13. Each exterior vertex loses one triangle and
gains one. The four crossing edges each gain a four-clique. The
remaining edge has no net effect. The harder direction rules out a
gain of five even if individual vertices may gain or lose triangles
as long as the total stays fixed.

## Results and evidence

| Research result | Evidence | Priority assessment |
| --- | --- | --- |
| [Clique changes and MaxCut](switch-frontier.md) | General proof, machine-generated two-cut certificate and exhaustive exterior search through six vertices | Main candidate. Includes exact worst failure on irregular exteriors and a hardness reduction |
| [Parity and induced edge profiles](profile-frontier.md) | General coefficient bound with simultaneous witnesses, exhaustive fixed-switch checks through seven vertices | Candidate for the joint optimization. Parity and the divisibility argument alone have weaker claims |
| [Unequal pile depth](card-frontier.md) | All-residue decision algorithm, two exact closed-form regimes, an exceptional family and physical-deal checks | Candidate for optimal depth under fixed rank words. Targeting and full-deck tricks have historical precedents |

The graph work grew from the [composition experiment](triple-composition.md).
The factor (z−1)³ survives at every induced subset size. The MaxCut
result takes a different direction by holding the exterior graph fixed.
The [prior clique bound](clique-provenance.md) follows from a published
recurrence. That recurrence gives local contributions here, leaving a
global optimization over consistent labels shared by incident edges.

### Discovery record

- The assistants formulated the fixed-exterior problem, conjectured the
  cut relationship and developed the extremal constructions. Review
  found a failure in an independent random coloring argument. The
  replacement search used correlated cuts and one degree correction.
- Lakatos synthesized an explicit two-bit color assignment and rational
  correction. Independent local replay covers every mask pair, including
  repeated masks and both signs of reserved vertices. The graph proof
  explains the passage from this table to arbitrary exterior sizes.
- The rounded-square experiment searched a small family suggested by
  the quadratic optimization. The proof and a separate review derived
  the same rounding rule. This was a reconstruction with known target.
- The edge-profile and card proofs were derived by the assistants.
  A separate review corrected an endpoint description in the two-round
  card argument. The computational checks do not constitute a formal
  proof in a foundational proof assistant.

### Literature and limits

The [switch search log](switch-frontier-literature.md) distinguishes
triangle-preserving operations, single-graph extremal bounds and the
new conditional objective. [Alon et al.](https://arxiv.org/abs/1805.06848)
study the number of subsets with a fixed edge count in one graph.
The [complexity of counting parity classes](https://arxiv.org/abs/1410.3375)
also concerns individual graphs. Our profile question constrains the
parity change and maximizes a simultaneous bound on the coefficients
of a difference polynomial over adjacent graphs.

Additional web searches included `"maximum cut" "cliques" "triangle-preserving"`,
`"edge bipartization" "split graph" clique joined bipartite graph`,
`"odd induced subgraphs" "Krawtchouk" hypergraph parity switching` and
`Gergonne "unequal" piles "card trick" target position residue deck`.
The [specialist card log](magic-literature.md) and
[original page comparisons](magic-originals.md) distinguish historic
handling from the present all-residue complexity claim. No search here
can exclude differently worded results, inaccessible sources or
unpublished work. These are research candidates. No external validation
or historical priority is claimed.

### Reproduce from the repository root

| Command | What it tests |
| --- | --- |
| `python -S -m domains.graphs.cut_search` | Synthesize two cuts from switch input and verify 210 local inequalities |
| `python switch_frontier.py` | Check the gap, finite exteriors, higher clique bounds and constructions |
| `python profile_frontier.py` | Direct induced counts, quotient prefix and suffix inequalities, parity tradeoffs |
| `python card_frontier.py` | Compare the exact decision procedure with every reachable endpoint pair |
| `python check_all.py --slow` | Include these experiments in the repository regression suite |

The first four commands need only Python 3.11's standard library.
The combined suite uses the [repository environment](README.md).
