# Does the Lean theorem describe the physical game?

**Verdict.** I found no mismatch with the rules in [Section 1](../PROOF_information.md).
The most significant gap in the earlier audit was how to interpret
`Physical`. It defined winning recursively on sets of pairs. Its equivalence
to choosing a single history-dependent strategy before the hidden start
was explained in prose. [Policy.lean](../formal/Policy.lean) now proves
that equivalence in both directions for arbitrary beliefs and horizons.
The original theorem and certificate are unchanged.

## Specification to read first

Read `Policy`, `play`, `disclosed`, `hidden` and `intended` in that order.
The independent formulation uses a tree of depth t. At each node the
performer receives two ordered pile labels, chooses one bijection of
the three piles to ranks, and selects a continuation. A different subtree
can be used after every history. The evaluator sees the positions. The
decision function receives only the reports.

* Full information means **for every start there exists a tree**.
* Reports alone means **there exists one tree for every start**.

Both range over every ordered pair of distinct zero-based positions in
the deck. Each play starts at one fixed pair. Success means exactly
(0, N/2) after the prescribed number of gathers. The resulting theorem
sets q = 3^k − 1 directly, N = 3q, and states success at 2k+1 and 3k+1
respectively, plus failure at every shorter horizon in each regime.
It also states 3^k < N ≤ 3^(k+1) and the exact difference k. This avoids
relying on the reader's interpretation of the auxiliary parameter m,
the `Minimum` predicate or truncated natural subtraction.

## Attempts to falsify the interpretation

| Potential loophole | Check |
|---|---|
| The adversary switches starts or the performer learns a hidden position. | `replay` constructs one tree from a winning belief and proves success on each original pair. Conversely, a successful tree supplies a single action and subtree for the whole report fiber. This includes empty fibers. |
| The two cards are gathered independently. | Both calls to `land` use the same action. `legal_iff_order` supplies a full permutation even for coincident reports. The bridge uses this lemma in both directions. |
| The deal reverses the wrong axis or loses a card. | Count later cards in x's pile as ⌊(N−1−x)/3⌋. Add the number of cards in earlier gathered piles. `land_eq` equates this formula with `deal`. `inDeck` and `noCollision` prove bounds and injectivity for every pile size and common action. |
| A history sees the next report early or can stop after reaching the target. | The tree has exactly t levels. Its branch is chosen from the current residues before moving either card. Only a leaf returns the final pair. |
| Reflection changes the targets or leaks information. | The explicit evaluator uses physical coordinates throughout. The original `transfer` proves the reflection equivalence in both directions, with identity at zero remaining rounds. |
| A finite check is mistaken for induction. | [`Penalty.cover`](../formal/Sound.lean) extends a fitting node for arbitrary input length. `upper` rules out all-twos high words using the actual deck bounds and uses distinctness when the low reports agree. |
| A missing route, an aliased tree index or extra packed digits bypass verification. | The checker interprets these as data. It checks the actual child reached and requires a valid source and gather for every required child state. Soundness uses that same lookup. Canonical serialization and completeness of the search are unnecessary. |

## Controls and reproduction

Run `lake build` in [formal](../formal/) with the pinned Lean toolchain.
An isolated build from source rechecked the certificate in 197 seconds
on this machine. All 17 jobs passed with the new checks included.
The new audit targets are included by default. To see the dependencies,
run `lake env lean Policy.lean`. The allowed basis is `propext`,
`Classical.choice` and `Quot.sound`. Removing choice from a scratch copy
of the whitelist caused the expected rejection at `physicalDepths`.

* `boundary` proves the k = 2 extension false. Physical start (0,15) on
  24 cards fails in five rounds even with disclosure. A separate direct
  backward enumeration using the deck simulator found exactly (0,15),
  (1,16) and (2,17) missing after five rounds.
* Kernel tests in Policy.lean check a valid node and edge, then remove the
  equal-report witnesses or all source states respectively. Both corrupted
  cases fail the corresponding check.
* From the repository root, `python formal/generate.py --check` reproduced
  the certificate. `python information_family_check.py` independently
  recovered depths (7,10) and (9,13) and replayed report policies over all
  6,006 and 57,360 starts respectively. An additional comparison of
  `land` with deck_sim's list operations for pile sizes 1 through 240,
  all six orders and every position passed 520,560 checks.

## Limits

The new theorem reuses the original numerical proof through a separately
proved semantic equivalence. It is not a second derivation of the depths.
The correspondence of the physical instructions to the count of later
cards is still a modeling judgment. The Python simulator is a cross-check,
outside the trusted proof. The theorem concerns deterministic exact-time
play under the stated observations. It does not establish a general upper
bound over all games, an efficient strategy extractor, or priority.
