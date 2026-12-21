# Prior work on the four proof artifacts

The later [unbounded information penalty review](experiments/information-literature.md)
compares exact round counts with two-transitivity and adaptive synchronization.

**Updated assessment.** The [specialist review](experiments/magic-literature.md)
documents prior full-deck targeting, Gergonne's own multi-spectator
proposal and a separate finite result about when position information
is needed. It supersedes the initial search limits below.

Reviewed 2026-12-21. The strongest lead for further research is the
unequal-pile targeting algorithm. The biggest revision to the previous
assessment concerns two cards. A classical theorem about perfect shuffles
already supplies the structure behind agreement conservation.

| Repository result | Closest precedent | What remains worth distinguishing |
|---|---|---|
| [General radix law](PROOF.md) | Target-dependent column sequences on rectangular arrays | Unequal pile lengths, fixed order of the other piles, explicit correction and uniform sufficient depth |
| [Agreement rotation](PROOF_conservation.md) | Medvedoff and Morrison's product action | Direct proof for reversed piles, exact round count and spectator interpretation |
| [Largest-index-first](PROOF_reversed_rest.md) | Reflection of the first law | Explicit translation of pickup instructions |
| [Clique switch](PROOF_clique.md) | Single-edge clique recurrence and triangle switch analysis | Sharp all-size statement, witnesses and machine discovery record |

These are assessments of mathematical overlap. A proof certificate,
independent derivation and publication priority answer different questions.
The additional deductions below are paper arguments outside the certificates.

## 1. Choosing a position in advance

Three different quantifiers occur in the literature. A fixed pickup rank
may force *some* position. A target may determine a *sequence* of ranks.
Finally the same construction may work for *every deck size at a given
pile count*. Only the last two together match the repository.

