# Phase 5 — How much can one legal move change?

**Two sharp bounds need more information than the existing invariant
signatures supply.** In a three-pile round the greatest change in circular
separation is one pile length. A two-edge switch on N graph vertices
changes at most N−4 triangles or (N−4)(N−5)/2 four-cliques. Each bound
is attainable. The [mathematical review](campaign-arguments.md) derives
them from the moves, gives examples where the known signatures alone
allow larger changes and extends the graph result to arbitrary clique size.

The conclusions concern the current repository. No external literature
priority search or proof-kernel promotion was performed. The engine
fitted formulas within a supplied vocabulary. The subsequent derivations
and generalizations were written separately.

## Controlled comparison

The [protocol](campaign-plan.md) fixed two training sizes, one repair
size and one final validation size. The input to the shared exact fitter
was the maximum absolute change for each measurement. A failed line
at the third point earned one quadratic refit. The shared refuter
graded the frozen model on the larger fourth size. Both streams were
exhaustive at each tested size, using symmetry for graphs.

| Metric | Cards | Graphs |
| --- | ---: | ---: |
| Training sizes | 9, 27 | 4, 5 |
| Repair size | 81 | 6 |
| Validation size | 243 | 7 |
| Generated / rejected before fitting | 12 / 0 | 12 / 0 |
| Initial lines refuted at repair size | 4 | 8 |
| Repairs attempted / survived validation | 4 / 3 | 8 / 2 |
| Frozen claims refuted | 1 | 6 |
| ROBUST_CONJECTURE | 11 | 6 |
| ROBUST_SAMPLED / THEOREM | 0 / 0 | 0 / 0 |
| Known invariant controls among survivors | 2 | 2 |
| Nonzero survivors / distinct nonzero profiles | 9 / 6 | 4 / 2 |
| Legal moves or labeled representatives | 198,180 | 133,188 |
| Measurement comparisons | 2,378,160 | 1,598,256 |
| Comparisons per raw survivor | 216,196 | 266,376 |
| Initial elapsed seconds | 0.397 | 2.685 |
| Seconds per raw survivor | 0.036 | 0.448 |

The [initial timings](campaign-run.txt) exclude independent review.
These are single observations with shared traversals, not benchmarks.
A graph representative costs more to measure than a card pair. The
distinct profile counts collapse equal sequences of four maxima within
each domain. They do not count independent theorems.

## Card results

Every unordered pair and all six pile orders were tested. Positions
start at zero. The cards use powers of three in the primary campaign.

| Measurement | Maximum absolute change | At 243 cards |
| --- | --- | ---: |
| Agreement count and its parity | 0 | 0 |
| Ordinary gap, lesser position, greater position, GCD | N−2 | 241 |
| Squared gap | N(N−2) | 58,563 |
| Circular gap | N/3 | 81 |
| Sum | 2N−6 | 480 |
| Product | (N−1)(N−2) | 58,322 |
| Sum of squares | 2N²−6N−4 | 116,636 |
| Bitwise XOR | Refuted, predicted 792 | 254 |

The [card ledger](campaign-cards.json) includes the maximizing positions
and gather order at every size. The XOR fit already predicts more than
the maximum possible eight-bit XOR at the last size. No revised model
was fitted there.

## Graph results

The switch removes 01 and 23 and adds 02 and 13. Every directed switch
can be relabeled this way. All twelve measurements ignore vertex labels,
so 131,072 assignments of the free bits cover the seven-vertex test.
The [graph ledger](campaign-graphs.json) encodes each graph as a bit
mask over lexicographically ordered unordered pairs, lowest bit first.

| Measurement | Frozen prediction at 7 | Observed | Result |
| --- | ---: | ---: | --- |
| Edges and wedges | 0 | 0 | Known degree consequences |
| Triangles and independent triples | 3 | 3 | N−4 |
| Four-cliques and independent four-sets | 3 | 3 | (N−4)(N−5)/2 |
| Connected indicator and number of components | 0 | 1 | Refuted |
| Four-cycles with chords allowed and induced four-vertex paths | 12 | 10 | Refuted |
| Induced four-cycles | 12 | 11 | Refuted |
| Induced diamonds | 9 | 7 | Refuted |

The four-clique prediction started from two zero maxima. Six vertices
produced a change of one and triggered repair. The revised model then
predicted three on seven vertices. With just one validation point,
the structural argument matters more than another successful fit.

## Recognition and review

The [independent review](campaign-review.txt) ran the card oracle on
both controls at every grid size. The graph oracle recognized edges
and wedges on its original four-to-six-vertex domain. Their preservation
at seven also follows directly from the unchanged labeled degrees.
The current oracles recognize invariants, not sharp nonzero change
bounds. These additional fits are outside their question schemas.

The previous card result on [circular digit distances](restricted.md)
concerned a sum over digits under restricted gathers. Here the distance
is between whole positions on a circle under arbitrary three-pile gathers.
The [pair theorem](../PROOF_conservation.md) describes only matching
columns. The [graph library](graphs.md) recognizes degree consequences
and already knows that triangle count can change. A counterexample
to invariance gives no sharp upper bound on that change.

Independent position arithmetic checked 427,518 card cases including
non-power pile lengths. A separate subgraph recount checked all four
graph survivors with nonzero changes and found equal-degree witnesses
with different changes for each. The two four-set witnesses first
appeared during review at seven vertices. The original development
ledgers correctly show no separation for those two at smaller sizes.

## Replay

From the repository root in the [baseline environment](README.md), run
`python campaign.py` to compare both domains with the saved ledgers, then
`python campaign_review.py` for independent checks. The [full regression
suite](campaign-full.txt) includes both under `python check_all.py --slow`.
The [move streams](../campaign_moves.py) and [fitting loop](../campaign.py)
are separate so measurement code does not receive fitted formulas.
