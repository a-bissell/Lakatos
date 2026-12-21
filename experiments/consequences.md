# Which quantities follow from pair agreement?

The oracle now checks all labeled pair agreement sets for each ordered
pair or triple. Two choices with the same sets must give the same quantity.
Rotating all the sets one digit must produce the claimed change in that
quantity. This tests behavior without looking at the candidate name.

On the 27-card reference packet, 17,550 ordered triples formed 103 classes.
The engine suppressed both the pair law and its three-card consequence.
Dropping the power-size hypothesis still produced counterexamples at
9 cards, 2 piles and 1 round for both claims. Partial evidence yielded
ABSTAIN. An incorrect transport or changing just the final triple prevented
recognition. An exact match covers the reference packet only. A quantity
could behave differently at another size.

## Separate blind searches

The weighted search used weights 1 through the digit width, both as a
single sum and as a tuple of sums starting at each cyclic offset.
The modular search took sums and successive cyclic differences modulo
2, 3 and 5. Both operated on single-card digits and the existing pair
relations with the original lenses, pilots and engine budgets.

| Search | Claims | Failed | Duplicate | Implied | Kept | Engine cases | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 205 | 201 | 1 | 2 | 1 | 2,518,052 | 9.55 |
| Weighted | 330 | 325 | 2 | 2 | 1 | 2,518,052 | 9.60 |
| Modular | 580 | 570 | 6 | 3 | 1 | 2,518,052 | 9.51 |

No constants were removed. All three runs retained the same pair law.
The [pilot checks](consequences.txt) revisited every new passing claim
before duplicate and implication filtering. One weighted profile and six
modular quantities passed all 10,932 cases each across (cards, piles, rounds)
of (16, 2, 2), (27, 3, 1) and (16, 4, 1). The oracle matched each at all
three sizes. A shift of the equality vector shifts the weighted profile
and cyclic differences, and leaves the sum modulo any fixed divisor
unchanged. None supplies independent evidence of a new law.

## Reproduce

Use the [baseline environment](README.md) and run
`python consequence_acceptance.py` for controls and filtered claims.
For the [engine runs](consequences-engine.txt), call the following from
the repository root. Timings are single observations during regression testing.

```python
import invariants as inv
for options in ({}, dict(weighted=True), dict(modular=True),
                dict(triples=True, blind=False)):
    report, pilot, kept = inv.search(**options)
    print(pilot, report["cases"], report["rows"])
```
