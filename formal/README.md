# Unbounded information penalty in Lean 4

From this directory, with Elan on PATH, run

```powershell
lake build
lake env lean Information.lean
```

The first command builds all proofs, including the axiom audit. The second
prints the theorem dependencies again. The pinned toolchain is Lean 4.37.1.
Only Lean's bundled libraries are required. Allow several minutes for a cold
build. Most of the time goes into checking the certificate. Lake caches it
for subsequent builds.

## What to inspect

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
