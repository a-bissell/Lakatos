# A depth frontier for unequal Gergonne piles

This is a paper derivation aided by exhaustive exploration. It concerns
fixed sequences of insertion ranks, which may depend on the target.
The selected pile is reported each round. The performer inserts it at
the prescribed rank among the other piles in increasing index order.
Earlier reports never change later ranks. All piles reverse during the
deal. A stronger adaptive performer is outside these lower bounds.

Let N = bq + p, with N ≥ b ≥ 2 and 0 ≤ p < b. Call r ≥ 1 universal if
every target can be forced from every starting position in r rounds.
Write B = b^r. The following results sharpen [the existing sufficient
depth theorem](../PROOF.md).

| Regime | Universal depth test |
| --- | --- |
| p = 0 | Exactly B ≥ 2N − gcd(N,B) |
| 0 < 2p ≤ b | Exactly N ≤ p b^(r−1) |
| 2p > b | Sufficient if 2N ≤ B + (b mod 2)(2p−b) |

Universality can hold beyond the last sufficient region. For b = 2m and m < p < b,
N = bm + p is universal in two rounds **exactly when m is odd and p is even**.
This supplies an infinite family just above the even-base half threshold.
The split-gap test below decides **all** residual cases, returning a
specific impossible target on failure. For fixed b its worst-case cost
is O(√N log N) arithmetic operations and O(√N) words of storage.

## Equal piles

In zero-based coordinates the forward round sends x to
(a+1)q−1−floor(x/b). Reflection x ↦ N−1−x turns this into a positive
round x ↦ c q + floor(x/b), with c = b−1−a. Passing a reflection through
a positive round complements its digit. Thus all words correspond
bijectively to positive words up to a common initial reflection, irrelevant
on the whole deck. Composing the positive rounds gives

    floor((x + jN)/B),   0 ≤ j < B,

with j ranging over all digit strings. Target t is attained iff the
closed interval [tB/N,(t+1)B/N−1] contains an integer. For 0 ≤ t < N
the greatest distance to the next integer, counting zero at an integer,
is 1−gcd(B,N)/N, by the residue subgroup modulo N. This proves the test.

## Unequal piles

Use the [forward form](../LITERATURE.md) from the repository. For rank a
write s_a = p if a < p and zero otherwise, and

    A_a = b((a+1)q + min(a,p)) + s_a.

Then F_a(x) = floor((A_a−1−x)/b). Its range starts at
aq+min(a,p)−[a≥p] and ends at (a+1)q+min(a+1,p)−1.
In particular adjacent ranges can overlap. The target q has only
the rank-zero preimage [0,p), except if p=1 when rank one also has
the singleton [N−1,N). Since a preimage of any interval has length
at most b times its original length, universality requires
N ≤ p b^(r−1).

For sufficiency, a target t starts with centered doubled coordinate
z = 2t+1−N. Each backward step maps z to the candidate of least
absolute value among

    z' = f_a − b z,   f_a = 2A_a − (b+1)N.

These are doubled centers of *unclipped* inverse intervals, whose
length after k steps is b^k. Since forward maps preserve the deck,
coverage follows if |z_r| ≤ B−N, as in the original proof.

After the first step |z_1| ≤ N+b−2p. Indeed each rank's preimages are
full b-blocks except for one clipped block of length p at a deck end.
Choose a rank covering t. Its unclipped interval has center satisfying
that bound, and minimization can only improve it.

Write d = |z|−N. The offsets run from −(b−1)N to (b−1)N. When bz lies
outside their span, d' = b d. Inside, the nearest offset lies within
half a gap. The three possible half-gaps are N+b−p for adjacent long
ranks, N+b−2p at the transition, and N−p for adjacent short ranks.

If 2p < b, the integer b−2p is at least one. Hence
d_r ≤ (b−2p)b^(r−1) by induction. The claimed condition ensures
N+d_r ≤ B−N.

For 2p ≥ b put h = (b mod 2)(2p−b). We show d ≤ −h persists.
The first step already satisfies it. Outside the span or at the
transition or between short ranks, the preceding bounds suffice.
Between long ranks d' ≤ b−p. Also z has parity b^k−N at step k ≥ 1,
so modulo 2b the next z' is congruent to 2p−N−b^(k+1).
Consequently d' is congruent to −b^(k+1) if z' ≥ 0,
or b^(k+1)−2p if z' < 0. For even b these residues are 0 and
2(b−p), whose largest representatives ≤ b−p are 0 and −2p.
For odd b they are b and b−2p, giving maxima −b and b−2p.
Thus d' ≤ −h. This proves the sufficient test and matches necessity
at 2p=b.

## Exact two-round slice

Take b = 2m, q=m and m < p < 2m. The attainable first-round ranges,
written as half-open integer intervals, are

    [i(m+1),(i+1)(m+1))                    for 0 ≤ i < p,
    [im+p−1,(i+1)m+p)                      for p ≤ i < b.

Every range has length m+1. A second-round preimage is either a full
window of length 2m starting at 0 or p modulo 2m, or a clipped end
window of length p. Both clipped windows contain an entire end range.
Every full window of either alignment occurs since both rank types exist.

A full window starting at w contains a range iff [w,w+m−1] contains
a range start. The first and last starts are 0 and N−m−1. Successive
starts differ by m or m+1, so failure occurs exactly when w is one
past a start followed by a gap of m+1. Those starts are i(m+1),
0 ≤ i ≤ p−2. Equivalently there is a j in 1..p−1 with

    j(m+1) ≡ m or m+p (mod 2m).

