# Which gather orders preserve a quantity?

On 16 cards with four piles the unrestricted control returned 28 quantities.
All matched known pair consequences. Restricting the orders produced
additional invariants, including a single-card result found with the
original vocabulary. These are findings within this repository. We have
not checked priority in the mathematical literature.

## Search design

For each family, test the same 521 nonconstant quantities for their first
universal return in one through four rounds. The pool contains 380 earlier
quantities, 140 applications of ordinary and circular digit distances,
and one explicitly designed three-card orientation score. The latter
was supplied to test parity, not independently synthesized by the engine.

| Allowed orders | Returns | Require restriction at that period | Distinct partitions before deck reset |
| --- | ---: | ---: | ---: |
| All 24 | 28 | 0 | 0 |
| Four cyclic shifts | 99 | 71 | 19 |
| Identity or reverse | 170 | 142 | 28 |
| Twelve even permutations | 29 | 1 | 1 |
| Identity every round | 521 | 493 | 31 |
| Alternate identity and reverse | 521 | 493 | 28 |

The first four rows allow independent choices every round. Alternation
must work from both starting phases. The last two schedules restore the
entire deck after four rounds. The final column excludes those automatic
returns and groups the remaining restriction-dependent claims by arity,
period and partition of the pilot states. Counts can overlap across rows.
Distinct partitions need not be independent laws.

The oracle tests only the stronger unrestricted theorem at the same
period and reference size. A restricted hit never becomes a universal
oracle rule. The separate unrestricted control establishes when the
restriction matters. A missing oracle match alone cannot establish that.

## Four boundaries

Number positions and piles from zero. On b^m cards, each round complements
the higher base-b digits and moves the low digit to the top digit using
the pile's rank in the gather order. This explains the following results.

| Quantity | Preserving orders among the 24 at four piles |
| --- | --- |
| Parity of the number of binary ones in a position | 4, preserving {0,3} and {1,2} separately |
| Sum of absolute digit gaps between two positions | 2, identity and reverse |
| Sum of circular digit distances between two positions | 8, rotations and reflections |
| Signed orientation sum for three labeled positions | 12, the even permutations |

**Binary parity.** Each base-four digit occupies two bits. Complementing
both preserves their combined parity. The pile rank must preserve the
low digit's bit parity, so it may independently swap 0 with 3 or 1 with 2.
The arithmetic check covered every position and order at 16, 64 and
256 cards. The unrestricted pair theorem cannot explain a nonconstant
quantity of one position.

**Distances.** For digits x and y let g = |x − y|. The two scores sum
g and min(g, b − g), respectively. Complementing both digits preserves
both distances. The rank permutation must preserve distances on the
line or circle, respectively. A violation can be isolated in the low
digit with every higher digit equal.

**Orientation.** A column with a repeated digit contributes zero.
Otherwise append the missing fourth symbol to the three labeled digits
and contribute +1 for an even permutation or −1 for an odd one.
Complementation in base four is two swaps. An even rank permutation
therefore preserves the score. An odd one flips the low column's sign.

For a common counterexample, gather in order (0, 1, 3, 2) on 16 cards.
Positions (0, 2) change ordinary distance from 2 to 3 and circular
distance from 2 to 1. Positions (0, 1, 2) change orientation from +1
to −1. These failures preserve pair equality patterns up to rotation.

## Reproduction

Use the [baseline environment](README.md) from the repository root.

- `python restricted.py` writes the [search results](restricted.txt) to
  standard output, including all preserving orders for the four scores.
- `python restricted_acceptance.py` runs [independent checks](restricted-checks.txt).
  It replays the simulator, uses a separate arithmetic position formula,
  and checks orientation by the sign of the product of pair differences.
  The two distance scores and orientation passed 3,174,260 allowed
  state/order cases in total. Tests include 64 cards and, for distances,
  125 cards with five piles. These are bounded checks with accompanying
  mathematical arguments. No proof-kernel promotion was performed.
