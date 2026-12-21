# What the card results add to known magic

**Source follow-up.** See [the issue-by-issue comparison](magic-originals.md)
for evidence from the original magazine previews and a 21-card test.

Specialist follow-up, 2026-12-21. This supersedes the broader novelty
language in the [first review](../LITERATURE.md) and August search log.

| Claim | Assessment | Confidence and reason |
|---|---|---|
| A spectator chooses the final position | Established | Explicit in Gergonne, p. 283 |
| Several spectators track cards through shared deals | Established | Explicit on the same page |
| Full 52 cards, four piles, four deals, every named position | Established | Historical table reproduced computationally below |
| Full deck with a nondividing pile count | Serious precedent | A seven-pile description exists. Exact handling unresolved |
| General unequal-pile correction and sufficient depth for every N and b | Best general theorem candidate | No equivalent located. Moderate confidence given uneven coverage of original sources |
| Two selections in a 21-card presentation | Established theme | Scarne and Castillon are direct leads |
| Exact information cost for 52 cards, three piles, ordered endpoints | Best narrow computational candidate | High confidence in the finite result. No matching optimization located, priority unresolved |

## What the originals say

Gergonne, [Recherches sur un tour de cartes](https://www.numdam.org/item/AMPA_1813-1814__4__276_1.pdf#page=9),
*Annales* 4 (1813–14), 276–283, gives an alternating-remainder calculation
on pp. 281–282 for m piles and m rounds on m^m cards. Page 283 explicitly
allows a spectator to name the destination. Its **last paragraph** proposes
simultaneous selections by several people, keeping track of the packets
and ranks for each. These are separate suggestions. Knowing where several
cards finish does not imply that their destinations can be independently
specified. The old claim that shared tracking left no trace is withdrawn.

[W. W. Rouse Ball, pp. 118–119](https://dev.gutenberg.org/files/26839/26839-pdf.pdf#page=134)
attributes prescribed-rank targeting with equal packets and variable
round count to C. T. Hudson, *Educational Times Reprints* IX (1868),
89–91, and [L. E. Dickson, 1895](https://doi.org/10.1090/S0002-9904-1895-00277-3).
Ball specifies l piles of m cards. I checked Ball's text and
[Dickson's bibliography](https://celebratio.org/Dickson_LE/article/79/),
not both original articles. This is substantial prior work even when
the deck size is not a power of the pile count.

### A historical table that actually works

In Jean Hugard's [Encyclopedia of Card Tricks](https://paperzz.com/doc/7630048/the-encyclopedia-of-card-tricks),
find **The 52 Card Trick**, the table and the paragraph following it.
The [Conjuring Archive category](https://www.conjuringarchive.com/list/category/700)
also indexes Charles T. Jordan's effect in *Collected Tricks* (1975),
p. 62 and *Charles Jordan's Best Card Tricks* (1992), no. 172, p. 210.
The detailed comparison uses the Hugard transcription. I have not
established the first printing or that every Jordan edition uses that table.

For zero-based positions and pickup ranks, the historical face-up deal
followed by turning the assembled pack face down gives
`H_a(x) = 13a + floor(x/4)`. Our round is
`F_a(x) = 13a + 12 − floor(x/4)`. With R(x) = 51−x,
`F_(3−a) = R H_a` and `F_a R = H_a`. Complement ranks on deals one
and three and the four-deal maps coincide. This is a convention change
that can hide equivalence in a keyword search.

[The comparison script](../magic_evidence.py) expands the historical
13-row table with the final block rank. Each of the historical,
converted and t21 procedures succeeds on all 52 × 52 starts and targets.
The converted instructions and t21 coincide exactly at targets 7, 20,
33 and 46. Multiple vectors can force the same position. Different
vectors do not establish originality of the four-deal effect.

### What survives for unequal piles

The [general theorem](../PROOF.md) keeps all N cards in play every round,
deals cyclically with the newest card on top and inserts the reported
pile at a precomputed rank among the others in index order. When
N = bq + ρ, the first ρ piles are one card longer. The useful contribution
to compare is the combination of the shifted floor map in the
[first review](../LITERATURE.md), the backward nearest-offset rule and
the proof of coverage whenever b^(r−1) ≥ N. A table for a particular
deck can anticipate a routine without supplying the general argument.

[Vitelli's analysis](https://pvitelli.net/2026/11/07/le-pile-di-gergonne-3-casi-magici/)
is a close mathematical comparison because it treats individual pickup
sequences that remove dependence on the start. Its parameters assume
the same n cards in every pile and observe within a pile after another
deal. It does not supply the uneven correction.

The sharpest screening test for a supposed full-deck match is simple.
With one pile report per round there are at most b^r report histories.
For a fixed target, starts sharing one history undergo the same permutation
and cannot both land on that target. Thus N ≤ b^r is necessary even for
adaptive gathers. Six piles need at least three deals for 52 cards and
[t23](../tricks/t23_six_pile_buckets.py) achieves three. **Seven piles
twice give only 49 histories.** The Britland description below therefore
cannot implement the unrestricted 52-start problem with just those
reports and gathers. The description does not tell us which assumption
changes. This counting argument does not imply that three deals are
best when the pile count is free.

## Specialist sources ranked by what remains unresolved

The following are catalog or preview evidence except where specified.
Use the titles to find entries in [category 700](https://www.conjuringarchive.com/list/category/700).

| Lead | Evidence and remaining question |
|---|---|
| David Britland, *Think Once, Look Twice*, [Genii, Jan. 2024, p. 68](https://askalexander.org/display/94811/Genii/68), after Gustave Gerard Laureyns, *The Sphinx*, Oct. 1913 | Archive describes a full deck and two seven-pile deals. Check eligible starts, extra observations and what happens to the three excess cards. The historical link comes from the index. |
| Gary Plants, *The Numbers Racket*, [Genii, July 2008, pp. 29–30](https://askalexander.org/display/37354/Genii/30) | [Page 30 comparison](magic-originals.md#gary-plants) confirms a 27-card force with three equal piles and a separate 25-card block. |
| John Scarne, *Scarne Card Problems*, *Verbatim* 10 (1994), p. 145 | The [scan preview](https://askalexander.org/display/72831/Verbatim/29) specifies both selections from the center pile. Exact destinations and solution remain unresolved. |
| Gene Castillon, *Odd Chance* and variants in [Racherbaumer's compilation](https://magiccastle.com/library/7-7-7-the-21-card-trick/) | [Searchable transcription](https://pdfcoffee.com/ebook-21-card-trick-pdf-free.html) uses free cuts and spelling. The two-selection presentation overlaps but these extra operations do not solve the restricted game. |
| Justin Higham, [A Brief Analysis](https://justin-higham.com/archive/), 2001 | Author identifies the grid-location family. The compilation's discussion of top and bottom includes two possible identities for one selection. That differs from simultaneously forcing two labeled cards. The author's online extract is incomplete. |
| Raphaël Czaja, [CAN 21](https://www.lybrary.com/can-21-p-925990.html) | Public description has two selections, split packets and a predicted number. It does not claim two fixed endpoints via repeated common gathers. |
| [Precursor 82, p. 19](https://askalexander.org/display/39197/Precursor/19), *Do as I Do* à la Gergonne | Preview mentions 48 cards and three piles. Retain as a related lead, not evidence for the 52-card claim. |

## Exactly when the information matters

Fix the [t16 rules](../tricks/t16_double_reveal.py). Both spectators
truthfully report their pile indices in order before each gather.
All six pile orders are legal. Starts are all ordered distinct positions,
target (0,51), and the number of rounds is fixed in advance. No cuts,
face recognition, extra questions or separate handling of the selections.

| When the performer learns exact positions | Minimum guaranteed rounds |
|---|---:|
| Before play | 7 |
| Immediately after the first gather | 7 |
| Immediately after the second gather | 8 |
| Never, only pile reports | 8 |

The two middle cases are additional deductions from this review.
Let B₀ be the target singleton. Obtain Bₖ₊₁ by taking all six inverse
images of Bₖ and forming their union. Sizes for depths 0 through 7 are
1, 6, 36, 216, 997, 2009, 2597, 2652. For every initial report there
is a common first order sending its entire class into B₆. This proves
the second row. For the third, consider first report (0,1). Each row
below supplies possible starts for one first choice. Orders list the
pile indices from top to bottom. All coordinates are zero-based.

| First order | Possible ordered starts |
|---|---|
| 012 | (33,13) |
| 021 | (6,28), (6,37) |
| 102 | (3,1), (3,37) |
| 120 | (0,31) |
| 201 | (12,1) |
| 210 | (0,16), (0,34) |

Within each row, the second reports coincide. For every possible second
order, at least one listed start ends outside B₅. Even learning both
positions then is too late for a seven-round guarantee. The actual
start can be fixed in advance for any proposed policy because that policy
makes the same choices on the indistinguishable histories. The original
eight-round strategy works without a reveal, so it supplies both upper
bounds. These are finite computational arguments, outside the symbolic
proof kernel.

Run from the root with Python 3.10 or newer, assertions enabled.

    python magic_evidence.py
    python -m tricks.t16_double_reveal
    python -m tricks.t23_six_pile_buckets

The first check constructs the permutations independently of t16.
The second synthesizes and verifies the eight-round policy on all 2,652
pairs. The third verifies the six-pile procedure on 2,704 cases.

## Search coverage and publication wording

I screened both pages of the Conjuring Archive's Twenty-One Card Trick
category (250 + [3 entries](https://www.conjuringarchive.com/list/category/700?page=2),
including reprints) by title and description, using terms for full decks,
multiple selections, named positions and unequal packets. I also searched
its internal index for Gergonne and 27 card trick. [Ask Alexander](https://askalexander.org/)
Gold preview returned 17 matches in seven documents for “Gergonne” plus
“piles” and zero documents with “unequal piles” plus “Gergonne”.
I also searched the named Jordan, Britland, Plants and Scarne items and
“21 card trick” with “two selections”. Issue-level co-occurrence often
joined unrelated tricks. Additional web searches used French *paquets
inégaux*, Italian *mazzetti*, Spanish *dos espectadores* and German
*zwei Zuschauer*. Index descriptions can omit decisive handling details.
Locked magazine pages, OCR failures, unindexed material and unpublished
performances remain gaps. No paid access or author correspondence was used.

Suggested wording for a paper follows.

> We give a constructive extension of prescribed-position Gergonne
> dealing to unequal piles under a specified collection order. For a
> separate two-selection problem on 52 cards, we establish the exact
> fixed-round cost of restricting observations to pile reports and
> identify when revealing the positions ceases to save a round.

This states verifiable contributions without claiming the first full-deck
trick, the first multiple selection, or priority for the algorithms.
