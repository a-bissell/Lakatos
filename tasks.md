# Task queue — ENGINE TRACK (novel-finding engine)

Goal: automate the loop that sessions 5-11 executed by hand
(rediscover -> mutate -> compose -> synthesize -> notice structure ->
closed form -> escalate -> frontier), with the guardrails live. Ordered so
every piece is exercised against real library content before the
generator runs.

## Current work

The [Phase 5 campaigns](experiments/campaign.md) compared sharp changes
under a single move. [Phase 6](experiments/clique-discovery.md) recovered
and tested the higher-clique relationship on previously unseen graphs.
The [clique certificate](PROOF_clique.md) covers the upper bound and
both signed constructions. The [provenance review](experiments/clique-provenance.md)
found a known-family corollary. Any future library entry should cite
the single-edge recurrence and avoid an originality claim.
The [graph oracle](experiments/clique-corollary.md) derives the sharp
bound from that recurrence and records a checked corollary match.
The [selection experiment](experiments/clique-selection.md) tested
alternative theorems, order changes, removal and ties.
The [linear composer](experiments/triple-composition.md) proved the
sharp one-edge triple bound and checked all four induced triple counts.
The [originality campaign](experiments/originality-campaign.md) records
three research candidates. The strongest lead is the switch-to-MaxCut
identity and sharp irregularity gap. Keep priority claims open until
the hypotheses and proofs have had independent external review.

Phase 1 is complete. See the [baseline and script review](experiments/README.md).
The [three-card experiment](experiments/triples.md) found
a corollary of the pair theorem. The [oracle and aggregate experiments](experiments/consequences.md)
now recognize that dependency and cover weighted and modular quantities.
The [multi-round experiment](experiments/multiround.md) found shorter periods
and a structural limit for arbitrary gathers. The [restricted gather search](experiments/restricted.md)
met the Phase 2 exit criterion. The [Phase 3 repair ledger](experiments/repair.md)
recovered all four restrictions on 16 cards and confirmed them on 64.
The [reset experiment](experiments/reset-repair.md) now reports valid
orders omitted by a narrower fit and detects the subgroup vocabulary limit.
The [expansion experiment](experiments/expansion.md) recovered the two-cycle
reset rule from simulator queries. The [cross-radix test](experiments/radix-transfer.md)
transferred the frozen rule to three, five and six piles without refitting.
The [experiment selector](experiments/active-reset.md) distinguished two
and six competing representations using minimum-cost reset tests.
An open extension is to route inconclusive results back into vocabulary
expansion when none of the proposed experiments can separate the candidates.
See the [roadmap](ROADMAP.md) for the remaining experiments.

## Historical engine queue and remaining coverage

1. HARNESS — DONE. deck_sim.py has make_packet and deck_factory.
   tricks/t24_abstract_packets.py verifies the general-b law beyond
   52 cards, including (b, N, r) = (8,64,3) and (9,81,3).
2. ORACLE — DONE. library_known_audit.py checks LibraryTargeting on
   t18–t23 across 52 cards × 52 targets per routine, with t22 at b=5.
   Both t16 and t17 route onward. Retain t15, t3 and reversal as controls.
3. ~~CONJECTURE FORMER~~ DONE (session 13, former.py +
   former_acceptance.py + t25): black-box map extraction, exact
   rational fits, model trees over atom comparisons, auto battery,
   model-based planner. Acceptance 6/6 — general-b law re-derived
   unaided (no-hints guard enforced mechanically); first attempt
   REFUTED by own battery (q0-pocket overfit), fixed via two-pass
   extraction + grid diversity.
4. ~~REFUTER: automation~~ DONE (session 14, refuter_auto.py +
   refuter_battery.py + refute() grading upgrade): schedules derived
   from parameter signatures (floor probes, multi-anchor walks,
   envelope-edge bisection, no-silent-caps reports); 6 library entries
   -> Conjecture objects; whole-library ladder 7/7, 3.67M cases, 101s,
   all envelopes extended. Laundering demo: curated adversary stamps a
   false ROBUST, derived schedule refutes at a floor probe.
