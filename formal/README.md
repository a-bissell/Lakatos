# Unbounded information penalty in Lean 4

The Lean project and its Python generator are available under the
[MIT License](LICENSE-MIT.txt). Copyright © 2026 Alexander Bissell.

From this directory, with Elan on PATH, run

```powershell
lake build
lake env lean Information.lean
lake env lean Count.lean
lake env lean Audit.lean
```

The first command builds all proofs, including the axiom audit. The remaining commands recheck the theorem files and dependency audit. The pinned toolchain is Lean 4.37.1.
Only Lean's bundled libraries are required. Allow several minutes for a cold
build. Most of the time goes into checking the certificate. Lake caches it
for subsequent builds.

## What to inspect

### Version 3

Start with [`Penalty.Targets.versionThree`](Count.lean). Its only hypothesis
is k ≥ 3. It includes the exact curve at (0,N/2), the count of eligible
targets and the two claims of the delayed-disclosure corollary. The last
claim is conditional on winning at delay zero in 2k+1 gathers. The lower
bound holds for every successful horizon without any existence hypothesis.

[Corollary.lean](Corollary.lean) proves the general `Game.delayBound`
by shifting the disclosure clock to max(r,k). The lemma `toPhysical`
restricts a permutation to its two reported ranks. This lets
`disclosureLower` use the existing reports-only obstruction in the
general game specialized to three piles. The examples on 78 cards
are separate Python computations. The audit checks 24 results.

### Version 2

Start with [`Penalty.Targets.versionTwo`](Count.lean). Given any natural
k ≥ 3, this theorem supplies the required family parameter m, the exact
minimum at every disclosure time, both lower bounds on the eligible
targets and the exact number of those targets. It also gives the integer
identity for the fraction in the paper. No real limit library is needed.

* [Disclosure.lean](Disclosure.lean) uses the original physical game.
  At disclosure each current pair can have its own continuation. Before
  disclosure a single gather must work for a whole report fiber.
  `disclosureCurve` proves the exact formula even if play ends before r.
* [General.lean](General.lean) models arbitrary equal piles by bijections
  of the labels. `Game.D 0` is immediate disclosure and `Game.reports t`
  postpones disclosure until all t gathers are over. `Game.saturation`
  uses the localization threshold bq ≤ b^(k+1) and equality R = F+k.
  The independent counting argument for H is in the paper.
* [Targets.lean](Targets.lean) parameterizes the physical and positive
  games by the ordered target. `Far` requires the residue of P(B−A)
  to lie in [P+2, N−P−2]. `lowerBounds` applies to all winning horizons,
  without assuming an optimum exists.
* [Count.lean](Count.lean) supplies a bijection. In each row A, interleave
  the three lifts of the residues P+3, P+6, …, 2P−6. `Exactly` requires
  both inverse identities and the domain bounds. The count is for this
  sufficient condition. Attainment at every eligible target does not
  follow from the count.

### Original family and model

For the [adversarial model audit](../experiments/lean-audit.md), read
[`Replay.intended`](Policy.lean). It restates both sharp horizons using
explicit report trees and deterministic play from fixed starts. The same
file proves that k = 2 fails and tests two corrupted certificate cases.

Start with [Information.lean](Information.lean). All names below live in
the `Penalty` namespace.

* `sharpFamily` states the result for every k ≥ 3 in a single theorem.
  It gives a deck of size 3(3^k − 1) and proves R − F = k = ⌈log₃ N⌉ − 1.
* `physicalDepths` takes natural numbers k ≥ 3 and m with 3^k = 2m + 1.
  The deck has 6m cards. The ordered zero-based target is (0, 3m).
  The minimum full-information depth is 2k + 1 and the minimum report-only
  depth is 3k + 1. The least n such that 6m ≤ 3^n is k + 1, giving the
  ceiling-log identity without real logarithms.
* `family` proves a suitable m exists for every such k and supplies the
  minima in positive-row coordinates. `fullEq` and `reportEq` identify
  these predicates with the physical ones.
* `physicalUnbounded` quantifies over every natural bound and produces a
  deck and two minimum depths whose difference exceeds that bound. There
  is no hypothesis about strategies, finite search, or certificates.

[Physical.lean](Physical.lean) defines a deal with row reversal. A belief
is a predicate on ordered pairs. At each step the performer sees both
pile labels before choosing ranks. The same choice must work for every
pair in that report's belief. The recursion allows a separate continuation
at every history. Empty report branches are harmless. Full information
starts with a singleton for each possible pair. Both regimes require
success at exactly the given horizon. This recursion defines the game
directly. `legal_iff_order` proves that the rank constraints are equivalent
to a common permutation. `transfer` proves the change of coordinates by
reflecting positions with an odd number of rounds remaining.

[Penalty.lean](Penalty.lean) proves the obstruction, adversarial delay,
padding, localization and suffix strategy. For the first k rounds, `Good`
expresses the meaning of a reverse-automaton state. X and Y are the high
trits read so far, r is the place value of the remaining rank block, and
A and B are accumulated lower ranks. The signed terms h and j account for
borrows. The output witnesses f and g have different trits at each column
(`Tr`). The last equation doubles the second coordinate to express the
signed half-deck shift using integers. `topGood` and `moreGood` prove
soundness of individual transitions.

[Sound.lean](Sound.lean) proves that any table passing the checker from
the specified initial state suffices. `cover` inducts on the number of
high trits. The flags track equality and all-twos prefixes, including
prefixes that would be invalid if the word ended here. `upper` uses the
remaining low trit to select a terminal witness, constructs the legal
prefix and appends the suffix.

## Finite certificate and trust boundary

[Certificate.lean](Certificate.lean) contains 1,127 recurrent nodes plus
1 + 9 + 81 initial nodes. Each node has nine routes. Each route encodes
a destination in its low 11 bits, followed by one base-3456 digit per
destination state. That digit selects a source state and two ranks.
The checker verifies membership, rank legality, carry equations, flags
and terminal requirements. Only one predecessor per required state is
needed. The kernel reduces the checks in batches using `decide +kernel`.
A tree of conjunctions combines the results into `Cert.checked`.

[Audit.lean](Audit.lean) rejects dependencies outside `propext`,
`Classical.choice` and `Quot.sound`, the standard Lean logical basis.
No native evaluation axiom, placeholder or custom axiom is needed.

The build uses the supplied Lean source directly. To compare it to the
[original cover](../experiments/information-cover.json), optionally run
`python generate.py --check` here. Running without the flag rewrites the
certificate. The generator prunes states by propagating terminal and edge
obligations backwards. Python, the JSON and the pruning algorithm are
outside the proof's trusted base. The mathematical background is in
[the handwritten proof](../PROOF_information.md) and [the reverse
automaton audit](../experiments/information-audit.md).
