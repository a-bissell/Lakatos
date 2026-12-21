# Sharp change in clique count under a two-edge switch

For a labeled simple undirected graph G on N ≥ 4 vertices, write Kₖ(G)
for the number of k-element cliques. For 3 ≤ k ≤ N the maximum over
graphs and legal directed two-edge switches G → G′ satisfies

    max |Kₖ(G′) − Kₖ(G)| = choose(N − 4, k − 2).

Both signs are attainable. The right side is zero when k − 2 > N − 4.
The maximum ranges over starting graphs as well as switches. A given
graph need not attain the bound or even admit a legal switch.

## What was synthesized

The [generator](domains/graphs/proof_search.py) received the two deleted
edges and two inserted edges. It computed a signed local clique polynomial
by Boolean inversion, searched for a factorization into signed linear
forms, and searched uniform graph extensions for equality in both
directions. It returned the [certificate](experiments/clique-certificate.json)
with support 4, active rank 2, radius 1 and two witness templates.
It received no target expression, fitted graph data, or witness graphs.
An isolated standard-library run using only the generator and
[switch input](clique_prover.py) reproduced the file byte for byte.

The designer knew the [earlier mathematical argument](experiments/campaign-arguments.md).
The [proof language](experiments/clique-proof-plan.md) supplies the split
into edited and outside vertices, the common-neighborhood representation,
subset counting, and the class of uniform constructions. This is independent
search within that language. It does not demonstrate unaided invention of
the counting argument.

## Proof

### 1. Split a clique into two parts

Relabel the edited vertices T = {0,1,2,3} so the deleted edges are 01
and 23, and the inserted edges are 02 and 13. The latter must initially
be absent. The other two terminal edges, 03 and 12, are unchanged.
The checker verifies that permuting the four labels covers all six
ordered pairs of distinct perfect matchings.

Every k-set has a unique decomposition U ∪ S with U outside T and S
inside T. If U is not a clique, neither graph contributes. Otherwise let
xᵢ be 1 if terminal i is adjacent to every vertex of U, and 0 otherwise.
These bits are unchanged by the switch. For U empty all four bits are 1.

For terminal edge set H define

    P_H(z,x) = sum over cliques S in H of z^|S| · product of xᵢ for i in S.

Include the empty set. For a fixed outside clique U, the coefficient of
degree k − |U| counts exactly its completions into k-cliques. This is a
count of subsets, so no ordering or multiplicity factor is needed.

### 2. The discovered factorization

For each choice of the two untouched edges, the generator found

    P_after − P_before = z² (x₁ − x₂)(x₃ − x₀).

The [checker](domains/graphs/clique_checker.py) independently enumerates
the terminal cliques, expands the polynomial difference and sends the
identity to the repository's exact algebra kernel. Expanding the product
gives the two inserted pair terms minus the two removed terms. All
other powers cancel. Only outside sets of size k − 2 can contribute.
Both differences are in {−1,0,1}, so each such set contributes at most
one in magnitude. The checker tests every contact mask in every branch.

### 3. Sum the signed contributions

Let h₋, h₀, h₊ count the outside (k − 2)-sets contributing −1, 0 and +1.
Put noncliques in h₀. These classes partition all the outside subsets
of this size. Their total B is choose(N − 4, k − 2). The signed change
Δ is h₊ − h₋. The synthesized nonnegative combinations are

    B − Δ = 2h₋ + h₀ ≥ 0
    B + Δ = h₀ + 2h₊ ≥ 0.

The Farkas kernel checks both identities with nonnegative multipliers.
Thus |Δ| ≤ B without assuming independence of the classes.

### 4. Constructions attaining both signs

The search chose to omit 03 and 12. In both templates make the N − 4
outside vertices a clique and begin with edges 01 and 23 on T.

| Desired change | Join every outside vertex to exactly | Contact bits in order 0,1,2,3 |
| --- | --- | --- |
| −B | 0 and 1 | (1,1,0,0) |
| +B | 0 and 2 | (1,0,1,0) |

Apply the same legal switch in each case. Since k ≥ 3, every outside
(k − 2)-set under consideration is nonempty. Its contact bits are
therefore exactly those in the table. The product in step 2 is −1
or +1 respectively for every such set. The checker verifies each mask
and saturation of its corresponding inequality. If no such sets exist,
all three counts are zero and the legal constructions attain zero.
This proves sharpness for the whole stated range. For k = 2 a switch
preserves edge count, so the formula would fail.

## Certification boundary

The proof follows the repository's convention of checked algebra plus
explicit finite-set reasoning. The checker verifies switch coverage,
polynomial identities, contact values, the two aggregate certificates,
the construction parameters, equality substitutions and the index match
to the [frozen conjecture](experiments/clique-model.json). The trusted
reasoning is the unique subset decomposition, interpretation of clique
polynomial coefficients, counting subsets by a binomial coefficient and
the semantics of a uniform extension. These steps are explicit above,
not formalized in a foundational proof assistant.

The [replay harness](proof_clique.py) checks the saved artifact before
importing the generator. It rejects 12 corrupted certificates or targets,
recounts both signed constructions in 154 cases for N = 4 through 14,
and tests a different edit and an unsupported one-sided edit. The finite
checks ground the construction; they are not the proof for arbitrary N.
The [literature review](experiments/clique-provenance.md) derives the
result from a known single-edge recurrence. Exact priority remains open.

## Reproduce

Use the [baseline environment](experiments/README.md) with SymPy.
Run these commands from the repository root.

| Command | Purpose |
| --- | --- |
| `python -S clique_prover.py` | Regenerate the factors and templates without third-party packages |
| `python proof_clique.py` | Verify and replay the [certificate checks](experiments/clique-proof-checks.txt) |
| `python check_all.py --slow` | Run the [combined regression suite](experiments/clique-proof-full.txt) |
