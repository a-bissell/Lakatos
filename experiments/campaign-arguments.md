# What the one-move bounds depend on

These arguments were written after the [campaign](campaign.md). The
engine fitted maxima. The reasoning below and the extension to arbitrary
clique size are analysis of its output, outside the fitting grammar.
The proof kernel has not certified these arguments.

## Cards — circular separation

Number positions from zero. For **N = 3m with m ≥ 2**, let d be the
shorter distance between two distinct positions around the circle of
N positions. Let d′ be the new distance after one three-pile round.
The maximum of |d′ − d| over pairs and orders is **m**.

With R the gather rank of a pile, the position map is

    F(p) = m R(p mod 3) + m − 1 − floor(p/3).

For the increase, walk forward d steps from one card to the other,
wrapping around the deck if necessary. The row number floor(p/3)
advances by at most ceil(d/3) modulo m. In the new deck the difference
therefore consists of a multiple of m and a correction of magnitude
at most ceil(d/3), modulo 3m. Every multiple of m has circular distance
at most m from zero. Thus d′ ≤ m + ceil(d/3) ≤ m + d.

For the decrease, the map gives p ≡ −3F(p) − 3 + (p mod 3) modulo N.
Subtract the corresponding identity for the other card. The residue
difference has magnitude at most two, so d ≤ 3d′ + 2. Consequently
d − d′ ≤ (2d + 2)/3 ≤ m + 2/3. The distance change is integral, giving
d − d′ ≤ m.

For equality take positions 0 and N−1 and gather in order (0,1,2).
Their distance rises from 1 to m+1. The restriction m ≥ 2 matters.
With just three cards all distinct pairs have circular distance one.

**Why the agreement theorem alone is insufficient.** In 27 cards,
(8,9) and (0,13) both have no matching ternary columns. The empty
agreement set rotates to itself. Mapping the first pair to the second
would increase distance from 1 to 13, exceeding the bound 9. This is
a deliberately inadmissible transition satisfying the old signature.
The actual position map rules it out. The result uses that existing
map and adds an extremal argument.

## Graphs — triangles, cliques and independent sets

For a legal switch on N vertices, let K(k) count k-vertex cliques.
The sharp maximum absolute change for **k ≥ 3** is

    binomial(N − 4, k − 2).

Use zero when there are fewer than k−2 outside vertices. The engine
observed k = 3 and k = 4. The following argument extends both.

Call the four switch vertices terminals. Before and after the move,
one perfect matching on the terminals is absent. Every three terminals
include an absent edge, so a clique uses at most two terminals.
Only cliques using two terminals can change.

Fix k−2 outside vertices. They contribute nothing unless they form a
clique. If they do, let S be the terminals adjacent to all of them.
The change for this outside set is the number of inserted matching
edges inside S minus the number of removed matching edges inside S.
For |S| below two both counts vanish. For three terminals each matching
contributes one, and for four each contributes two. Only |S| = 2 can
give a difference, whose magnitude is at most one. Summing over outside
sets gives the bound.

It is attained by making all outside vertices a clique and joining each
to exactly the same two terminals forming one removed edge. Every
outside set then loses exactly one clique. Complementation exchanges
inserted and removed edges and carries legal switches to legal switches.
This proves the same bound for independent k-sets.

**Why degree preservation alone is insufficient.** Two disjoint copies
of K6 and a complete bipartite graph K6,6 minus a perfect matching
both have twelve labeled vertices of degree five. Their triangle counts
differ by 40 and their four-clique counts differ by 30. The single-switch
bounds are 8 and 28 respectively. Equal labeled degrees alone permit
both graphs, but one legal switch cannot connect them.

## Other card survivors

For the following arguments N = 3m and m ≥ 3. Ordinary gaps lie between
1 and N−1. Gathering in order (0,2,1) sends positions (0,N−1) to
(m−1,m), attaining both gap bounds and the GCD bound since consecutive
integers have GCD one. For distinct nonnegative positions the GCD ranges
from 1 to N−1, using gcd(0,x) = x.

The lesser position ranges from 0 to N−2, the greater from 1 to N−1.
Sending pile zero last attains the first span on (0,3) and the second
on (0,1). On (0,3) it also takes the product from zero to its largest
possible value (N−1)(N−2).

The same construction sends (0,3) to (N−1,N−2), attaining both sum
bounds. For a same-pile pair the starting sum is at least 3 and the
starting sum of squares at least 9. In the reverse direction, same-pile
starting positions are separated by at least three, so their two largest
possible values are N−1 and N−4. Subtracting at least 1 from either
starting statistic gives no larger change.

For distinct piles the final positions are in different blocks. Their
sum is between m and (N−1)+(2m−1), and their squared sum is between
m² and (N−1)²+(2m−1)². The starting sum ranges from 1 to 2N−3
and squared sum from 1 to (N−1)²+(N−2)². Subtracting the appropriate
endpoints bounds both directions by 2N−6 and 2N²−6N−4 respectively
for m ≥ 3.
