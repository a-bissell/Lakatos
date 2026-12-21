# A sharp parity-constrained frontier for edge profiles under one switch

This note gives a proof for all subset sizes, including four. The result is
a mathematical candidate for priority review. It was derived by hand during
the research session. The accompanying script tests it independently.

## What is measured

Let G be a simple undirected graph on N vertices. Replace edges 01 and 23
by absent edges 02 and 13 on four distinct vertices, keeping all other pairs
unchanged. Use delta for the new value minus the old one. Define

    P_k(z) = sum_{|S|=k} z^{e(G[S])},       Q(z) = delta P_k(z)/(z-1)^3.

Take 3 <= k <= N-2, m = N-4, d = k-2 and D = choose(k,2)-3.
Write C(a,b) for binomial coefficients, zero for out-of-range b,
and [j]_z = 1 + z + ... + z^{j-1} with [0]_z = 0.

The quotient is a polynomial of degree at most D. Its evaluations have
direct counting meanings.

* |Q(-1)| is one quarter of the absolute change in the number of k-sets
  with odd edge count, because the total number of k-sets is fixed.
* Q(1) is the change in the sum over k-sets of C(e(G[S]),3).
* The constant coefficient is minus the change in independent k-set
  count. The coefficient at index D is the change in k-clique count.

## The frontier theorem

For s = 0,...,m define

    B(s) = sum_{j odd} C(s,j) C(m-s,d-j)
    H_s(z) = sum_{j=0}^d C(s,j) C(m-s,d-j) [j]_z^2.

The largest possible |Q(-1)| is max_s B(s). For any threshold t between
zero and this maximum, take r to be the **largest** s with B(s) >= t.
No assumption about monotonicity of B is required.

Among switches satisfying |Q(-1)| >= t, **every prefix sum** of the
absolute coefficients of Q is at most the corresponding prefix sum
of H_r. A single graph attains equality for every prefix at once.
The same result holds for the reversed list of coefficients of Q,
with a possibly different graph.

Equivalently, for any nonnegative nonincreasing weights w_0,...,w_D,

    max sum_i w_i |Q_i| = sum_i w_i [z^i] H_r(z).

Here Q_i denotes the coefficient at index i, including any trailing
zeros. In particular this is an exact optimization for every such
weight choice. It does not characterize the entire feasible polytope.

## Proof

Only sets containing exactly two switch terminals can change edge
count. Every three terminals contain one edge of each matching. For
a fixed exterior d-set U, let h be its internal edge count and n_i
the number of its vertices adjacent to terminal i. Summing the two
gains and two losses gives its contribution to delta P_k,

    z^h (z-1) (z^{n_0} - z^{n_3}) (z^{n_2} - z^{n_1}).

Thus division by (z-1)^3 gives a signed translate

    +/- z^{h + min(n_0,n_3) + min(n_2,n_1)} [a]_z [b]_z,

where a = |n_0 - n_3| and b = |n_2 - n_1|. This proves divisibility,
including the zero case. For k > N-2 there is no such U, so the entire
change is zero. For k = 2 the edge count is fixed.

Let A be the exterior vertices adjacent to exactly one of 0 and 3.
Define B similarly for 2 and 1, distinguishing the set B from the
function B(s). Write p = |A intersect U| and q = |B intersect U|.
Then a <= p and a = p modulo two. The same holds for b and q.
At z = -1 a summand has magnitude one only when p and q are both odd.
Consequently |Q(-1)| <= min(B(|A|), B(|B|)). In particular the threshold
forces |A|, |B| <= r.

For a polynomial with nonnegative coefficients let W denote the weighted
coefficient sum. Taking absolute values, applying the triangle inequality,
discarding nonnegative shifts and enlarging both intervals bounds the
contribution of U by W([p]_z [q]_z). Now

    [p]_z^2 + [q]_z^2 - 2 [p]_z [q]_z = ([p]_z - [q]_z)^2

has nonnegative coefficients because the intervals are nested. Thus the
weighted sum is bounded above by the average of W(H_|A|) and W(H_|B|)
after summing over U. Both are at most W(H_r) since enlarging a chosen
exterior support only increases the intersection size for each U.

For equality choose r exterior vertices and join each to exactly 0 and
2. Give all other exterior vertices no terminal neighbors. Use an empty
exterior graph. Then each contribution is [j]_z^2 for j chosen vertices
in U, so Q = H_r and Q(-1) = B(r). This construction for every s also
proves that max_s B(s) is attainable. Reversing the switch negates Q.
Complementing both graphs replaces Q by -z^D Q(1/z) and preserves the
absolute parity statistic, proving the reversed assertion. This ends
the proof.

## Consequences

For 0 <= z <= 1 the sharp maximum of |Q(z)| at threshold t is H_r(z).
For z >= 1 it is z^D H_r(1/z), by reversal. Both follow by taking
geometric weights and using a witness with coefficients of one sign.

* For independent sets or cliques, the sharp absolute change is
  C(m,d) - C(m-r,d). At t = 0 this recovers the previous clique bound.
* For the third binomial moment, and also for the coefficient 1-norm,
  the sharp change or maximum is
  r C(m-1,d-1) + r(r-1) C(m-2,d-2), omitting the second term if d = 1.
  This follows by summing j squared and counting ordered pairs with
  and without repetition.
* For k = 4, B(s) = s(m-s). The largest absolute change in the number
  of odd-edge four-sets is 4 floor(m^2/4). The sharp third-moment
  maximum at threshold t is r(m+r-2). At N = 12 the nondominated
  pairs (|Q(-1)|, |Q(1)|) are (0,112), (7,91), (12,72), (15,55)
  and (16,40).
* For general d the parity-only optimization is a classical binary
  Krawtchouk extremum in disguise. Twice B(s) equals C(m,d) minus
  the coefficient of x^d in (1-x)^s (1+x)^{m-s}. Neither that identity
  nor binomial-moment divisibility alone is a priority claim. The
  candidate contribution is the sharp simultaneous constrained bound.

## Validation

Run `python profile_frontier.py` from the repository root. The
[script](../profile_frontier.py) counts from induced edge masks. It
tests linear and quadratic binomial-moment conservation, divisibility
of the odd-count change by four and exact nondominated pairs for
evaluations at 0, 1/2, 1 and 2. The half evaluation uses integer
scaling by 2^D. For N = 5, 6 and 7 it enumerates respectively 64,
2,048 and 131,072 legal graphs with one fixed switch orientation.
Relabeling covers every switch. For N = 8 through 12 it checks 100
seeded random graphs per size plus all support witnesses and their
complements. For every distinct signed edge histogram it also divides
out the remaining quadratic factor by two cumulative sums, tests every
absolute prefix and suffix bound, and checks simultaneous attainment
for all predicted witness profiles. Every tested size passed.
