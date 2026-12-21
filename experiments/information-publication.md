# The cost of hidden starts in three-pile shuffles

Final pre-submission literature audit, 21 December 2026.
[Theorem](../PROOF_information.md) · [Explicit policy theorem](../formal/Policy.lean) ·
[Model audit](lean-audit.md) · [Earlier source review](information-literature.md)

## Recommendation

Submit a self-contained research article to **Discrete Mathematics &
Theoretical Computer Science**, Combinatorics section, after human review
and a public preprint. The strongest contribution is an exact extremal
result for a familiar family of permutations. The proof shows why even
optimally chosen early gathers cannot save one more round. Lean makes a
substantial finite part of the argument independently checkable.

**Confidence.** I found no equivalent theorem in the accessible material.
The joint exact result looks plausibly original, with stronger support
than a claim to either component in isolation. The search cannot
establish first discovery. There is direct precedent for several parts
of the argument and an unresolved contemporary manuscript.

## The claim worth defending

Fix k ≥ 3, q = 3^k − 1, N = 3q. Two distinct labeled cards start anywhere
in the deck. Each cyclic deal puts later cards on top. Both pile labels
are reported in order before one common permutation of the piles.
Every start must finish at (0,N/2), zero-based, at a common exact time.

* With the starting positions disclosed, the minimum horizon is 2k+1.
* With only the history of reports, the minimum horizon is 3k+1.
* The difference is k = ⌈log₃ N⌉ − 1. It attains the
  [general localization bound](information-campaign.md#a-general-bound-that-is-attained)
  for every member of this fixed three-pile family.

These are the claims to make positively. Qualify the priority assessment
as a finding from the literature searched. The Lean proof covers this
family. The general bound across arbitrary numbers and sizes of piles
has a separate elementary argument. Avoid saying the entire general
bound has been formalized.

### Why readers outside card magic might care

Here is a short corollary for the introduction. Define H to be the
minimum worst-case number of **ordered report pairs** required to
identify the current positions, counting the initial report. Costs F
and R count **gathers**. Then for this family

    H = k+1,       R = F + H − 1.

Indeed there are N(N−1) possible ordered starts. At depth k there are
at most 9^k transcripts, fewer than N(N−1), since N−1 > 3^k. Stops before
k can be padded. Starts with the same transcript experience the same
permutations and stay distinct, so identifying the current pair needs
at least k+1 reports in the worst case. Conversely, following any one
history, a marginal interval of length L shrinks to length at most
⌈L/3⌉ after a report and its gather. At the (k+1)st report each coordinate
is determined before gathering. This uses only the fact that each branch
chooses one pile order. The last report can therefore serve the first
fully informed gather.

The counting argument proves H, **not** the lower bound on R. A policy
might normally combine identification and steering. Our delay proof
shows that after k gathers some consistent pair cannot succeed in
exactly 2k further gathers, even if its positions are then disclosed.
The universal padding argument excludes shorter universal
horizons. One should not infer monotonicity for a single start.
The H formulation is a paper-level deduction, not a separately
machine-checked theorem or a priority claim about homing.

## What could preempt the result?

I tested the full-information and feedback halves separately. A paper
could contain the first under a different description without discussing
magic. In positive coordinates the **reverse** moves send jq+i to
3i+τ(j). Thus F is the first exact length at which the forward orbit from
one specified ordered pair covers all ordered distinct pairs. A shortest
path bound needs an argument for exact lengths. A diameter over all
sources, or generation of a group, is a different assertion. Reversing
the arrows does not in general reverse a report policy.

| Source and access | Strongest overlap | What remains beyond it |
|---|---|---|
| Diaconis and Graham, [The Solutions to Elmsley's Problem, §6](https://fanchung.ucsd.edu/ron/papers/07_01_elmsley_old.pdf), also [author-hosted version](https://fanchung.ucsd.edu/ron/papers/pre_elmsley.pdf) | They explicitly raise shortest placement of two cards. Separately they propose three-pile dealing with two pickup orders. This corrects the earlier impression that their relevance stopped at one card. | Their remarks do not impose our six orders, common exact horizon and report-only comparison together. Avoid claiming to have posed the two-card problem or solved their general question. |
| Huang et al., [Card Dealing Math, Theorems 52–53, pp. 34–35](https://arxiv.org/pdf/2509.11395#page=34) | A prepared selection and marker stay together under repeated deals while separation divides by the radix. For b=3 the initial separation in Theorem 53 is twice a power of three, directly overlapping one of our bad gaps. | The use here is adversarial. Force either gap despite the chosen ranks, then exploit the incompatibility with the two target windows. Do not claim the contraction observation itself. |
| Xia, Zhang, Zhang and Zhu, [A complete classification of shuffle groups, eq. (1), Theorem 1.4](https://doi.org/10.1017/fms.2024.121) | Their inverse generators are exactly our positive actions. Two-transitivity applies because q is not a power of three. Even common finite horizons follow by routing via the pair (0,N−1), which has a loop, and then localizing. | The group result supplies no sharp length or adversarial cost. The finite-horizon deduction is explained in the [previous review](information-literature.md#what-already-follows-from-shuffle-groups). |
| Marsh, [Cyclic Shuffle Groups, §4](https://arxiv.org/pdf/2608.12526#page=6), and Zhang, [The last patch, Theorem 1.2](https://arxiv.org/pdf/2307.15012#page=3) | Marsh has a logarithmic directed diameter for an auxiliary digit graph. Zhang addresses the remaining case of three piles with size divisible by three. | The auxiliary graph has two vertices for three piles. Our pair graph has N(N−1). Our pile size is 2 modulo 3. |
| [Van Cott and Wang, Unshuffling a deck of cards, §3](https://arxiv.org/pdf/2302.03579#page=7) | Two-pile unshuffling, position control and older work on swaps, including special power decks where a single movement forces a swap. | A constrained swap and a prescribed ordered target for all starts have different quantifiers. No report-depth formula located. |
| Pérez Buendía, [Dos cartas](https://www.cimat.mx/~rogelio.perez/media/divulgacion/dos-cartas-applet.html) and [CV](https://www.cimat.mx/~rogelio.perez/cv/), indexed text only | The 27-card coincidence pattern and three classes of pairs directly overlap a neighboring repository result. The CV still describes a companion article in preparation. | A power deck has an agreement obstruction. The public description does not resolve non-power decks or optimal feedback costs. This is the most important outstanding author inquiry. |
| [Gergonne, pp. 281–283](https://www.numdam.org/item/AMPA_1813-1814__4__276_1.pdf#page=9), [specialist magic evidence](magic-originals.md) | Multiple spectators, tracking and prescribed positions have long precedents. Scarne's preview restricts both choices to the center pile. The Plants material concerns a single force. | A routine can anticipate a method. A restricted-start performance alone does not prove universal optimality. The complete Scarne solution remains unverified. |
| Yenigün, Yevtushenko and Kushik, [adaptive synchronizing experiments for deterministic FSMs](https://doi.org/10.1016/j.ipl.2017.07.001), abstract and highlights, and [Kushik–Yevtushenko on homing](https://arxiv.org/abs/1504.02444) | Steering to a designated state by adaptive experiments and identifying the current state are established problems. | The card model has a free first observation, invertible actions and one fixed terminal depth. The available descriptions do not give these sharp costs. The deterministic paper's full text was unavailable. |

The main candidate proof contributions are the **combination** of a
target-window obstruction with a report fiber chosen before the gather,
and the **specific** signed-carry construction yielding the matching
full-information upper bound. Antichain pruning, digit automata, belief
recursions and kernel checking are established techniques. See the
[method references](information-literature.md#proof-methods-and-claim-scope).
Avoid a general claim that the price of partial information was unknown,
or that one has determined the diameter of the whole shuffle group.

## Venue decision

1. **DMTCS, Combinatorics.** The [scope](https://dmtcs.episciences.org/en/about)
   includes combinatorics, algorithms and lower bounds. It is free to
   authors and readers. A useful adjacent precedent is [Fixed Point
   Homing Shuffles](https://dmtcs.episciences.org/articles/16099), a
   special-issue paper on worst-case convergence for different maps.
   The editorial risk is a result perceived as one contrived deck size
   formula. Lead with the sharp cost of observation, present the general
   bound and explain why this family defeats every early policy.
   [Author instructions](https://dmtcs.episciences.org/en/for-authors)
   require a public preprint in a supported archive, currently arXiv or
   HAL, and a self-contained paper. The [ethical charter](https://dmtcs.episciences.org/en/ethical-charter)
   explicitly covers AI contributions to the mathematics. Include the
   tools and affected parts in an end disclosure. Human authors must
   fully understand and check the proofs and take responsibility for
   the references, originality and text. Describe actual discovery,
   proof development, code, formalization and review assistance.
2. **INTEGERS** if the paper emphasizes ternary arithmetic and combinatorics.
   Its [scope](https://math.colgate.edu/~integers/) favors the intersection
   with number theory. Do not assume that a one-performer feedback game
   belongs in its combinatorial games section. [Submission rules](https://math.colgate.edu/~integers/submit.html)
   require human-authored wording throughout, an end declaration of AI
   support where applicable and confirmation on submission. The material
   in this review is research guidance, not copy for that journal.
3. **Recreational Mathematics Magazine** for a more accessible presentation.
   [Its stated remit](https://reference-global.com/journal/RMM) explicitly
   includes mathematical magic and algorithms. Keep the 78-card example
   central and ask about the technical appendix and AI use before choosing
   this route. These are alternative destinations for one paper.

**Two tempting options to defer.** [Mathematics Magazine](https://maa.org/publication/mathematics-magazine/)
has a [direct Gergonne precedent](https://doi.org/10.4169/002557010X479983).
Its broad undergraduate audience makes the certificate a challenge.
More importantly, [Taylor & Francis guidance](https://authorservices.taylorandfrancis.com/editorial-policies/using-ai-in-your-research-and-manuscript-preparations/)
limits AI involvement in forming arguments and interpreting reviews.
Seek editorial clarification about the actual workflow before pursuing
it. The [Electronic Journal of Combinatorics submission page](https://www.combinatorics.org/ojs/index.php/eljc/about/submissions)
displayed a closure notice when checked. It also specifies human rewriting
and verification of AI-derived proofs. Recheck status before considering it.

## Search limits and next steps

The follow-up used public web and arXiv full-text discovery, followed by
primary-source checks. Search terms included Elmsley with two cards,
shortest shuffling sequences, unshuffles, directed shuffle diameters,
ordered pairs, adaptive synchronization to a designated state, homing
and transfer lengths, and Gergonne variants in English, French, German
and Spanish. I checked references in Van Cott–Wang, the closing discussion
in two Diaconis–Graham files, and the published Xia et al. theorem.
Cambridge's cited-by display supplied no Crossref data. No conclusion
about citation counts follows. There was no subscription MathSciNet,
zbMATH citation-graph or complete specialist archive review. No author
or editor was contacted.

Before submission, ask Pérez Buendía whether the companion manuscript
handles non-power deck sizes, exact universal placement or comparison
of disclosed and hidden starts. Ask for a dated citable version. Seek
the deterministic FSM article through a library and check for a
length theorem that implies sharpness with an initial observation.
Have a human reader independently check the source comparisons and
the mathematical argument. Archive a versioned Lean build, generator
and certificate with the preprint. Include a short human-readable
checker specification and a worked transition in the paper so that a
referee can assess the proof without reading generated code.
