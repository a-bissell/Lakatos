# Pile reports can cost more than one round

**Follow-up.** The [infinite-family proof](../PROOF_information.md)
establishes gaps of every size k ≥ 3 on 3^(k+1)−3 cards with three piles.

**Refuted.** On 14 cards with three piles, sending A to position 4 and
B to position 11 takes four rounds with known positions and six with
only pile reports. Even the original top-and-bottom effect has a gap
of two on 24 cards and three on 82 cards.

## Rules and independently checked examples

Use [t16](../tricks/t16_double_reveal.py) rules throughout. A and B
start at any ordered pair of distinct positions. Each round deals
cyclically, newest card on top of each pile. Both spectators report
their pile labels in order before the performer chooses one common
permutation of the piles. The performer remembers the entire history.
Full information additionally gives the starting positions. The target
is public. Success means every start reaches it at the same fixed
horizon. No cuts, extra observations or stopping early.

Positions in the table and CSV count from **one**. The code and the
short obstruction below count from **zero**. All examples use three piles.
F and R are the minimum full-information and report-only depths.

| Cards | A, B targets | F | R | Gap | Starts replayed |
|---:|---:|---:|---:|---:|---:|
| 14 | 4, 11 | 4 | 6 | 2 | 182 |
| 24 | 1, 24 | 5 | 7 | 2 | 552 |
| 25 | 1, 25 | 5 | 7 | 2 | 600 |
| 52 | 1, 52 | 7 | 8 | 1 | 2,652 |
| 52 | 11, 20 | 6 | 8 | 2 | 2,652 |
| 73 | 3, 27 | 8 | 11 | 3 | 5,256 |
| 82 | 1, 82 | 8 | 11 | 3 | 6,642 |

The target matters even with the same 52 cards. Of 2,652 ordered
targets, 306 have gap zero, 1,678 have gap one and 668 have gap two.
The 24-card result uses three piles of eight. Unequal pile lengths
are unnecessary for the failure.

## Why five rounds fail on 14 cards

For target (3,10), let B₀ contain just the target. Bₖ₊₁ is the union of
the inverse images of Bₖ under the six common gathers following a deal.
The sizes are 1, 6, 36, 124, 182. This proves F = 4.

Suppose the first report is (0,1). In the table, each order lists
the piles from top to bottom. For each possible first order, the listed
starts are indistinguishable at the first **and** second decisions.

| First order | Second report | Possible starts |
|---|---|---|
| 012 | (0,0) | (3,1), (12,1) |
| 021 | (1,1) | (0,1), (0,10) |
| 102 | (0,1) | (0,10), (9,1) |
| 120 | (1,0) | (0,4), (0,13), (9,4) |
| 201 | (1,1) | (12,1), (12,10) |
| 210 | (1,2) | (0,1), (9,1) |

For every row and every second gather, at least one resulting pair falls
outside B₃. For example, after 012 the first start can still succeed
only with second order 102 or 201. The second start requires one of
the other four. The [independent checker](../information_check.py)
tests all 36 first/second choices. Thus even revealing both positions
after the second gather cannot rescue five rounds. A losing start can
be chosen before play because a fixed policy makes the same two decisions
on each row. A shorter winning policy would also win at five by
prepending arbitrary gathers and ignoring the corresponding reports.

## A general bound that is attained

Let h be the smallest integer with b^h ≥ N. For b ≥ 2 and N ≥ b,
whenever F is finite,

    F ≤ R ≤ F + h − 1.

Full information can simulate the report-only performer. For the other
direction, choose a fixed gather for the first h−1 rounds. Each card's
possible positions start in an interval of length N. A report restricts
an interval of length L to one residue modulo b. The eligible positions
map to consecutive positions in the reported pile, at most ceil(L/b)
of them. Reversal preserves contiguity and gathering translates this
interval. One may track each card separately, ignoring distinctness.
After h reports there is at most one possibility for each. Crucially,
the h-th report arrives **before** its gather. The performer now knows
both pre-deal positions and can use that gather as the first of the F
full-information actions. This proves the upper bound and supplies a
six-round strategy on 14 cards without a large policy table.

The 14-, 24-, 25- and 73-card examples attain this bound. Thus universal
full-information reachability always implies finite report-only
reachability in this model. The data do not establish an unbounded gap
or that three is a universal maximum.

## Search and verification

[Campaign CSV](information-campaign.csv) covers every ordered target for
2 ≤ N ≤ 32, 2 ≤ b ≤ min(5,N), then b = 3 through N = 100. The larger
three-pile extension was exploratory, following the first hits. Each
search stops at universal success for every target, an unchanged vector
of reachable targets, or depth 24. Blanks indicate no success recorded
within that search. The first maximum-gap witness in lexicographic
order is included per configuration.

| Piles | Configurations | Gap 0 | Gap 1 | Gap 2 | Gap 3 |
|---:|---:|---:|---:|---:|---:|
| 2 | 31 | 2 | 0 | 0 | 0 |
| 3 | 98 | 36,314 | 192,048 | 85,294 | 12,388 |
| 4 | 29 | 6,502 | 4,162 | 0 | 0 |
| 5 | 28 | 7,748 | 2,544 | 0 | 0 |
| Total | 186 | 50,566 | 198,754 | 85,294 | 12,388 |

Of 366,006 configuration/target cases, 347,002 returned both minima
and 19,004 returned neither within the search. The latter are excluded
from gap counts. The 97,682 violations include both orientations of
each target. These counts are exhaustive on the stated grid and are
not a sampling estimate. Four and five piles had a shorter search range.

The [campaign](../information_campaign.py) computes a bitset of winning
targets for each possible set S of current ordered positions. At depth
zero a singleton wins only its own target, and a larger set wins none.
Partition S by report, take the union of winning targets over common
gathers within each class, then intersect over classes. This allows
distinct policies for different targets. The all-start set gives the
report-only result. Intersecting the singleton results gives full
information. Comparing complete consecutive vectors is safe because
the update depends only on the previous vector.

The independent checker instead uses arithmetic pile-end offsets,
single-target backward reachability and a recursive policy search.
It verifies failure at R−1 even with an early position reveal, then
replays a report-only policy at R for every start using physical decks
in [deck_sim](../deck_sim.py). It checks that identical report histories
always select the same action. The seven cases above were checked this
way. The overall grid uses the bitset solver only.

Run from the repository root with assertions enabled. The campaign
prints CSV to standard output.

    python information_campaign.py
    python information_check.py
