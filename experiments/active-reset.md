# Which reset experiment distinguishes the competing rules?

The selector chose **nine cards, three piles, four rounds**. It gathered
the piles in order (0, 2, 1) every round. The deck started at (0, 1, 2,
3, 4, 5, 6, 7, 8) and finished at (5, 3, 4, 8, 6, 7, 2, 0, 1).

| Rule for slot i with b piles | Predicted reset | Observation |
| --- | --- | --- |
| b − 1 − i | No | Consistent |
| (3 − i) mod b | Yes | Refuted |

Both rules fit the original four-pile data. The second minimum-cost
order was (2, 1, 0). A single observation suffices to distinguish this
pair. It does not establish that the survivor is uniquely correct among
all possible expressions.

## What the selector knew

The [card adapter](../active_reset.py) trains on four piles and enumerates
integer affine descriptions of the fitted constant, allowing modular wrap.
The coefficient bounds 4 and 12 give pools of two and six expressions.
The previous transfer study already identified a nine-card witness.
The selector receives no witness, lookup table or target simulator output.
This tests the algorithm's independence from those results within a task
and vocabulary chosen by the experiment designer.

The [generic selector](../lakatos/selection.py) takes prediction functions
and an experiment space. It cannot call the observation function through
its interface. After a test is chosen, the adapter runs the simulator,
retains candidates predicting the observed reset bit and plans again.
The final deck is logged but only the binary answer filters candidates.
If no test splits the models, the remaining alternatives are retained
with NO_SPLIT_IN_BOUNDS.

## Minimality

The search includes packets of b^m cards up to 36, for every b ≥ 2 and
m ≥ 1. A test uses one fixed order repeated for 2m rounds. Cost is
lexicographic by cards then rounds. At equal cost, minimize the largest
possible surviving group, then take the earliest order in enumeration.
This criterion does not optimize handling time or total cost over a
sequence of experiments.

At width one all candidates use the same expression without a constant.
Below nine cards the only other configurations are two piles with widths
two and three. At width two both constants agree modulo two. Width three
again omits the constant. At nine cards the two-round, nine-pile case
also omits the constant. Of the six orders in the four-round, three-pile
case, two split the predictions.

The [independent checker](../selection_acceptance.py) enumerates by
packet size, evaluates the words slot by slot, and verifies the observed
deck by position arithmetic. It accounts for 409,116 cheaper order and
configuration combinations, grouping width-one cases by the argument
above. These are eliminated possibilities, not physical simulator runs.
The packet cap cannot hide a cheaper experiment under this objective.

## Adaptive follow-up

With six four-pile-compatible rules, the observed branch was as follows.

| Cards | Gather order | Reset | Candidates remaining |
| ---: | --- | --- | ---: |
| 9 | (0, 2, 1) | No | 4 |
| 9 | (1, 0, 2) | No | 2 |
| 25 | (0, 1, 3, 4, 2) | No | 1 |

The remaining expression was again reversal. For the last pair, 42
orders separated their predictions at 25 cards and no cheaper design
worked. A separate counterfactual check used each of the six hypotheses
as an answer source. Two required two tests and four required three.
Two binary tests can distinguish at most four alternatives. The worst
case therefore attains the minimum depth for this pool. The greedy
selector has no such guarantee for arbitrary pools.

## Reproduce

Use the [baseline environment](README.md) and run `python active_reset.py`
for the two searches. Run `python selection_acceptance.py` to replay the
[saved plans, predictions and observations](active-reset.json). Controls
cover an eight-card cap, identical models, the opposite observed answer,
and cost versus split balance. The [regression run](selection-full.txt)
includes the replay.
