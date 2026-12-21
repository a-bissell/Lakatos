# Prior work on the exact cost of pile reports

**Follow-up.** See the [final prior-art and venue review](information-publication.md)
for two additional overlaps, a sharper claim and submission guidance.

Reviewed 2026-12-21. [Theorem](../PROOF_information.md) ·
[Correctness audit](information-audit.md) · [Specialist magic sources](magic-originals.md)

**Assessment.** The strongest candidate for originality is the exact
separation for a specific family of common three-pile actions. I found
no match to the two depth formulas or the adversarial delay argument.
There is substantial prior art for controlling several cards, for the
27-card agreement condition, for eventual reachability on the new
family, and for the algorithms used to certify the result. Publication
priority remains open. An especially relevant contemporary author
reports an article in preparation.

## Criteria for an equivalent result

Take N = 3(3^k−1), k ≥ 3. Choose an ordered pair of distinct starting
positions and aim at (0,N/2), counting from zero. Each step is an
inverse three-way perfect shuffle with an arbitrary common pile
permutation, up to the time-dependent reflection in the proof. The
reported symbols are the two residues modulo three, known before the
current gather. Compare two guarantees at a **common exact time**.

* F allows a separate word for each known start. Equivalently, every
  pair can reach the target in exactly F directed steps.
* R requires one policy that assigns the same action to indistinguishable
  histories. Every initial pair must be at the same ordered target at R.

I counted an equivalent statement in either direction of the shuffle
if the direction of paths, the timing of observations and the quantifiers
translate. For F, the reverse graph gives a single source reaching all
pairs at an exact length. Reversing an adaptive policy is not a valid
automatic translation for R. A shortest word for a single start, a
variable stopping time, a subgroup orbit or an average over shuffles
does not determine these two numbers.

## The closest card and shuffle sources

### A direct match for a neighboring result

