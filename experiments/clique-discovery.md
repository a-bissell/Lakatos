# Can Lakatos learn the general clique bound?

**Yes, within the supplied search grammar.** Let D(N,k) be the largest
absolute change in the number of k-vertex cliques after a single legal
two-edge switch on an N-vertex labeled simple graph. For N ≥ 4 and
3 ≤ k ≤ N the engine recovered

    D(N,k) = choose(N − 4, k − 2).

Here choose(a,b) is zero for b > a. The learner also found a second
description using only addition on neighboring measurements.

    D(N,3) = N − 4
    D(N,k) = D(N−1,k) + D(N−1,k−1)    for N > 4 and k > 3

The initial row at N = 4 consists of zeros. Cells beyond the diagonal
are zero because a clique cannot contain more vertices than the graph.

## What was and was not supplied

The [protocol](clique-plan.md) specified the task, search operations,
training grid, and held-out tests. The designer knew the earlier result.
The learner received no target expression, offsets, prior maxima or
validation labels. It used the Phase 5 move stream and counted complete
vertex subsets in each graph before and after every move. The target
formula appears in the separate [post-fit review](../clique_review.py).

Training covered 133,188 switch representatives and eleven observations.
Here each cell is an observed maximum, not a fitted value.

| Vertices | Triangles | Four-cliques | Five-cliques |
| ---: | ---: | ---: | ---: |
| 4 | 0 | 0 | Outside grid |
| 5 | 1 | 0 | 0 |
| 6 | 2 | 1 | 0 |
| 7 | 3 | 3 | 1 |

The [search](../lakatos/sequence_search.py) found five exact local
recurrences, one with the fewest nonzero coefficients. It fitted the
triangle boundary separately using the shared exact rational fitter.
The recurrence search did not use binomial coefficients.

No depth-two closed form fit in the arithmetic-only search. Adding
binomial coefficients and falling factorials produced one shortest
expression after syntactic deduplication. The engine chose the operator,
arguments and offsets. It did not invent the binomial operation. Uniqueness
applies only to the specified search, not to every possible formula.

## New graphs and unseen clique sizes

The [training ledger](clique-model.json) was frozen before validation.
Neither model was refitted. All results below are on larger graphs than
those used for training. Clique sizes of six or more were also unseen.

### Eight vertices — exhaustive

Fix the deleted edges 01 and 23 and inserted edges 02 and 13. Every
legal directed switch is equivalent to this labeling. The other 24
edge bits give 16,777,216 assignments. The independent checker encoded
one assignment per bit, counted all clique indicators in parallel and
extracted the extrema without using the predicted bound. Direct scalar
enumeration checked the same algorithm's extrema and multiplicities on
four through six vertices.

| Clique size | Predicted | Observed | Assignments attaining it |
| ---: | ---: | ---: | ---: |
| 3 | 4 | 4 | 8,192 |
| 4 | 6 | 6 | 400 |
| 5 | 4 | 4 | 1,936 |
| 6 | 1 | 1 | 3,600 |
| 7 | 0 | 0 | 16,777,216 |
| 8 | 0 | 0 | 16,777,216 |

This earned ROBUST_CONJECTURE on the exhaustive grid. In particular,
the six-clique test includes actual changes, so the new-clique-size
evidence does not depend only on zero predictions.

### Nine to fourteen vertices — sampled

At each size the checker used 256 pseudorandom assignments across eight
edge probabilities, seeded by 6000 + N, and 16 distinct extensions of
training witnesses. It duplicated nonterminal vertices with or without
joining each duplicate to its original. It grew cliques recursively in
increasing vertex order, independently of the training counter.

All 57 size pairs attained the forecast and none exceeded it. Of the
45 positive forecasts, random draws alone attained four. The extensions
attained all 45. For example, at N = 14 and k = 7 the forecast was 252.
The best random graph changed by 55 and a constructed graph changed by 252.

The witnesses establish attainability. Sampling cannot exclude larger
changes on other graphs. This grid earned ROBUST_SAMPLED.

## Review and replay

The [post-fit comparison](../clique_review.py) checked the two predictions
against the [earlier derivation](campaign-arguments.md) on 4,850 cells
through N = 100. This compares expressions only. It does not test graphs
of that size. It also recounted all 120 saved validation witnesses by
testing each vertex subset for completeness. The subsequent
[certificate experiment](../PROOF_clique.md) checks the general argument's
algebra and both constructions. No external priority claim is made.

Run from the repository root in the [baseline environment](README.md).

| Command | Output |
| --- | --- |
| `python clique_discovery.py` | Recompute and compare the [frozen training run](clique-model.json) |
| `python clique_validation.py` | Replay the [held-out data and witnesses](clique-validation.json) and [scope verdicts](clique-checks.txt) |
| `python clique_review.py` | Compare to the prior result and independently recount witnesses |
| `python check_all.py --slow` | [Combined regression suite](clique-full.txt), including discovery and validation |
