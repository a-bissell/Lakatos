# Phase 6 protocol — Generalizing clique disruption

Freeze the search design before measuring training graphs or running
validation. The experiment designer has seen the Phase 5 derivation.
The learning code must receive no target formula, fitted coefficients,
prior ledgers, synthetic target values or holdout outcomes.

## Training

- Recount cliques directly on the Phase 5 legal graph move stream,
  using only N = 4, 5, 6, 7 and k = 3, 4, 5 where k ≤ N.
  Fit the largest absolute change in clique count. Save extremal examples.
- Fit the first column with the existing exact polynomial fitter.
  For later columns search integer linear combinations of earlier cells
  from the same or preceding two rows and same or preceding two columns.
  Use available predictors on every fitted cell, with zero for k > N.
  Allow a constant and coefficients from −2 through 2. Report shortest
  exact relations, including ties.
- Independently enumerate binary expressions of depth at most two.
  Leaves are N, k and integers from 0 through the largest training N.
  Operators include arithmetic, powers, min, max, binomial coefficients
  and falling factorials. Rank by operator count. Report all shortest
  exact forms after merging syntactic duplicates. Keep arithmetic-only
  results separate. A binomial operator is a supplied primitive.
- Freeze the learned models and training witnesses on disk before
  evaluating any new sizes. No subsequent fitting on validation data.

## Validation

- N = 8, k = 3 through 8. Exhaust every assignment of the free edge
  bits for a fixed directed switch. Use a separate implementation.
  Relabeling covers all directed switches for these symmetric counts.
- N = 9 through 14, k = 3 through N. Test 256 reproducible random
  graphs per size across multiple densities, plus graphs obtained by
  duplicating vertices in the training witnesses. Count cliques in the
  actual before and after graphs. Report lower-bound attainment and
  upper-bound violations separately. These checks are sampled.
- Compare predictions to the previous derivation only after freezing.
  Keep failures and ambiguous fits visible. A matching conjecture does
  not constitute an automated proof or an external novelty claim.