5. ~~INTEGRATION LOOP~~ DONE (session 14, engine.py): pipeline chained
   with candidate-atomic budgets (every skip named), suppressed-log
   drift metric, 8 dispositions, dry-run-as-acceptance 9/9. First
   autonomous product: Mongean position law (SURVIVOR, envelope
   N=1500). Generator slot is an interface awaiting item 6.
6. ~~GENERATOR v1~~ DONE (session 14, generator.py): round-position-law
   schema over existing ops, oracle-ignorant emission, extensional
   dedup; metric met 11/11 — 6/9 suppressed across 3 families, 2
   NOT_MATCHED survivors at ROBUST (reversed-rest pickup laws b=3/4,
   envelopes N>5,000), cut-then-deal honestly refused. Engine gained
   the bounded repair loop; derive_schedule gained residue probes.
   v2 backlog: more schemas (targets, multi-card, shuffle classes,
   impossibility probes); grammar v2 for floor((x-k)/b) families
   (cut compositions).
7. ~~PROVENANCE~~ DONE (session 15, PROVENANCE.md +
   provenance_audit.py): 9 dated records (12 queries, 4 fetches, 21
   sources) covering 17 entries; audit enforces coverage, verdict
   vocabulary (KNOWN / KNOWN-FAMILY / NOT-FOUND), KNOWN-acknowledgment,
   and no stale tags — mechanically, with unit checks for 7 failure
   modes. Headline: Mongean law is a REDISCOVERY (Monge 1773) — entry
   corrected; uneven-radix family (t19-t23) and reversed-rest laws
   scoped KNOWN-FAMILY (even-N slice charted, uneven-N forms not
   found); two-card shared-gather NOT-FOUND (strongest candidates).
   Known limit: web search only; magic-literature databases and
   paywalled journals not consulted.
8. ~~PROOF STEP~~ DONE (session 15, PROOF.md + proof.py): general-b
   law proven over the whole hypothesis region (b >= 2, N >= b,
   b^(r-1) >= N) — envelope |z_k| <= N + (b-2)b^(k-1) makes H3 the
   EXACT zero-slack coverage condition. Machine checks C1-C10 (Farkas
   certificates + exact polynomial identities, simulator grounding,
   27,700 fresh verify() cases at boundary-tight configs incl.
   b^(r-1) = N); prose steps P1-P3 documented. First THEOREM-status
   entry; refuter grading intentionally still tops at
   ROBUST_CONJECTURE (only a proof artifact promotes).

ENGINE QUEUE COMPLETE (items 1-8, sessions 12-15).

## Post-queue theorems

- ~~Two-card agreement conservation~~ THEOREM #2 (session 16,
  PROOF_conservation.md + proof_conservation.py): proven for all
  b >= 2, N = b^m, every round count, every strategy — strengthened
  to exact one-step pattern rotation per round; evenness shown
  necessary by a concrete uneven violation. First impossibility
  theorem.
- ~~Candidate theorem #3~~ THEOREM #3 (session 17, t26 +
  PROOF_reversed_rest.md + proof_rr.py): the largest-first ACAAN law,
  corr_rr(c) = -corr(b-1-c). Proven via Lemma R (reflection
  conjugacy: rr_c = reflect . gergonne_{b-1-c} . reflect), inheriting
  theorem #1 wholesale; verified 33,141 cases over 13 configs; added
  to the refuter battery (8 checks). Honest framing: structural
  corollary of theorem #1 — the contribution is the duality, the
  survivor-family resolution, and a second performable pickup
  convention. Gate-check record follows.
- Gate check (session 16): reversed-rest contiguity. GATE CHECK DONE
  (session 16, scratchpad rr_contiguity.py, 30 configs b=3..7 all
  residues): two families distinguished. (A) The generator survivors'
  literal family (pile-IDENTITY a on top, card-independent) is a
  bijection family — single-target preimages trivial, interval
  preimages scatter (excess spread up to 22), so no fixed-vector
  targeting exists there; proving the survivors' round law needs only
  item-8 Lemma-2 concatenation algebra, no contiguity. (B) The
  rank-parameterized card-dependent sibling (pointed pile inserted at
  rank c, others largest-first) has ALL single-target preimages = b
  consecutive positions and adjacent targets tile (425 preimages, 0
  failures; control gather_position also clean) — the full item-8
  playbook (midpoint recursion, corr-analog, envelope) applies.
  Family B == gather_position at even N and edge ranks, differs at
  EVERY uneven-N interior-rank pair (74/74 in grid): the new content
  is exactly the uneven regime the literature search found silent.
  Next session: derive corr_rr(c), state theorem #3 (targeting law
  for largest-first pickups), run the playbook.

