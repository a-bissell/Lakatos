# When does a quantity return?

The blind search tests exact equality after a block of rounds, allowing
the quantity to change at every earlier step. It tries 380 single-card
and pair quantities at each digit width, including weighted and modular
features. Two new aggregates sum the entries in columns grouped by index
modulo 2 or 3. A hit requires the same first return in bases 2 and 3.

| Width | Constant on a tested packet | Fixed after one round | Rejected | First returns in rounds 2–4 |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 54 | 7 | 312 | 7 at round 2 |
| 3 | 0 | 6 | 366 | 8 at round 3 |
| 4 | 0 | 6 | 366 | 1 at round 2, 7 at round 4 |

These are 23 quantity/width combinations. Rejection includes different
periods across bases and no return within the four-round limit. The
[oracle](../novelty_oracle.py) recognized all 23 at both reference packets
by checking the claimed transport against the rotation for the whole block.
Its default block length remains one. The search does not promote a match
on a partial sample to an exact verdict.

## A shorter period

For a pair of cards, count matching base-b digits separately in even
and odd columns, numbering from zero. At width four an agreement vector
of (1, 0, 0, 0) gives counts (1, 0), then (0, 1), then (1, 0).
The full vector needs four rounds to return. At width six the same
counts return after two rounds, while grouping columns modulo three
gives a three-round return. At width five both need five rounds.

In general, for width m ≥ 2 and grouping step d ≥ 2, the first universal
return is d if d divides m and m otherwise. By the
[pair theorem](../PROOF_conservation.md), each matching column shifts
one place cyclically. Every singleton agreement set is realizable by
two distinct positions. A shift by 0 < r < m must therefore preserve
the group of every column. Columns that do not wrap require d to divide
r, and those that wrap require d to divide m − r. These conditions also
suffice, giving the claimed period. Individual pairs may return sooner.

Packet size matters. At 15 cards and two piles, repeatedly gathering
in order (0, 1) four times sends the parity counts of positions (0, 2)
from (2, 1) to (1, 1).

## Why the search keeps finding consequences

Here is a mathematical argument for arbitrary gathers and N = b^m.
It concerns quantities of tracked positions that return exactly for
every starting tuple and every sequence of a specified positive length.

1. A round removes the low digit, complements each remaining digit
   (x becomes b − 1 − x), and inserts the gathered pile's rank as
   the new high digit. The rank map can be any permutation of the b digits.
2. In m rounds each original column passes through that rank map exactly
   once and returns to its original place. The complements before and
   after that step are fixed bijections. Choosing the m gather orders
   independently therefore realizes any independent permutation of
   digit symbols in each column, including the identity.
3. Two tracked tuples are connected in m rounds exactly when they have
   the same labeled pair equalities in every column. Equality is preserved
   by a symbol permutation. Conversely, matching equality patterns define
   a bijection on the symbols used in each column, which extends to a
   permutation of its whole alphabet.
4. If a quantity returns universally after r rounds, it also returns
   after mr rounds. Any m-round transformation can be padded with r − 1
   identity blocks of length m. Thus the quantity is constant on each
   equality class. A single tracked card has only one such class.

This explains the scope of the result beyond the finite search. Changing
the allowed gather orders can invalidate step 2. The argument is written
out here and has not been certified by the proof kernel.

## Reproduction and checks

Use the [baseline environment](README.md) from the repository root.

- [Search output](multiround.txt) comes from `python multiround.py`.
  The search propagates the value at each state backward through every
  one-round permutation. If two suffixes disagree at a state, some start
  reaches that state under any chosen prefix. No longer block can then
  restore the value universally. This allows early rejection without
  sampling order sequences.
- [Acceptance output](multiround-checks.txt) comes from
  `python multiround_acceptance.py`. It replays every binary hit and
  earlier round, compares early rejection with direct enumeration on
  nine cards, and checks the grouped counts using position arithmetic
  on 32 and 64 cards, including four piles.
- [Reachability checks](full-cycle.txt) come from `python full_cycle.py`.
  For one to three tracked cards on 8, 9 and 16 cards, every start's
  reachable set after m rounds exactly equaled its predicted class.
