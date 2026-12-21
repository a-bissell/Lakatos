# Can a four-pile reset rule transfer to other pile counts?

Yes, within the integer affine grammar tested here. Training used four
piles only. The model classified all 5,076 held-out gather orders and
widths correctly. The 2,538 even-width cases directly exercise the
transferred constant.

## Training and assumptions

The task is to restore a packet of b^m cards after 2m rounds using the
same gather order X each time. The [four-pile learner](../reset_expansion.py)
queries the simulator at widths 1 through 4. It finds a repeating block
of two identity tests. At odd widths it tests X composed with itself.
At even widths it tests X composed with C, then repeats that composition.
In training, C is the literal permutation (3, 2, 1, 0).

The [transfer step](../lakatos/affine_permutations.py) searches expressions
of the form f(i,b) = a·i + c·b + d with integer coefficients from −4 to 4.
Here i is a zero-based slot and b is the alphabet size. This search family
and the requirement that f permute every alphabet of size b ≥ 2 were
supplied by the experiment designer.

Two expressions fit the four-pile entries. The fixed expression 3 − i
cannot permute every alphabet. The other, **b − 1 − i**, passes the
general permutation check. That check uses no target data. A permutation
forming an arithmetic progression must have unit absolute step and sum
to b(b − 1)/2. Comparing coefficients for all b enforces both conditions.
The transfer step declines constants without a unique qualifying fit.

The resulting model is frozen before generating target permutations.
Instantiation substitutes b into the same coefficients each time.
There is no target fitting, subgroup search or retraining.

## Results

Every possible order was tested at each width from 1 through 6.

| Piles | Orders per width | Restoring per width | Correct predictions | Even-width correct | Largest packet |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 6 | 4 | 36/36 | 18/18 | 729 |
| 5 | 120 | 26 | 720/720 | 360/360 | 15,625 |
| 6 | 720 | 76 | 4,320/4,320 | 2,160/2,160 | 46,656 |

The independent checker constructs the position map for one round
and walks every cycle. All cycle lengths must divide 2m for a reset.
It visited 42,660,072 positions across the held-out cases. The original
deck simulator also checked every order at widths 1 through 3.
The four-pile control contributes another 144 predictions outside the table.

## Why the grammar matters

Allowing modular arithmetic gives an alternative universal permutation,
(3 − i) mod b, that is indistinguishable on four piles. This control
made 6, 126 and 384 errors on three, five and six piles respectively,
all at even widths. For example, on nine cards the order (0, 2, 1)
leaves card 5 on top after four rounds. The modular control predicts a
reset, while the transferred model correctly rejects it.

The held-out tests distinguish these two representations. The four-pile
data alone cannot select among all possible grammars. The general
permutation check establishes that the learned index map is well formed.
The reset results remain bounded empirical evidence.

## Reproduction

Use the [baseline environment](README.md) from the repository root.
Run `python radix_transfer.py` to see the source fits and frozen model.
Run `python transfer_acceptance.py` to recompute the
[saved results](radix-transfer.json) and compare them with the ledger.
The [full regression run](transfer-full.txt) includes this replay.
