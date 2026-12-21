# Learning the two-cycle reset rule

For a packet of 4^m cards, deal into four piles and gather in the same
order for 2m rounds. Which orders restore every card? The learner first
tried the 30 subgroups from Phase 3. After finding that none fit, it
generated new predicates and recovered the following two-rule cycle.

| Width m | Learned identity test | First training examples |
| --- | --- | --- |
| Odd | X ∘ X = I | 4 and 64 cards |
| Even | X ∘ C ∘ X ∘ C = I | 16 and 256 cards |

X maps a gather slot to its pile. I is the identity. The selected constant
C is (3, 2, 1, 0). The [earlier derivation](reset-repair.md) used the
inverse map R from pile to slot. Taking inverses of the learned equations
gives the earlier conditions because C is its own inverse.

## Where the information came from

The [learner](../reset_expansion.py) receives the task definition, four
piles, the training widths and access to the deck simulator. There is no
input list of valid orders. The finite repair audit obtains pass/fail
evidence by testing orders. Its verified set is never inserted as a
hypothesis. The learner imports neither the earlier reset experiment
nor its formula, ledger or arithmetic checker.

The designer supplied a fallback grammar after seeing the previous
derivation. This tests synthesis within that grammar. It does not show
that the engine invented permutation composition or chose its own
primitive operations. The [generator](../lakatos/permutation_words.py)
receives only the degree and search settings. It composes the variable
with itself and arbitrary permutation constants, testing equality to
identity up to length five. All 23 nonidentity constants are available
on equal terms. Equivalent predicates over the 24 orders are merged.
The width model searches for a shortest repeating block and requires
two complete occurrences. No particular period is supplied.

The [repair loop](../lakatos/repair.py) expands only on
OUTSIDE_VOCABULARY. It runs a fresh repair at each length that adds
domains, with a separate 12-revision budget per stage.

| Stage | Cumulative distinct domains | Widths 1 and 3 | Widths 2 and 4 |
| --- | ---: | --- | --- |
| Subgroups | 30 | Outside vocabulary | Outside vocabulary |
| Through length 2 | 54 | Exact | Outside vocabulary |
| Through length 3 | 58 | Stopped earlier | Outside vocabulary |
| Through length 4 | 112 | Stopped earlier | Exact |

## Validation

The [independent check](../expansion_acceptance.py) follows every card
by arithmetic. The fitted model is frozen before evaluation.

- **Unseen widths.** All 96 predictions were correct for 1,024, 4,096,
  16,384 and 65,536 cards. Each packet had ten valid and fourteen invalid
  orders. This checks membership, not just the count.
- **Unseen orders.** For each seed from 0 through 19, six orders were
  withheld across all four training widths. The engine refit from the
  other 18 orders only. The shortest matching predicate had a unique
  truth table in every fit. All 480 withheld predictions were correct.
  The trials reuse orders and are not independent samples.
- **Controls.** A length-three cap and removing constants separately
  prevented recovery at width two. Three training widths were insufficient
  to infer a period. Sampled evidence did not trigger expansion. Changing
  the task to three cycles at width one yielded X ∘ X ∘ X = I.

This experiment validates four piles. The [follow-up](radix-transfer.md)
tests a size-dependent expression for the constant on three other pile
counts. Neither experiment produces a proof for every width.

## Replay

Use the [baseline environment](README.md) in the repository root.
Run `python reset_expansion.py` for the search alone. Run
`python expansion_acceptance.py` to recompute and compare the complete
[saved run](expansion.json), including control results and splits.
In the JSON, a null token represents X and a list represents a constant.
The [regression run](expansion-full.txt) includes the replay.