## Post-queue engine work

- ~~Refuter sampling pin~~ DONE (session 19, 2026-09-05): the Decider was
  published (FRAMEWORK step 5) but nothing in the loop consumed it, so an
  exhaustive card check and a sampled sweep would share the ROBUST stamp.
  Now every instance test carries a declared scope (lakatos/protocols:
  exhaustive / sampled / decider_test; undeclared = sampled), Conjecture
  resolves it, refute() grades ROBUST_CONJECTURE only for exhaustive
  tests and ROBUST_SAMPLED otherwise, the engine's SURVIVOR row names the
  rung, CardDecider.instance_test builds Plug 4 from Plug 1, and the
  battery's two verify()-backed specs go through it. Dry run gained a
  sampled specimen (Josephus at 8 draws -> ROBUST_SAMPLED). Second-domain
  follow-up: the microfluidic claims package should declare scope on its
  frozen-CSV and Tier-2 tests, or its ROBUST rows silently become
  ROBUST_SAMPLED once it picks up this lakatos.
- ~~Repair-loop KeyError~~ DONE (session 19): refute() now returns
  `killed_at` on NOT_A_CANDIDATE too, so a fitted model that fails at a
  grid point no longer crashes the engine's repair loop (unit-checked in
  lakatos/engine.py: refits twice, reports REFUTED).

- ~~check_all runner + runpy warning~~ DONE (session 19): check_all.py
  runs every ledger and trick (fast tier ~30s; --slow adds battery +
  proofs) with per-script PASS verdicts, forbidden markers, and
  RuntimeWarning promoted to error on the lakatos ledger. lakatos/
  __init__ now loads submodules lazily (PEP 562), so `python3 -m
  lakatos.<module>` no longer warns; `python3 -m lakatos` runs all
  module ledgers; lakatos/oracle gained unit checks + a main block;
  `python3 -m domains.cards` prints the wiring ledger.

- ~~Generator schema v2: invariant search~~ DONE (session 19,
  invariants.py + invariants_acceptance.py + t27): grammar of 205
  (quantity, transport) claims over digit features (lenses 2..5 and
  the op radix; relations equal/less/diff/sum; aggregates count/tuple/
  sorted/sum-mod; transports fixed/cycle-left/cycle-right/reverse),
  pilot filter (constants, failures, extensional dups, IMPLIED claims),
  survivors as conjecture specs through DECIDER (exhaustive), plus a
  regime-break probe per survivor (hypothesis N=b^m dropped). Blind
  test: theorem #2 re-derived as the single survivor (agreement-pattern
  cycle-left), |A| as an implied corollary, probe REFUTED at (9,2,1);
  acceptance 8/8. novelty_oracle: 'invariant' kind + LibraryInvariant.
  Still open in the v2 backlog: target/multi-card position schemas,
  shuffle classes, grammar v2 for cut compositions; and the grammar of
  quantities is FIXED — next expansion candidates: relations across
  three cards, order statistics, quantities of a pile rather than a
  card.

## Mathematics backlog (paused, unblocked as engine items land)

- Exact necessary (b, N, r) frontier (unblocked by item 1; conjecture
  reachable ~ min(N, k*b^2) at r=3).
- 13-card reactive double reveal: SAT/annealing or impossibility proof.
- Even-pile double trick with adaptively announced targets
  ([[two-card-agreement-conservation]] used positively).
- Cut-invariant openers; Gilbreath x elimination interaction;
  under-down / k=3 Josephus family.

## Budgets

- Per task: <= 8 verify() runs, hard cap 12 procedure steps for tricks.
- Global per session: stop at 3 commits or 3 consecutive dry tasks.
