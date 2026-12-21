# Adversarial audit of the unbounded information penalty

**Verdict, 2026-12-21.** I found no mathematical counterexample or
unsound inference in [the theorem](../PROOF_information.md) for k ≥ 3.
The strongest new evidence is a second proof of the finite lemma reading
digits in reverse order, with a [checkable inductive cover](information-cover.json).
The subsequent [Lean proof](../formal/README.md) checks the translation
between physical deals and arithmetic as well as the all-length result.
Independent human review remains open.

One reproducible implementation defect was fixed. The recursive witness
generator raised RecursionError at k=600 on start (0,1). Its replacement
uses an explicit stack. The original closure test does not call the
generator, so the defect did not affect the all-length proof.

## Model and quantifiers

Fix an ordered target T and exact horizon t. Let S be a nonempty set
of possible ordered pairs. For a report o, let S_o be its fiber, and
let g be one of the six common round permutations. Define

    W(0,S)     iff S ⊆ {T}
    W(t+1,S)   iff for every o with S_o nonempty there exists g
                 such that W(t, g(S_o)).

Use all distinct pairs at the root for R, and require W on **each
singleton separately** at the same horizon for F. This recursion is
equivalent to a history-dependent deterministic policy by induction.
Each branch has its own continuation. No current action can depend on
an unobserved position. A fixed gather permutes the full start set, so
universal success persists for every longer horizon. A single known
pair need not have that monotonicity. The lower bounds only use it
for universal success.

## Attempts to break the proof

| Attack | Resolution |
|---|---|
| Reflection changes the information available | At horizon t the input coordinate is reflected iff t is odd. Report j becomes 2−j on those steps. With reflected input use the actual rank a, and with reflected output use 2−a. These are bijections on labels and on actions independent of the hidden positions. The terminal coordinate is physical. |
| Assigning ranks to cards separately permits illegal gathers | A common permutation exists iff equal labels get equal ranks and unequal labels get unequal ranks. This uses both directions of the equivalence. For two cards there is at most one remaining free rank when the labels differ. |
| Signed floor arithmetic or wrapping shortens the separation bound | In k positive rounds z + NA = Pt + e with 0 ≤ e < P. Since P is odd and 2M=N, PM ≡ M modulo N. Both intervals fit inside [0,N). Their minimum distance is (P−1)/2, already 13 at k=3. Starts at separation P exist. |
| The adversary changes starts after seeing a gather | At each common report the fiber contains **all** distinct pairs in one residue class of the surviving interval. The image is the entire distinct-pair set on the new interval. At round k choose two residues with identical rows **before** the action. Every combination of those rows has a preimage. For a fixed policy one bad final combination traces back to a single starting pair with that history. |
| A nine-card interval starts mid-row | Its three residue subsequences each cover three rows. Their first rows take at most two values. Two subsequences have identical row sets whatever the alignment. This works for either direction of the rank difference. |
| The last report costs another gather | With fixed early actions the current interval shrinks by ceiling division. After k gathers its length is at most three. The next report selects at most one pre-deal position in this interval. The first full-information action can still be used on that very gather. |
| The sign choice in the suffix introduces an illegal position | w is an auxiliary integer, not a card. Its range is [0,3P), including N,N+1,N+2. Actual positions remain in the deck because every step is a legal gather. With s=+1, 2q + floor(v/3) = M + floor((v+M)/3). With s=−1 replace 2q by q and +M by −M. The subsequent induction uses M mod 3 = 0. |
| The program guesses future ranks using hidden data | The automaton proves an existential word **for each known pair**. The report-only upper bound invokes it only after localization. Its nondeterminism is never an online information source. |
| The discarded prefixes hide a failure | With the same validity flags, a smaller candidate set is harder. The reverse certificate checks inclusion in this direction explicitly for every transition. Invalid high prefixes are retained because appending a lower non-2 digit may make them valid. |
| Closure is an extrapolation of equal counts | Both searches compare entire layers. The exported certificate bypasses repetition and minimality entirely. Its verifier needs only base coverage, terminal acceptance and closure. |

## Independent arithmetic check

[information_reverse.py](../information_reverse.py) imports neither the
original digit automaton nor the deck simulator. It reads columns k
down to 1, then tests column zero. It shares the mathematical reduction
in Sections 4–5 of the proof. An error in that reduction could affect
both programs. Physical comparisons below address this residual risk.

At a column with input trits x,y choose rank digits a,b from the
preceding round and signed incoming subtraction borrows h,j ∈ {−1,0}.
Put X=x−a+h and Y=y−b+j. At the top, X,Y are the signed quotients
called c,d in the proof. Check X mod 3 ≠ Y mod 3 for column zero of
the intermediate sums. From now on retain just C=floor(X/3) and
D=floor(Y/3) from that top column, since the low-column test only
needs these carries. At a lower column require the outgoing borrows
floor(X/3),floor(Y/3) and residue equality to agree with what the
higher column requested.

