# Three magazine references compared with the repository

Follow-up to the [specialist review](magic-literature.md), 2026-12-21.
I located all three scans and checked public previews of the actual
pages. None of the three complete articles was accessible in this
session. Short search hits can establish individual conditions, but
cannot establish the absence of an extra step or a variant.

## Scarne and the center pile

[Karl Fulves, ed., Verbatim 10 (1994), printed p. 145](https://www.conjuringarchive.com/list/publication/1625?highlight=71771)
corresponds to [scan page 29](https://askalexander.org/display/72831/Verbatim/29)
in Ask Alexander. Select the **Everything** preview and search
[“Scarne Card Problems” with “center pile”](https://askalexander.org/search/%22Scarne+Card+Problems%22+%22center+pile%22/).
The scan is marked for on-site consultation at Conjuring Arts only.
The title is indexed under John Scarne in a Fulves publication.
This is a report of Scarne material, not a verified first-person
account. The separate palm-shift problem and nearby descriptions of
palming are not evidence for the handling of the selection trick.

The decisive words are “two cards thought of from the center pile”.
The preview also mentions repeated dealing and one direct revelation.
This is prior evidence for shared dealing with two mental selections.
The displayed condition restricts the choice. In [t16](../tricks/t16_double_reveal.py)
both spectators can start anywhere, including different piles, and
the same gather must deliver A to the top and B to the bottom.
I could not verify the other revelation, either final position, the
precise reports, or whether Fulves gives a complete solution. The
preview cannot support attributing a minimum round count to Scarne.

### A controlled comparison on 21 cards

Use only the restriction visible in the preview and the index's 21-card
classification. Supply the remaining rules from t16. Deal cyclically to
three piles, reversing each. Choose two distinct cards in the middle
pile of that first deal. Count that deal and its gather as round one.
Allow every gather order and require the ordered endpoints at one
fixed horizon. This defines a new comparison experiment.

* Out of 420 possible ordered pairs on 21 cards, 7 × 6 = 42 remain.
  In zero-based coordinates both start positions are 1 modulo 3.
* The numbers of these starts that can reach (0,20) with full information
  in exactly zero through five rounds are 0, 0, 0, 3, 26, 42.
* With reports only, all 42 yield (1,1) initially. Putting their pile
  first, second or third leaves respectively 36, 41 or 36 pairs solvable
  in the remaining four rounds **even if exact positions are then disclosed**.
  The two orders of the other piles have identical effects on the chosen
  cards. Hence no common first action guarantees success in five.
* The t16 solver supplies a six-round policy. The check replays the
  policy on every pair using only the history of ordered reports.
  Run `python magic_evidence.py` from the root. The [check](../magic_evidence.py)
  uses the existing simulator and solver. It does not reproduce the
  undisclosed routine.

The one-round information cost therefore occurs in this restricted
equal-pile example too. It is distinct from the digit obstruction on
power decks. Here 21 is divisible by three but is not a power of three.

## Gary Plants

[The Numbers Racket, Genii 71(7), July 2008, p. 29](https://askalexander.org/display/37354/Genii/29).
The [title and Vernon search](https://askalexander.org/search/%22The+Numbers+Racket%22+%22Vernon%22/)
confirms the connection to *The Vernon Touch*. The [specialist index](https://www.conjuringarchive.com/list/category/700)
distinguishes Vernon's 27 cards from Plants's full-deck treatment.
**Page 30 resolves the central question.** Plants uses equal piles in
the targeting phase. The 52-card result comes from combining a 27-card
working packet with a separate 25-card block.

The [page 30 preview for 52](https://askalexander.org/display/37354/Genii/30?pw=%22thought-of%20card%22%20%22three%20piles%22%20%2252%22)
places the selection among the top 27 before a second spectator names
a number in 1–52. The [corresponding search for 27](https://askalexander.org/search/%22thought%2Dof+card%22+%22three+piles%22+%2227%22/)
shows three piles of nine, the use of Vernon's handling, and placement
of the unused 25 above the working packet for higher targets. Look for
Genii 71(7), scan p. 30, in the search results. Including the article
title in a search can miss this continuation page.

| One-based target n | Position forced within 27 | Position of the other 25 |
|---|---:|---|
| 1–27 | n | Below |
| 28–52 | n−25 | Above |

The article's example makes 30 from 5 plus 25. In particular 28 maps
to 3, and 52 maps to 27. The unequal **blocks** never need to be the
piles of a cyclic deal. The local force has ordinary ternary structure.
In a row-preserving convention, each deal sends x to 9a + floor(x/3),
where a is the zero-based rank above the selected pile. After three
deals the result is a₁ + 3a₂ + 9a₃. In the repository's reversed-row
convention, complementing the middle rank gives the same final position.
This is a mathematical model of the packet force, without attributing
a digit formula or a particular orientation to Plants.

In [t23](../tricks/t23_six_pile_buckets.py), every deal uses all 52 cards.
Six piles have lengths 9,9,9,9,8,8. The correction for 52 mod 6 = 4
varies with the pickup rank. Plants's final addition of 0 or 25 serves
a different purpose. His published handling anticipates the effect
and uses the classical equal-pile special case, but the evidence does
not anticipate the unequal-pile recursion or its general coverage proof.

Run `python magic_evidence.py`. The [packet test](../magic_evidence.py)
checks 27 × 52 cases in both conventions **after** localization and
compares t23 on 52 × 52 cases. This does not assess the reliability
or freedom of the initial selection procedure. The packet count cannot
be interpreted as a count of all eligible original deck positions.

**Search trail.** I screened all four pages of Ask Alexander's Everything
preview for the exact title (38 matches in 32 documents). Combining
“Numbers Racket” with “Plants” returned just the July issue. The
[181-entry creator index](https://www.conjuringarchive.com/list/person/198)
and YouTube searches for the title and for Gary Plants ACAAN did not
identify a credited performance. [Mentally Count On It](https://www.youtube.com/watch?v=8omBz_3rOFE)
is a different indexed effect in which the number determines the card
remembered. I found no Plants or Racket match in the searchable
[ACAAN bibliography V7](https://wmagic.ru/wp-content/uploads/2022/11/Biblio-ACAAN-V7.pdf).

Ask Alexander lists Bronze, Silver or Gold access. [Lybrary's 2008
facsimile](https://www.lybrary.com/genii-volume-71-2008-p-561748.html)
lists it in issue 7.

## David Britland

[Think Once, Look Twice, Genii 87(1), January 2024, p. 68](https://askalexander.org/display/94811/Genii/68).
The [seven-pile preview](https://askalexander.org/search/%22Think+Once%2C+Look+Twice%22+%22seven%22/)
confirms two face-up seven-pile deals. The [position preview](https://askalexander.org/search/%22Think+Once%2C+Look+Twice%22+%22position%22/)
describes a named-position effect. Britland himself credits Gustave
Gerard Laureyns in the October 1913 *Sphinx*. [Volume XII](https://www.lybrary.com/the-sphinx-volume-12-mar-1913-feb-1914-p-5677.html)
lists October as issue 8, beginning on p. 145. Its contents do not
identify the item by name. I could not verify which steps Britland added.

For a fixed target, each history of two pile reports selects a permutation
and can serve at most one start in a fixed deck. There are at most 49
histories for seven piles. Therefore the advertised two deals cannot
solve the unrestricted 52-start problem using only those two reports
and permutations chosen from them. This comparison leaves open how
Britland handles the difference. It is not evidence of a faulty routine.
Ask Alexander lists Silver or Gold access.

## Access and remaining evidence

The [publisher's archive](https://www.geniimagic.com/digital-information/)
covers both Genii issues with a paid subscription. It does not resolve
Verbatim. I also checked the repository and connected Drive filenames,
the Verbatim issue index, public author and dealer searches, and the
1913 volume listing. No complete accessible reprint surfaced. No
purchase, account change or external request was made.

For a direct comparison the missing evidence is the complete Scarne
paragraph through the end of the first problem, the precise preliminary
selection controls in Plants, and Britland's handling through the final count.
Record any setup, excluded cards, extra reports, changes of packet
size and final adjustments before testing the procedures as equivalents.