Such windows are inside the deck. They are genuine obstructions
because every shared target im+p−1, i ≥ p, has preimages
[N−p,N) under rank i and either [0,p) when i = p or [0,2m)
when i > p under rank i−1. Both contain an entire end range since
p ≥ m+1. Thus no failing full window belongs to a shared target.

If m is even, j=m works. If m is odd and p is even both residues
are odd and the left side is even. If m and p are odd, the second
congruence has solution j=p−m (even). This proves the slice.

## Exact split-gap decision theorem

Let r be the smallest positive integer with B = b^r ≥ N. No shorter
word can force even one target by the interval-length obstruction.
The existing depth theorem guarantees r+1, so one decision determines
the optimum. The table handles all cases except b ≥ 3, r ≥ 2 and
B/2 < N ≤ B. The algorithm here works throughout that last region
regardless of residue. For arbitrary requested depth first handle
B < N, the table and its sufficient region.

Replace position x by the open unit cell (x,x+1). The affine map
y ↦ (A_a−y)/b takes the entire cell inside the cell indexed by F_a(x),
since A_a is integral. Thus a word is constant at t exactly when
the image of the open deck (0,N) lies in (t,t+1). For the reverse
implication this is immediate. For necessity, take the two outermost
open cells, whose images approach both endpoints of the full image.

Write D = {A_a−N} and D* = {(b−1)N−d : d ∈ D}. The one-round affine
map is (d + (N−y))/b. Reflection of (d+y)/b about the deck center
equals ((b−1)N−d + (N−y))/b. Composing therefore yields open intervals
(c/B,(c+N)/B) for offsets

    c = sum_{i=0}^{r−1} b^i d_i,

with independent digits from D at the most significant place and
alternating D*, D downwards. With W=B−N, target t is possible exactly
when some offset lies in [Bt,Bt+W]. The smallest offset is zero and
the largest is (B−1)N = B(N−1)+W. Consequently a missing target exists
exactly when a consecutive pair u,v of sorted offsets satisfies

    u < Bt < v−W.

The challenge is to avoid constructing B offsets.

### Overlap lemma

Split the digits after floor(r/2) low places. Let L = b^floor(r/2)
and H = B/L. Write U for the sorted L low offsets and S for the H
high offsets multiplied by L. The full list consists of copies s+U,
with span R = N(L−1) each.

For any block of k digits, K=b^k, the minimum digit spacing at each
place is at least N−p by the three gap formulas above. If the leading
difference is at weight a, lower places cancel at most N(a−1). Thus
the block spacing is at least N−pa ≥ N−pK/b > N−K. Both blocks have
K ≤ B/3 < N, so each is strictly ordered by its leading difference.

Consecutive shifts differ by at least LN−pB/b. Thus even when copies
overlap, the overlap length is at most

    R − (LN−pB/b) = pB/b − N ≤ B−B/b−N < N−L,

using B < 2N and B/b ≥ L. This is smaller than every low gap.
Consequently only the last point of one copy and first point of the
next can exchange order. There are at least three points in each copy,
so non-neighboring copies cannot interfere. Any exchanged pair creates
an additional gap of length at most pB/b−N ≤ W, harmless for the test.

### Checking the remaining gaps in batches

For a copy with shift s, previous end e and next start f, check
the following endpoint pairs for a missing multiple of B, using the
strict test above. At the two extremes use e=s or f=s+R as needed.
Index U from zero.

    (e,s) when e<s
    (max(s,e), s+U[1])
    (s+U[L−2], min(s+R,f))

The overlap lemma covers every other boundary gap. For each consecutive
pair u,v strictly internal to U, a failure in some copy occurs exactly
when (u,v−W) contains a number congruent to −s modulo B for some
s ∈ S. Sort those H residues once, retaining the shifts and appending
a second copy displaced by B. Binary search for the first entry
strictly above u mod B. Its distance from u mod B must be strictly
less than v−W−u to fail. The missing target is floor((s+u)/B)+1.

Generating, sorting and querying the two blocks requires
O((H+L) log B) operations on O(log B)-bit integers and O(H+L) storage.
As B < 2N, H+L = O(√(bN)), yielding the stated fixed-base bound.
This decides universality without listing a word for every target.
The generic tools here are splitting digit sums and sorted residue
queries. The limited interleaving of alternating unequal-pile offsets
is what makes this particular reduction work.

## Checks and priority

[card_frontier.py](../card_frontier.py) computes physical pile heights
and reversed depths directly, propagating reachable endpoint pairs.
Across b = 2..16 and N = b..256 it checked the first information-feasible
depth on 605 equal, 1,741 small positive and 1,374 large residue cases.
Seven universal instances fell outside the sufficient region, including
(N,b,r) = (22,6,2) and (132,15,2). The latter lies outside the even
slice. The exact split-gap test matched the direct baseline, including
the returned impossible positions. The script also tests 120 parity
cases through m=16. For larger examples, gap_witness(500000029,10,9)
returns zero-based target 10000000, whereas gap_witness(1743392222,9,10)
returns None, certifying full coverage by the gap criterion. Neither
large case was exhaustively simulated.

Public web queries on 2026-12-21 included `"Gergonne" "unequal" piles
minimum rounds desired position card trick arbitrary number piles` and
`generalized 21 card trick optimal rounds arbitrary desired position
unequal piles target placement divisibility`. The [repository review](../LITERATURE.md)
distinguishes rectangular and uneven cases. The [standard presentation](https://mathworld.wolfram.com/Twenty-OneCardTrick.html)
describes a fixed middle placement. These limited checks establish no
priority. Treat the formulas as candidates for further review.