For the addition equations guess incoming carries u ∈ {−1,0} and
w ∈ {−1,0,1}. Given required outgoing carries U,W (zero at the top)
and fixed sign s, require

    0 ≤ a + u − 3U ≤ 2,   0 ≤ b + w + s − 3W ≤ 2,

with distinct values. These equations implement Euclidean division
without a signed remainder on the addition side. The carry sets are
closed since a+u is in [−1,2] and b+w+s is in [−2,4].
Pass (C,D,s,h,j,u,w,a=b) down to the next lower column. The equality
bit requires the lower input residues to justify this rank choice.
At the bottom require h=j=0, u=C, w=D and the required equality of
the two original low digits. Thus a complete accepting path supplies
consistent ranks and guesses, column by column.

The flags say whether all high trits read so far are equal and whether
each input has only 2s there. A position is outside the deck exactly
when **all k high trits** are 2. If both positions are valid, differing
low digits must always be covered. Equal low digits must also be covered
when any higher trits differ. These two cases exhaust the nine low pairs.

### A finite invariant suitable for Lean

The reverse layers at depths 11 and 13 coincide. The forward layer
there has 734 members and the reverse layer has 718. Taking a single
cover across all reverse depths from three onward gives 1,127 nodes.
Each node has three flags and a subset of 384 possible states. The
[portable checker](../information_certificate.py) verifies the following
facts from supplied data, without calling either search.

1. For all 729 high prefixes of length three, a same-flag node is
   contained in the computed set.
2. Each node satisfies the terminal test.
3. For every node and every next digit pair, a same-flag node is
   contained in the image. This gives 10,143 subset checks.

Induct on the number of further columns. The transition is a union of
per-state images, hence monotone under inclusion. Flag updates depend
only on the previous flags and the input. Terminal acceptance is
upward closed for identical flags. This proves the all-length claim
without trusting the code that discovered the cover.

In the JSON, nodes store (same, maxX, maxY, mask). Bit i of the hex
mask denotes state i in the lexicographic Cartesian product

    (−1,0) × (−1,0) × (−1,1) × (−1,0) × (−1,0)
           × (−1,0) × (−1,0,1) × (false,true).

The last component varies fastest. Base and step witnesses are
zero-based node indices. Digit pairs are lexicographic from (0,0)
through (2,2). Base words use this order three times, most significant
first. No assumptions about minimality, ordering of nodes, or the
period of the original search are needed.

## Regression and negative controls

* At k=2 the proposed formula predicts F=5, R=7. The independent
  solver returns **F=6, R=7**. Exactly (21,6), (22,7), (23,8) fail
  the prefix criterion on 24 cards. This explains why lowering the
  theorem threshold is unsound. The 24-card top/bottom example in
  the campaign has a different target.
* For k=2,3, all input words, including out-of-range and equal pairs,
  were checked for flag behavior. Direct physical prefix reachability
  into the suffix condition matched the reverse recognizer on all
  552 and 6,006 distinct valid pairs respectively.
* Every maximum-fiber branch against all common gathers at k=3,4,5,6
  led to 12, 48, 156 and 480 distinct final intervals respectively.
  Every interval admits a single pair of reports defeating all six
  possible orders. Both incomplete and terminal-corrupt covers failed.
* The full-information word generator passed 25 boundary tests through
  k=600. Physical word replays passed all 6,006 starts at k=3 and 20
  seeded starts per k from 4 through 7. The separate target solver
  confirmed (7,10) and (9,13), replaying every report-only start at
  k=3 and k=4 including all 57,360 starts at k=4.

Run at the repository root. No third-party packages are needed.

    python information_family.py
    python information_family_check.py
    python information_adversarial.py
    python -O information_certificate.py

Only the last command is intended for optimized Python. For regeneration
use `python information_certificate.py --build`. This rewrites the JSON.

## Original Lean handoff

1. Define ordered positions, reports, common orders and the exact-depth W
   recursion above. Prove equivalence to history policies, the reflection
   lemma and horizon padding before using positive coordinates.
2. Prove the two lower bounds, interval localization and the suffix
   construction independently of any certificate. State the final
   theorem first with exact natural-number depths. Derive the logarithm
   identity from 3^k < N ≤ 3^(k+1).
3. Prove the reverse recognizer's **soundness** by a column invariant
   over signed integers. Completeness is unnecessary for this existential
   upper bound. Use Euclidean division and explicit bounds before any
   conversion to naturals. Keep input length k+1 separate from k ranks.
4. Define a small verified cover checker using finite indices and bitsets.
   Import the JSON as untrusted data. Prove checker success implies
   universality by the three obligations above. Split evaluation into
   independent chunks for kernel checking. Avoid axiomatizing a Python
   result. Check the final theorem's axioms and record the toolchain.

The [implementation](../formal/README.md) uses the recursive winning
predicate directly as the definition of the policy game. Its cover uses
lists of states with explicit witnesses for each transition.
