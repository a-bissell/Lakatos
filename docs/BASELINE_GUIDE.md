# Baseline research guide

Preserved from the [main README at the organization baseline](https://github.com/a-bissell/Lakatos/blob/c34aaed9f785f67a2c54b4424e82eedd9e737f9f/README.md). Relative file links have been adjusted for this directory; commands still run from the repository root unless explicitly stated otherwise.

| Goal | Start here |
|---|---|
| Install the library | Python 3.9+, `python -m pip install .` then `python -m lakatos` |
| Try the domains | From this checkout on Python 3.11, run `python -m domains.cards` or `python -m domains.graphs` |
| Verify results | [Contributor guide](../CONTRIBUTING.md) covers setup, jobs, ownership and frozen inputs |
| Trace research | [Attribution](../ATTRIBUTION.md), [experiments](../experiments/), [paper](../paper/README.md) and [formal proofs](../formal/README.md) |

## Research history

[Research paper — Four-clique gains under triangle-constrained switches](../paper/switch-maxcut.pdf) · [Source, review and verification](../paper/README.md)

[Literature review of the four proofs](../LITERATURE.md) · [Search ledger](../PROVENANCE.md)

[Specialist magic literature and the cost of partial information](../experiments/magic-literature.md)

[Information campaign](../experiments/information-campaign.md) · Two- and three-round counterexamples for double targeting

[Unbounded information penalty](../PROOF_information.md) · An infinite three-pile family attaining the logarithmic bound

[Lean 4 proof and build instructions](../formal/README.md) · [Proof audit](../experiments/information-audit.md) · [Information penalty literature](../experiments/information-literature.md)

[Originality assessment and publication strategy](../experiments/information-publication.md)

[Development roadmap](../ROADMAP.md) · [Reproduce the baseline](../experiments/README.md) · [Task queue](../tasks.md)

[Phase 5 controlled campaigns](../experiments/campaign.md) · [Bounds and derivations](../experiments/campaign-arguments.md)

[Phase 6 — Learning the general clique bound](../experiments/clique-discovery.md) · [Proof and certificate](../PROOF_clique.md) · [Literature review](../experiments/clique-provenance.md)

[Originality campaign](../experiments/originality-campaign.md) · [The switch and MaxCut](../experiments/switch-frontier.md) · [Edge profiles](../experiments/profile-frontier.md) · [Minimum card depth](../experiments/card-frontier.md)

Lakatos generates conjectures, tests them against counterexamples and
repairs them in two domains, self-working card tricks and
[finite simple graphs](../experiments/graphs.md).

For cards, nothing counts as working unless `verify()`
in [deck_sim.py](../deck_sim.py) passes over the **entire** free-choice
domain — every thinkable card, every namable number, every possible
shuffle in the claimed range. Correctness is decided by the harness,
never by an argument about the procedure. Everything else in the repo
exists to keep that rule honest at scale: recognizers so rediscoveries
cannot pose as novelties, adversarial batteries so narrow testing
cannot pose as robustness, provenance logs so unsearched claims cannot
pose as new, and a proof layer for symbolic certificates.

## Headline results

The [graph adapter](../domains/graphs/) recovered the degree-sum identity
from 12 graphs. It checked six quantities preserved by two-edge switches
and found five-vertex counterexamples to three others. See the
[transfer report](../experiments/graphs.md) for the bounds and controls.

- **The general-b radix law** (THEOREM,
  [PROOF.md](../PROOF.md)): dealing N cards into b piles and gathering
  with `a` piles above the pointed pile acts on the doubled centered
  coordinate as `z <- -b·z + (2a+1-b)·N + 2·corr(a)` with
  `corr(a) = min(a,ρ)·(b - max(a+1,ρ))`, `ρ = N mod b`. Choosing each
  digit to minimize `|z|` yields a pickup vector that brings any
  thought-of card to any named position, for any N ≥ b, whenever
  `b^(r-1) ≥ N`. Proven over the whole hypothesis region and verified
  on ~76k cases across b = 2..8.
- **Full-deck any-card-any-number in six physical steps**: b=6, three
  deals, with a fixed threshold table replacing all arithmetic
  ([tricks/t23_six_pile_buckets.py](../tricks/t23_six_pile_buckets.py)).
  A four-deal version of a historically documented four-pile effect is in
  [tricks/t21_four_pile_law.py](../tricks/t21_four_pile_law.py).
  Performance protocols: [HOWTO.md](../HOWTO.md).
- **A two-card conservation law** (THEOREM,
  [PROOF_conservation.md](../PROOF_conservation.md)): on power decks
  (N = b^m), each round rotates the pattern of digit positions where
  two tracked cards agree by exactly one place, under every gathering
  strategy — so double targeting is impossible at any depth unless
  the start pair sits in the target pair's rotated agreement class.
  On 52 and 11 cards, unequal piles allow adaptive strategies
  ([tricks/t16_double_reveal.py](../tricks/t16_double_reveal.py), a
  performable 11-card version in t17). The obstruction follows from
  [classical shuffle structure](../LITERATURE.md#2-two-cards-and-the-shuffle-literature).
  The 52-card experiment requires seven rounds with full information
  and eight when spectators report only pile labels.
- **Machine-derived laws**: the pipeline re-derived the general-b
  round law from black-box behavior without hints (t25), produced the
  Mongean shuffle position law autonomously (a rediscovery — Monge
  1773 — and recorded as such), discovered position laws for a
  pickup order outside the classical gather family (reversed-rest,
  b=3 and b=4), and — with the invariant-search schema — re-derived
  the two-card conservation theorem blind from a grammar of 205
  candidate quantities, locating its evenness hypothesis by refuting
  the same claim without it (t27).

## The engine

    generator -> novelty oracle -> conjecture former -> refuter
                (log & suppress)   (exact fits,        (signature-derived
                                    refusal allowed)    attack schedules)

- [generator.py](../generator.py) invents candidates from question
  schemas over the op vocabulary. It is deliberately ignorant of what
  is known; the oracle decides.
- [invariants.py](../invariants.py) is the second question schema:
  invariant search. It enumerates conserved or simply-transported
  quantities from a small grammar over digit features, filters them on
  a pilot, and hands survivors to the refuter through the Decider. Its
  acceptance test re-derives theorem #2 blind
  ([invariants_acceptance.py](../invariants_acceptance.py)), and its
  regime-break probe finds the theorem's evenness hypothesis by
  refutation.
- [novelty_oracle.py](../novelty_oracle.py) recognizes library-known
  material extensionally and suppresses it into a drift log. Partial
  samples abstain instead of matching.
- [former.py](../former.py) fits exact closed forms (rational RREF,
  model trees over atom comparisons) from behavior alone, and refuses
  what its grammar cannot express. It imports nothing from the
  project; an acceptance ledger scans its source to keep it that way.
- [refuter.py](../refuter.py) + [lakatos/schedule.py](../lakatos/schedule.py) grade
  every claim by attacking it with schedules derived from its
  parameter signature — floor probes, escalation beyond the inspiring
  scale, residue-breaking probes — and report per-axis envelopes with
  no silent caps.
- [engine.py](../engine.py) runs the loop under candidate-atomic budgets
  with eight dispositions and a bounded repair loop (a refutation
  witness joins the fit grid and the former refits).

Verdicts are graded: `REFUTED` (with witness) < `CONJECTURE` <
`ROBUST_SAMPLED` < `ROBUST_CONJECTURE` (with envelope) < `THEOREM`.
The split between the two robust rungs is the refuter's sampling pin:
every instance test declares whether it checked the entire free-choice
domain at each parameter point, undeclared counts as sampled, and only
exhaustive tests can earn `ROBUST_CONJECTURE`. Tests built through the
domain's Decider carry the exhaustive tag by construction. The refuter
cannot promote anything to THEOREM. Three card entries have proof
artifacts, covering the general-b law, the two-card conservation law,
and the largest-first ACAAN (a reflection conjugate of the first,
[PROOF_reversed_rest.md](../PROOF_reversed_rest.md)). The graph domain
has a [checked clique-change certificate](../PROOF_clique.md) and an
[oracle rule that derives the bound from a recurrence](../experiments/clique-corollary.md).
The [theorem selection experiment](../experiments/clique-selection.md) compares
proofs before consulting the conjecture.
The [composition experiment](../experiments/triple-composition.md) derives
sharp bounds for induced triples by combining several premises.
Design notes for
the oracle/refuter layer are in
[ENGINE.md](../ENGINE.md); the full history of the engine build is in
[CAPSTONE.md](../CAPSTONE.md).

## Repository map

| Path | Contents |
|---|---|
| [lakatos/](../lakatos/) | the domain-agnostic engine, pip-installable with zero dependencies: schedule, fitter, oracle policy, refuter + status ladder, loop, four-plug contract, Farkas proof kernel (`[proof]` extra) |
| [domains/cards/](../domains/cards/) | the card domain's wiring of the four plugs (Decider, recognizers, candidate source, parameter signature) |
| [domains/graphs/](../domains/graphs/) | Labeled graph enumeration, count fitting, two-edge switches, recognition and repair |
| [clique_discovery.py](../clique_discovery.py) / [clique_validation.py](../clique_validation.py) | [Generalizing across clique sizes and testing held-out graphs](../experiments/clique-discovery.md) |
| [FRAMEWORK.md](../FRAMEWORK.md) | the lakatos/domains split: the principle, the plugs, the migration record, the admissibility test for a second domain |
| [deck_sim.py](../deck_sim.py) | simulator + `verify()`/`verify_prop()` harness (ground truth) |
| [tricks/](../tricks/) | 26 runnable proofs, t2–t27; each prints its own verification ledger |
| [LIBRARY.md](../LIBRARY.md) | 38 verified entries with domains, scores, and session log |
| [PROOF.md](../PROOF.md) / [proof.py](../proof.py) | theorem #1 (general-b law) and its machine checks |
| [PROOF_conservation.md](../PROOF_conservation.md) / [proof_conservation.py](../proof_conservation.py) | theorem #2 (two-card conservation) |
| [PROOF_reversed_rest.md](../PROOF_reversed_rest.md) / [proof_rr.py](../proof_rr.py) | theorem #3 (largest-first ACAAN, via reflection conjugacy) |
| [PROOF_clique.md](../PROOF_clique.md) / [proof_clique.py](../proof_clique.py) | Sharp clique-change bound and both attaining constructions |
| [PROVENANCE.md](../PROVENANCE.md) / [provenance_audit.py](../provenance_audit.py) | literature search records and the audit that enforces them |
| [HOWTO.md](../HOWTO.md) | human performance protocols for the ACAAN family |
| [HOWTO_double_reveal.md](../HOWTO_double_reveal.md) | performance protocol for the 11-card two-spectator double reveal |
| [trainer.html](../trainer.html) | browser trainer for the ACAAN family: a JS port of the simulator and the general law, with an in-page self-test over every (card, number) case of all four human forms |
| [invariants.py](../invariants.py) / [invariants_acceptance.py](../invariants_acceptance.py) | generator schema v2 (invariant search) and its blind retrodiction ledger for theorem #2 |
| [triple_acceptance.py](../triple_acceptance.py) | [Three-card experiment](../experiments/triples.md) and independent check |
| [consequence_acceptance.py](../consequence_acceptance.py) | [Oracle controls, weighted sums and modular relationships](../experiments/consequences.md) |
| [multiround.py](../multiround.py) / [multiround_acceptance.py](../multiround_acceptance.py) | [First returns, period checks and full-cycle reachability](../experiments/multiround.md) |
| [restricted.py](../restricted.py) / [restricted_acceptance.py](../restricted_acceptance.py) | [Restricted gathers, independent checks and counterexamples](../experiments/restricted.md) |
| [gather_repair.py](../gather_repair.py) / [repair_acceptance.py](../repair_acceptance.py) | [Counterexample-guided gather repair and replay](../experiments/repair.md) |
| [reset_repair.py](../reset_repair.py) | [Detecting a restriction outside the repair vocabulary](../experiments/reset-repair.md) |
| [reset_expansion.py](../reset_expansion.py) / [expansion_acceptance.py](../expansion_acceptance.py) | [Learning reset predicates from simulator queries](../experiments/expansion.md) |
| [radix_transfer.py](../radix_transfer.py) / [transfer_acceptance.py](../transfer_acceptance.py) | [Testing a frozen four-pile rule on three, five and six piles](../experiments/radix-transfer.md) |
| [active_reset.py](../active_reset.py) / [selection_acceptance.py](../selection_acceptance.py) | [Choosing the smallest distinguishing reset experiment](../experiments/active-reset.md) |
| [check_all.py](../check_all.py) | the whole green bar in one command (`--slow` adds the triple comparison, battery and proofs) |
| [tasks.md](../tasks.md) | queue, budgets, and backlog |
| [files/agent_prompt.md](../files/agent_prompt.md) | the original project spec |

## Running the checks

The graph ledger uses only Python's standard library and the local engine.
Run it from the repository root with `python -m domains.graphs`.
Install the proof extra first with `python -m pip install -e ".[proof]"`. Run the combined suite with
the following commands.

```bash
python3 check_all.py           # fast tier: every ledger + all tricks (~30s)
```

```bash
python3 check_all.py --slow    # + campaigns, battery, discovery and proofs
```

A check passes only if the script exits 0 and prints its own PASS
verdict ([check_all.py](../check_all.py) never infers success from
silence). The individual ledgers:

```bash
python3 deck_sim.py            # harness self-check (21-card trick)
```

```bash
cd tricks && python3 t22_general_b_law.py   # the law, 32,896 cases
```

```bash
python3 engine.py              # pipeline dry run, 12/12 (~1s)
```

```bash
python3 generator.py           # generator metric ledger, 11/11 (~2s)
```

```bash
python3 former_acceptance.py   # former ledger, 6/6 incl. no-hints guard
```

```bash
python3 invariants_acceptance.py   # invariant search re-derives theorem #2 blind, 8/8 (~10s)
```

```bash
python3 refuter_battery.py     # whole-library battery, 8/8 (~3.9M cases, ~120s)
```

```bash
python3 provenance_audit.py    # novelty-claim coverage audit
```

```bash
python3 proof.py               # theorem #1 checks C1-C10 (~30s)
```

```bash
python3 proof_conservation.py  # theorem #2 checks D1-D8 (~30s)
```

```bash
python3 proof_rr.py            # theorem #3 checks E1-E8
```

```bash
python3 -m lakatos             # every lakatos module ledger; `-m lakatos refuter` for one
```

## Honesty notes

Several entries record the project catching its own errors: an
adaptive mechanism that turned out to be classical under audit, an
impossibility claim overturned one session later, a machine fit
refuted by its own battery, a false robustness stamp produced by a
curated test set and killed by a derived one, and a missing case in
the proof found by the proof kernel. These are kept in
[LIBRARY.md](../LIBRARY.md) and [CAPSTONE.md](../CAPSTONE.md) deliberately:
the guardrails are the point of the repo, and their catches are the
evidence they work. Provenance verdicts are relative to the logged
queries only — web search, no magic-literature databases — and say so.
