# Phase 5 protocol 01 — Sharp changes under a single move

Written before running the campaign. For each measurement Q, ask for
the maximum absolute change over the entire legal domain at size N.
Both an upper bound and an attaining witness are required. A zero
maximum is an invariant. Never treat a missing oracle match as novelty.

| Setting | Cards | Graphs |
| --- | --- | --- |
| Move | Deal three piles, gather in any order | One legal two-edge switch |
| State | Unordered pair of distinct zero-based positions | Simple undirected labeled graph |
| Initial sizes | 9, 27 | 4, 5 |
| Repair size | 81 | 6 |
| Locked validation size | 243 | 7 |
| Free choices | Every pair and every gather | Every graph with a fixed directed switch, equivalent by relabeling |

Card measurements, in order: count of matching ternary columns, parity
of that count, position gap, squared gap, circular gap, lesser position,
greater position, position sum, position product, sum of squares, bitwise
XOR and greatest common divisor. Evaluate symmetric measurements after
sorting the two positions.

Graph measurements, in order: edges, wedges, triangles, independent
triples, connected indicator, components, four-cycles (chords allowed),
four-cliques, induced four-cycles, independent four-sets, induced
four-vertex paths and induced diamonds (five edges on four vertices).
Fix removed edges 01 and 23 and inserted edges 02 and 13. All quantities
are invariant under vertex relabeling. Enumerate every assignment of
the other edge bits, including edges outside the four endpoints.

## Common budget and decision rule

- 12 candidates, 4 size points, at most 250,000 legal moves per size,
  3 million logical measurement comparisons per domain, 180 seconds
  per domain checked between size batches. Share a traversal within a
  batch. Count each legal move once per measurement. Record elapsed
  time and per-survivor cost. No random sampling or early success.
- Use the shared exact rational fitter on 1, N and N². Start with the
  line through the first two maxima. On a mismatch at the third point,
  permit one quadratic refit on the first three. Freeze all models
  before accessing validation. Record every mismatch. No final refit.
- Use the existing refuter to grade the frozen claims. Report known
  controls, formula failures, repairs, raw survivors and duplicate
  observed profiles separately. Equal maxima alone do not prove that
  measurements are equivalent.
- Review existing library coverage and retain examples where the
  known signature (agreement set or labeled degrees) stays the same
  but changes differ. Independently check at least one nonzero survivor
  per domain with a different calculation and seek a general derivation.
  Keep review separate from the primary budget. Report bounded evidence,
  not a literature priority claim. Do not extend the grid to rescue fits.
