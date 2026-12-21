# Phase 6 proof protocol

Test whether a bounded search can synthesize a sharp signed change
bound for clique counts from a local graph edit. Give the generator
only two sets of edges, one deleted and one inserted. No prior graph
measurements, target expression, offsets, recurrence, extremal examples
or proof text may enter the generator. Compare with the frozen expression
only in the verifier. The experiment designer has seen the earlier argument.

Supplied proof language:

1. Split a counted vertex subset into its intersection with the edited
   vertices and its outside part. Enumerate the untouched edges within
   the edited vertices. Use bits recording which edited vertices are
   adjacent to the entire outside part.
2. Learn the multilinear local count difference from Boolean evaluations.
   Search for a product of signed linear forms. Require a common bound
   with one active intersection size. A sum over outside subsets is
   bounded by their number times the local bound.
3. Search for homogeneous extensions with either all or no outside
   edges and any shared neighborhood on the edited vertices. Require
   both signs and a single construction per sign for all admissible sizes.
4. Independently check polynomial identities, branch coverage, signed
   inequalities, counting indices, both constructions and the frozen
   target. Test invalid certificates and cross-check actual graphs.

This is proof search inside a supplied combinatorial reduction. State
which reductions the verifier trusts. Distinguish repository-level
certificates from fully formal proofs and from literature novelty.