* Champanerkar and Jani, [Stable Fixed Points of Card Trick Functions](https://arxiv.org/pdf/1308.3396#page=1),
  start with odd rectangular dimensions and study stable positions.
  Stability alone gives no way to select an arbitrary target.
* Deb, [The 21 Card Trick and Its Generalization](https://arxiv.org/pdf/1809.04072#page=8)
  (2018), §3, Definition 3.1 and the paragraph immediately following it,
  is particularly easy to misclassify. The abstract allows any number of
  cards. The model requires the stack count to divide the card count,
  fixes the number of stacks above the selected stack, and computes the
  resulting position. For example, 52 cards are allowed with four stacks,
  but six stacks of sizes 9,9,9,9,8,8 are outside this model.
* The manuscript [A Single Diagram That Generalizes the Gergonne 27-Card Trick](https://www.cs.umb.edu/~eb/sam/gergonne/MATHMAG-D-20-00137_reviewer.pdf#page=6),
  figures 2.4, 2.8 and 2.9, gives a stronger comparison than a fixed-point
  paper. It encodes the target as designated columns in reverse order,
  including both orientations of a 4 by 8 array. Here 32 is not a power
  of 8, yet divides into eight equal piles. The distinction is divisibility,
  not simply whether the deck is a power. This source is a manuscript
  draft. Its examples establish conceptual overlap regardless of publication status.

### An equivalence test for future sources

Use zero-based input x, pile count b, N = bq + ρ and pickup rank a.
Rearranging [Lemma 3](PROOF.md#lemma-3-single-target-preimage-is-b-consecutive-positions--c4)
gives a simpler forward form for comparing papers with different notation.

    D = (a+1)q + min(a,ρ) − 1
    s = ρ if a < ρ, otherwise 0
    F_a(x) = D − floor((x−s)/b)

Indeed t is the output exactly when b(D−t) ≤ x−s < b(D−t+1).
At ρ = 0 this is the familiar reversed row plus a block offset.
For N = 52 and b = 6, rank 3 gives 34 − floor((x−4)/6),
whereas rank 4 gives 43 − floor(x/6). The break in the row offset
matters even if an author never uses a centered coordinate.

An equivalent forward map would anticipate the local identity. To match
the whole theorem a source must also supply or imply a target-dependent
sequence valid from every start. Here the backward step chooses a nearest
offset with correction min(a,ρ)·(b−max(a+1,ρ)), allows ties either way
and guarantees success when b^(r−1) ≥ N. The bound is sufficient.
For N = b^m, m rounds already suffice by writing one target digit
per round with the appropriate complements. Avoid claiming optimality.
The [six-pile instructions](HOWTO.md) implement the law for 52 cards.
I found no equivalent uneven-pile construction with this guarantee in
the sources screened.

## 2. Two cards and the shuffle literature

The older search looked for two spectators. The decisive search term was
**shuffle groups**. Medvedoff and Morrison, *Groups of Perfect Shuffles*,
Mathematics Magazine 60 (1987), 3–14, Theorem 2, is explicitly restated
in Amarra, Morgan and Praeger, [Generalised shuffle groups](https://arxiv.org/pdf/1908.05128#page=3)
(2019), Theorem 1.2. See also [§2.1](https://arxiv.org/pdf/1908.05128#page=9)
for the action and reference 19 for attribution. I used the restatement
because the original PDF did not open directly.

With k = b and f = m−1, the shuffle group on b^m positions acts by
independent alphabet permutations in each coordinate and cyclic shifts
of the coordinates, written Sym(b) wr C_m in product action. The ordinary
shuffle interleaves packets. The repository deals out and reverses each
packet. Group membership alone also leaves the shift at a given depth
unspecified. Both details can be resolved directly.

Write digits low first, C(u) = b−1−u and X(j) for the rank of pile j.
By [Lemma B](PROOF_conservation.md#lemma-b-digit-action-of-a-round--d2),

    (d0,d1,…,d[m−1]) ↦ (C(d1),…,C(d[m−1]),X(d0)).

Each card receives the same bijection in a given column. Thus the
partition of card labels by equal digits moves one column left intact.
This proves agreement rotation for pairs, even when earlier observations
choose X. The one-digit case is just a permutation. For binary digits the
same calculation applies directly without relying on the printed range
of the cited theorem. For 27 cards the top/bottom target has no equal
digits, leaving 27·2³ = 216 eligible ordered starts.

Pérez Buendía's [Dos cartas](https://www.cimat.mx/~rogelio.perez/media/divulgacion/dos-cartas-applet.html)
gives the exact 27-card, three-round agreement test including
sufficiency. His [CV](https://www.cimat.mx/~rogelio.perez/cv/) lists
a companion article in preparation. Priority is unresolved.

### What the connection buys us

For **known starts and prescribed ordered targets**, the rotated partition
test is sufficient at every fixed depth r ≥ m, for any number of distinct
tracked cards. Choose the first r−m gathers arbitrarily. In the last m
rounds each input column crosses the low-to-high boundary exactly once.
Its final permutation is X for that crossing composed on either side
with fixed powers of C. Each of the m choices is independent. Matching
partitions specify a bijection on the used symbols in each column.
Extend it arbitrarily on unused symbols and undo the fixed complements
to obtain X. This also proves directly that all independent coordinate
permutations occur after m rounds. At r < m untouched columns still
have prescribed values up to complements, so partition matching alone
can fail.

As a cross-check I enumerated all gather sequences (merging identical
deck permutations) on 4 and 8 cards with two piles and 9 cards with
three piles. At every depth m through 2m the predicted and actual sets
of ordered target triples agreed for all 24, 336 and 504 start triples
respectively. This was a one-off check, outside the proof suite.

* [Three-card diversity](experiments/triples.md) counts partition blocks.
  For three labels, knowing that there are two blocks loses which two
  labels agree. The whole partition is the stronger invariant.
* [Repeated-order resets](experiments/radix-transfer.md) have a short
  explanation. After m rounds each column carries C^u X C^v with
  u+v=m−1. Conjugating by C^u gives X C^(m−1). Thus the deck returns
  after 2m rounds exactly when X² is identity for odd m or (XC)² is
  identity for even m. This explains the learned parity rule without
  claiming a least period.
* The [circular distance bound](experiments/campaign-arguments.md) uses
  the ordering of positions as well. Product action alone does not
  bound the distortion of that distance in one round. Its domain
  includes every N = 3m with m ≥ 2. This is a separate prose argument.

### The uneven-pile experiment asks a different question

In [t16](tricks/t16_double_reveal.py) the performer sees the two pile
labels before choosing one common gather. Every possible observation
class must admit an action that works for all positions still in that
class. With complete information the action can depend on the actual
pair. Even a theorem giving the entire permutation group would not
settle this information constraint or the minimum fixed depth.

Rerunning `python -m tricks.t16_double_reveal` gave 2,597 of 2,652
ordered starts reachable at six rounds and all at seven with full
information. The observation solver rejected seven and found eight,
with both reveals verified on all pairs. These are finite results for
52 cards, three piles and ordered target (0,51). A failed invariant
on one uneven deck does not prove universal controllability on others.
The exact information cost here remains a useful prior-art question.

## 3. Clique counts under a legal switch

The [oracle derivation](experiments/clique-corollary.md) documents the
supplied proof strategy. The [existing graph review](experiments/clique-provenance.md) includes
the full search and the caveat concerning simultaneous edge deletion.
I rechecked Hoede and Li, [Corollary 3.6, p. 226](https://ris.utwente.nl/ws/files/32066349/clinique.pdf#page=8)
and Fukami and Takahashi, [proof of Theorem 1, p. 65](https://www.cc.okayama-u.ac.jp/imelab/pdf/nolta2011fukami_takahashi.pdf#page=2).
The former supplies the single-edge common-neighborhood recurrence.
The latter already analyzes triangle gains and losses under this move.

For 01,23 → 02,13 no triple of endpoints is complete on either side.
For each outside (k−2)-clique let a_i indicate adjacency of endpoint i
to every vertex in it. The change is

    a0 a2 + a1 a3 − a0 a1 − a2 a3 = (a0−a3)(a2−a1).

Its magnitude is at most one. Make the outside complete and join it
only to 0 and 2 to attain +binom(N−4,k−2). Reverse the switch for
the other sign. This counts all k-cliques, including subsets of larger
ones. Complementation gives the independent-set version. The maximum
ranges over degree sequences. The short deduction from prior machinery
supports describing the result as a sharp specialization even though
I did not locate the exact all-k extremum in print.

## Search record and limits

This was a targeted public-web review with full-text checks and backward
citation tracing, supplementing the [original queries](PROVENANCE.md).
Representative searches included

* `Gergonne card trick arbitrary number cards unequal piles any desired position 52 generalized`
* `"Gergonne" "reverse" order card trick collect pile reflection`
* `"Gergonne" "two cards" pile trick simultaneous`
* `perfect shuffle groups arbitrary piles power wreath product generalized shuffles Amarra`
* `Medvedoff Morrison perfect shuffle theorem 2 k piles groups pdf`
* `edge switch clique count change maximum triangle degree preserving rewiring bound clique polynomial`

For the [largest-index-first variant](PROOF_reversed_rest.md), reflection
R(x)=N−1−x gives R F_(b−1−c) R. Adjacent reflections cancel in every
composition. The target becomes N+1−n in one-based notation and ranks
are complemented. No separate convergence or coverage claim is needed.
I found no explicit equivalent pickup recipe in the reviewed material.

Site-restricted web searches of Conjuring Archive and Conjuring Credits
for two selections, 21/27 cards and Gergonne did not yield a matching
method. These searches do not cover unindexed books, private methods,
subscription databases or all languages. Before claiming priority,
check original trick descriptions for incomplete rows and two named
selections, compare their forward maps and record exactly what the
performer observes. A matching effect alone cannot establish a matching
algorithm. No negative search result here establishes originality.