Rogelio Pérez Buendía's [Dos cartas](https://www.cimat.mx/~rogelio.perez/media/divulgacion/dos-cartas-applet.html),
especially Act 3, presents the exact ternary agreement-pattern test
for simultaneous placement of two cards on 27 cards after three rounds.
The indexed text also gives the 162, 324 and 216 counts by number of
matching columns. This is direct overlap with the repository's
[27-card application](../PROOF_conservation.md) and sufficiency
discussion. The [software catalog](https://www.cimat.mx/~rogelio.perez/desarrollo-tecnologico/)
and [CV](https://www.cimat.mx/~rogelio.perez/cv/) identify a companion
article in preparation under *Dos cartas a la vez* (2026).
I examined indexed Spanish text. The direct applet fetch failed,
and I did not see the article. I cannot establish who obtained this
result first or what the article will cover.

The distinction matters. On 27 cards the agreement classes prevent
universal targeting. The present theorem uses 78, 240, 726, … cards
where all pairs are controllable. The applet text does not state a
comparison between minimum depths with known and hidden starts. This
is the most important unresolved author lead before submission.

### Earlier dealing and optimal placement

* Gergonne, [Recherches sur un tour de cartes](https://www.numdam.org/item/AMPA_1813-1814__4__276_1.pdf#page=9),
  pp. 281–283 (1813–14), explicitly considers a named destination and,
  separately, tracking several people's selections through the same
  gathers. Multi-spectator tracking is historical.
* [Ball, pp. 118–119](https://dev.gutenberg.org/files/26839/26839-pdf.pdf#page=134)
  attributes prescribed-position dealing on rectangular arrays to
  Hudson and [Dickson](https://doi.org/10.1090/S0002-9904-1895-00277-3).
  [Deb, §3](https://arxiv.org/pdf/1809.04072#page=8) studies a fixed
  stack rank. [A Single Diagram, figs. 2.4 and 2.8–9](https://www.cs.umb.edu/~eb/sam/gergonne/MATHMAG-D-20-00137_reviewer.pdf#page=6)
  illustrates target-dependent digit schedules. These works motivate
  the rank arithmetic for one card. Two simultaneous ranks must
  preserve equality of the current pile labels at every step.
* [Scarne in Verbatim 10, p. 145](https://askalexander.org/display/72831/Verbatim/29)
  restricts both mental selections to the center pile in the public
  preview. [Plants, Genii 71(7), p. 30](https://askalexander.org/display/37354/Genii/30)
  uses a 27-card packet for a single selection. The [originals review](magic-originals.md)
  records exact access limits and the Britland lead. No inference
  about uninspected pages is needed here.
* Diaconis and Graham, [The Solutions to Elmsley's Problem](https://fanchung.ucsd.edu/ron/papers/pre_elmsley.pdf),
  pp. 1–3, address shortest perfect-shuffle sequences for one card with
  given positions. Their closing discussion also explicitly proposes
  shortest two-card placement and separately discusses three piles.
  Two hands, one known card and per-start shortest paths differ from
  the uniform pair horizon and the report-only policy.

### What already follows from shuffle groups

[Diaconis, Graham and Kantor](https://pages.uoregon.edu/kantor/PAPERS/PerfectShuffles.pdf)
give the classical two-pile setting. [Amarra, Morgan and Praeger,
Theorem 1.2](https://arxiv.org/pdf/1908.05128#page=3) restate Medvedoff
and Morrison's power-deck product action. That structure explains
agreement rotation. It does not apply directly to q = 3^k−1.

The strongest overlap for the actual family is Xia, Zhang, Zhang and
Zhu, [A complete classification of shuffle groups](https://arxiv.org/pdf/2304.01037#page=3),
equation (1) and Theorems 1.3–1.4. Their pile count is 3 and their
pile size is our q. Their shuffle maps row i in packet j to 3i+τ(j).
Its inverse sends a position z to q τ⁻¹(z mod 3) + floor(z/3).
That is exactly our positive action. Since q is not a power of three,
Theorem 1.4 implies two-transitivity.

In fact one can deduce more than mere orbit membership. In a finite
permutation group the inverse of each generator is a positive power,
so every ordered pair reaches every other by a directed word. In
positive coordinates the order 012 fixes (0,N−1). Route each start to
that pair, wait there to equalize arrival times, then follow a fixed
word to the chosen target. This proves a common finite F. Localization
then gives finite R. This deduction is ours from the group theorem.
It yields neither the value 2k+1 nor a lower bound on R−F.

Benjamin Marsh's 2026 preprint [Cyclic Shuffle Groups](https://arxiv.org/pdf/2608.12526#page=2),
Theorems 1.2–1.3, even obtains two-transitivity with cyclic pile
permutations. Its [Lemma 4.2](https://arxiv.org/pdf/2608.12526#page=6)
contains a logarithmic directed diameter bound. The vertices there
are nonzero pile digits. For three piles that graph has only two
vertices, whereas our graph has N(N−1) ordered pairs. This apparent
match does not bound the required number of common gathers.

## Information and control literature

The machine has N(N−1) states, six permutation inputs, and at most
nine reported symbols. The hidden state is chosen once. Evolution
thereafter is deterministic. An initial report and then the report
of the successor after each action model the timing. The terminal
report is immaterial. That timing accounts for one saved round.

| Prior result | Relevant overlap | Boundary |
|---|---|---|
| [Volkov, Synchronization of finite automata, Definition 1.1](https://www.mathnet.ru/php/archive.phtml?jrnid=rm&option_lang=eng&paperid=10005&wshow=paper) | A reset word takes all starts to one state | No fixed word of permutations merges distinct starts. Feedback changes the problem. |
| [Kushik and Yevtushenko, Adaptive Homing is in P](https://arxiv.org/pdf/1504.02444) | Infer the current state from observed behavior | Knowing the pair does not place it at the target. Localization followed by control is a standard decomposition. |
| [Yenigün, Yevtushenko and Kushik, Information Processing Letters, 2017](https://doi.org/10.1016/j.ipl.2017.07.001) | Adaptive synchronization to a designated state is particularly close to R | The indexed abstract/highlights cover existence and synthesis complexity for finite-state machines. They do not give our structured exact horizons. Full text was not available in this pass. |
| [Bonet and Geffner, Planning with Incomplete Information](https://cdn.aaai.org/AIPS/2000/AIPS00-006.pdf) and [Chatterjee et al., Algorithms for Omega-Regular Games with Imperfect Information](https://arxiv.org/pdf/0706.2619) | Planning on possible-state sets and observation-based strategies | The belief recursion is established machinery. Our lower bound uses a particular arithmetic history, with no adversarial state changes after initialization. |
| [Doyen, Stochastic Games with Synchronizing Objectives](https://lsv.ens-paris-saclay.fr/~doyen/papers/Stochastic_Games_with_Synchronizing_Objectives.pdf) | Concentration at a common time is a known objective | Full-support initial distributions with deterministic motion can encode all-start success. Distribution objectives alone do not enforce the ordered residue observations. |

For a permutation system a successful report history must isolate a
single starting pair. Two surviving starts undergoing one common word
remain distinct. That necessary condition alone does not prove that
the cost of locating the pair adds to the cost of control. Early
actions might achieve both. The specific contribution of the delay
lemma is to defeat **every** early action using one observation fiber.

## Proof methods and claim scope

[Mousavi, Automatic Theorem Proving in Walnut](https://arxiv.org/pdf/1603.06017)
illustrates digit-automaton proofs. [De Wulf, Doyen, Henzinger and
Raskin, Antichains](https://lsv.ens-paris-saclay.fr/~doyen/papers/antichains-universality-cav06.pdf)
develop antichain-based universality checking. These are precedents for
the method. The application-specific content is the signed carry
reduction, the separation obstruction, and its adversarial delay.

**Suggested paper claim.** For N = 3(3^k−1), k ≥ 3, and ordered
zero-based target (0,N/2), we prove exact universal depths 2k+1 with
known positions and 3k+1 with ordered pre-gather pile reports. This
attains the localization upper bound for the cost of hidden starts.

Avoid broad claims of the first simultaneous card placement, first
unbounded cost of incomplete information, first optimal shuffle
algorithm, or first adaptive synchronizing experiment. The literature
supports treating the exact family as a plausible original contribution.
It does not establish priority.

## Search record and gaps

The audit used public web and arXiv literature searches, followed
theorems and references within the primary texts, and revisited the
[specialist search record](magic-literature.md). Representative queries
that distinguish the strands were

* `"problema" pilas Gergonne dos cartas simultáneamente posiciones dos espectadores truco matemático`
* `"Dos cartas a la vez" "Gergonne" Pérez Buendía`
* `"Gergonne" cartes plusieurs personnes rang cartes simultanément`
* `"Gergonne" "two spectators" card trick piles simultaneous multiple cards targeting positions`
* `"perfect shuffles" "two cards" shuffle to position`
* `"shuffle groups" "diameter" shuffling cards k-way shortest algorithm directed diameter`
* `"adaptive synchronizing experiments for deterministic FSMs" author DOI`
* `"adaptive synchronizing" length upper bounds homing sequence shortest distance designated state`
* `"antichains" automata universality inclusion De Wulf Doyen`

Searches for 78 cards, ordered pairs, inverse shuffles, and directed
diameter also returned unrelated tarot, geometry, random mixing and
network-routing material. I screened for a common order applied to both
cards at each step. I did not conduct a subscription citation-index
search, access the on-site Scarne pages, or contact authors. Before a
priority claim, the highest-value further check is the scope and dating
of Pérez Buendía's companion article, followed by citation tracing from
Xia et al. and the adaptive synchronization paper.
