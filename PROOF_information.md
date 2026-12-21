# The information penalty is unbounded, even for three equal piles

[Lean 4 proof](formal/README.md) · [Formalization audit](experiments/lean-audit.md) · [Mathematical audit](experiments/information-audit.md) ·
[Literature and priority assessment](experiments/information-literature.md)

**Machine-verified theorem.** Fix an integer k ≥ 3. Put

    P = 3^k,    q = P − 1,    N = 3q,    M = N/2.

For the ordered target (0,M) in zero-based positions, the exact
full-information and pile-report depths are

    F = 2k + 1,    R = 3k + 1.

Thus R − F = k = ceil(log₃ N) − 1. The [general upper bound](experiments/information-campaign.md#a-general-bound-that-is-attained)
is attained for every k ≥ 3. The number of piles stays fixed. Neither
uneven piles nor a change of rules is required.

| k | Cards | One-based destinations | F | R | Gap |
|---:|---:|---:|---:|---:|---:|
| 3 | 78 | 1 and 40 | 7 | 10 | 3 |
| 4 | 240 | 1 and 121 | 9 | 13 | 4 |
| 5 | 726 | 1 and 364 | 11 | 16 | 5 |
| 6 | 2,184 | 1 and 1,093 | 13 | 19 | 6 |

The key distinction is a pair of cards separated by P or 2P. A
performer who knows their positions can plan for this obstruction.
With pile reports alone, an adversary can keep such a pair possible
**after k rounds**, no matter how the performer gathers.

## 1. Rules and a change of coordinates

Every ordered pair of distinct starting positions must reach the
same specified target at the same fixed time. A round deals cyclically,
placing each new card on top of its pile. A and B report their pile
labels in order. The performer may use the whole history to choose one
common order of the three piles. Full information also discloses both
starting positions. No other moves are allowed.

For a card at x, let a be the rank of its pile, counted from zero on
top. A physical round sends x to aq + q − 1 − floor(x/3). For analysis
we use the **positive row convention**

    x ↦ aq + floor(x/3).

To justify it, use the reflected coordinate N−1−x when an odd number
of rounds remains and the physical coordinate otherwise. Reflection
complements both the residue modulo 3 and the row among q rows.
If the input is reflected the physical rank is a. If the output is
reflected the physical rank is 2−a. Substitution gives the positive
rule in both cases. Reports are just relabeled, the starting domain
is unchanged, and the final coordinates are physical. This works for
either information regime at any fixed horizon.

In positive coordinates, ranks a and b for the two cards can be
realized by one pile order exactly when

    (a = b) ⇔ (x mod 3 = y mod 3).

Indeed the specified partial assignment of piles to ranks then
extends to a permutation. With ranks a₀,…,aₜ₋₁ in chronological order,
write Aₜ = Σ aᵢ3ⁱ for i < t. Induction by division by three gives

    xₜ = floor((x + N Aₜ)/3^t).

## 2. A full-information obstruction

Suppose two positions differ in absolute value by P or 2P. For k
rounds the cards report the same pile as each other, since their
difference before each deal is divisible by three. With a common
rank their difference divides by three each round. After k rounds
they are separated by just one or two places.

But any position z that reaches t in k rounds satisfies

    z ≡ Pt + e  (mod N),   0 ≤ e < P

by the floor formula. For t = 0 or M we have Pt ≡ t because P is
odd. The respective sets of possible starts are contained in
[0,P−1] and [M,M+P−1], with no wrap. The closest points are
M−P+1 = (P−1)/2 > 2 apart. Thus a pair at separation P or 2P
cannot hit the target in 2k rounds, even with full information.

This implies F ≥ 2k+1. In either information regime, a universal
strategy for a shorter time would extend to any longer time by
prepending fixed gathers and ignoring the early reports.

## 3. Delaying the obstruction

Against any report-only policy, start with the full interval of N
positions. For k−1 rounds let both cards report the same label,
choosing a residue with the most representatives in the current
interval. All ordered distinct pairs from those representatives
remain possible. After the policy's gather they form all ordered
distinct pairs in a consecutive interval, because the row map on
one residue preserves consecutiveness. The length after k−1 rounds
is at least ceil(N/3^(k−1)) = 9.

Take any nine consecutive positions there. Some two distinct residues
have the same three row numbers under floor division by three. Indeed,
each residue occurs three times, and their first row numbers take at
most two values. Report those two distinct labels in order on round k.
The row of each card can now be chosen independently from
the same three consecutive values. After any common gather the two
rank values differ by j = 1 or 2 in absolute value. Choose the row
in the later pile to exceed that in the earlier pile by j. The new
separation is

    jq + j = jP.

For each fixed policy this describes a consistent history. Every
surviving pair has an original start obtained by inverting the chosen
permutations, so no mid-game change of cards is needed. Section 2
now excludes success in the remaining 2k rounds, even if the performer
is told both positions immediately after gather k. Therefore R ≥ 3k+1.

## 4. Sufficient condition for the last k+1 rounds

Suppose that after k initial rounds the two positions are u and v.
It suffices to find a sign s in {−1,+1} such that

    w = v + sM,   0 ≤ w < 3P,

and u and w differ in **each** of their k+1 ternary columns, padded
with leading zeroes. This is a sufficient condition only.

Give A rank zero throughout. Give B rank one throughout, except use
rank two on the first of these rounds if s = +1. Initially v and w
have the same residue since 3 divides M. After i ≥ 1 of these rounds,
the positions are

    floor(u/3^i),    M + floor(w/3^i).

For the first step use q = 2M/3 and the chosen sign. For subsequent
steps use q + M/3 = M. At each decision the two current residues
are different by the column condition. Hence the unequal ranks can
always be assigned. After k+1 steps the two quotients vanish.

## 5. Finite-state lemma for the first k rounds

**Lemma.** For every k ≥ 3 and every distinct x,y in [0,N), there
are legal rank words A,B of length k achieving the sufficient
condition in Section 4.

This is the only computer-assisted step. The following derives the
finite check in [information_family.py](information_family.py).
All trits are read low first. The input words x,y have k+1 trits,
the rank words A,B have k. Write

    c = floor((x−3A)/P),     d = floor((y−3B)/P).

Both quotients lie in {−3,…,2}. Since N = 3P−3, the composition
formula gives

    u = 3A+c,    v = 3B+d,    w = 3B+d+sM.

Two observations make the state size independent of k.

1. For i < k, the pile label before round i is trit i of x−3A.
   In the floor formula, N Aᵢ and −3A agree modulo 3^(i+1).
   Thus rank legality can be checked one digit at a time. The same
   argument applies to B. Negative differences use floor quotients
   and remainders in {0,1,2}.
2. M = 3 + 3² + … + 3^k, so the signed contribution to w is zero
   at column zero and s in every later column.

### One candidate state

The state is (c,d,s,bₓ,bᵧ,U,W,E). The first three entries are
guesses to be verified. The b entries are subtraction borrows.
U,W are carries in the sums for u,w. E is whether the next two ranks
must be equal.

At column zero keep precisely the guesses with c mod 3 ≠ d mod 3.
Start both borrows at zero and the carries at floor(c/3), floor(d/3).
Set E according to equality of the input trits x₀,y₀.

At column i from 1 to k, choose a,b for round i−1 with (a=b) ⇔ E.
The next trits of u and w must differ, so reject this choice if
(a+U) mod 3 = (b+W+s) mod 3. Form

    X = xᵢ−a−bₓ,             Y = yᵢ−b−bᵧ,
    U' = floor((a+U)/3),     W' = floor((b+W+s)/3).

The new borrows are [X<0], [Y<0] and the new equality flag is
[X mod 3 = Y mod 3]. On the final column require X=c, Y=d and
U'=W'=0. Indeed the unnormalized final subtraction digits are the
two floor quotients guessed at the start. Zero final carries certify
that both sums lie in [0,3P). Consequently an accepting path gives
precisely the legal prefix and sign required by the lemma.

### All inputs and all lengths

For each input prefix the checker tracks the **set** of its candidate
states. Appending a trit pair takes the union of their successors.
Three flags record whether the inputs have remained identical, and
whether each input separately has only 2s in columns 1 through i.
The latter test excludes exactly the last three values 3P−3, 3P−2,
3P−1 at terminal length. At every possible final column i ≥ 3, for
each of the nine next input pairs that leaves all flags false, the
checker requires at least one accepting choice.

For identical flags it discards a set if another retained set is
contained in it. This is sound because every accepting continuation
of a subset is also one of the superset. Flags evolve solely from
the input. Inductively every actual prefix is covered by a retained
subset with the same flags. Only coverage is needed, since we are
proving existence for **all** inputs.

The retained layer sizes after columns 1 through 13 are

    18, 147, 530, 691, 753, 777, 781, 750, 745, 726, 734, 723, 734.

The full layer after column 13 equals that after column 11. The
program checks exact set equality including flags and candidate
tuples. From column 3 onward the transition and acceptance checks
do not depend on the column number. Repetition therefore covers
every subsequent length by induction. The guard on iterations
raises an error unless repetition is actually established.

## 6. Conclusion

Sections 4 and 5 give F ≤ 2k+1, matching Section 2. To recover the
full-information policy from reports, use k arbitrary fixed gathers.
After each report a possible interval of length L shrinks to at most
ceil(L/3) positions, since the pile is known. At the (k+1)-st report
both positions just before that deal are uniquely known. Use the
first full-information action on that same gather. The total is
k + F = 3k+1, matching Section 3. The penalty is therefore unbounded.

## Reproduction and limits

Run from the repository root with standard Python and assertions enabled.

    python information_family.py
    python information_family_check.py
    python information_adversarial.py
    python -O information_certificate.py

The first command proves finite closure. The second uses the accepting
paths to replay physical deals on all 6,006 ordered starts for k=3
and 20 seeded starts per k for k=4,…,7. It also runs the separate
[single-target solver](information_check.py) on k=3,4, checking both
minimum horizons and replaying report-only strategies on all 6,006
and 57,360 starts respectively. Those tests guard against modeling
mistakes. The all-length conclusion rests on the finite closure and
the mathematical arguments above. This is a computer-assisted proof
with Python checkers. The third command independently checks the
prefix lemma from high digits to low and tests the boundary k=2.
The fourth checks a saved inductive cover without running either
search. The [Lean proof](formal/Information.lean) verifies the physical
deal model, both minima and the unbounded gap. It uses the reverse
automaton from the audit. The kernel checks a reduced cover and the
proof that it suffices at every length. Run `lake build` in `formal/`.
The literature review found no equivalent exact gap in the sources
reviewed. Priority is unresolved.
