# Research map

[Home](../README.md) · [Architecture](ARCHITECTURE.md) · [Evidence](EVIDENCE.md)

This index describes material visible in GitHub on **2026-12-23**. Branch links are navigation, not immutable evidence. For citations or replay, record the exact commit and report; see [evidence guide](EVIDENCE.md). Local work, not-yet-published prototypes, and independent private benchmark material are intentionally excluded.

## Foundation and mathematics

| Workstream | Where to start | Evidence and scope |
| --- | --- | --- |
| Baseline cards and graphs | [Original research guide](BASELINE_GUIDE.md) · [Framework](../FRAMEWORK.md) · [Phase 0 PR #1](https://github.com/a-bissell/Lakatos/pull/1) | Integrated baseline; phase 0 tightened reproducibility, negative controls and audits |
| Hidden Starts manuscript | [Draft PR #3](https://github.com/a-bissell/Lakatos/pull/3) · [manuscript checker](https://github.com/a-bissell/Lakatos/tree/codex/hidden-starts-publication-21dec-a7f3/paper/information) | Exact information cost in a stated three-pile model; finite computational verification and manuscript under review |
| Hidden Starts formalization | [Draft PR #5](https://github.com/a-bissell/Lakatos/pull/5) · [Lean scope](https://github.com/a-bissell/Lakatos/blob/codex/hidden-starts-proofs/formal/README.md) | Disclosure bounds, saturation and exact count of targets meeting sufficient conditions; does not classify all targets |
| Switch / MaxCut | [Draft PR #4](https://github.com/a-bissell/Lakatos/pull/4) · [proofs and manuscript](https://github.com/a-bissell/Lakatos/tree/codex/switch-maxcut-proofs/paper) | Three principal theorems formalized; manuscript corollaries and novelty still require review |

## Expanded research

| Workstream | Where to start | Evidence and scope |
| --- | --- | --- |
| Autonomous discovery and transfer | [Discovery PR #2](https://github.com/a-bissell/Lakatos/pull/2) · [phase and replay records](https://github.com/a-bissell/Lakatos/blob/codex/lakatos-discovery/CONTRIBUTING.md) | Typed concepts, questions, search, repair, agenda and frozen transfer evaluation. Public rehearsal is not independent blind evidence |
| Rotary homing | [Rotary study](https://github.com/a-bissell/Lakatos/blob/codex/rotary-homing/paper/rotary/README.md) | Idealized rotary model; formal marker-count bounds and finite controller checks; physical trials not established |
| Magnetic micromaze | [Micromaze index](https://github.com/a-bissell/Lakatos/blob/codex/microrobot-maze/experiments/micromaze/README.md) | Exact finite search, sensing/placement and latency results in the discrete model; distinguish policy certificates, mathematical arguments and formal proof artifacts |
| Instrumentation | [A Hundred Instruments](https://github.com/a-bissell/Lakatos/blob/codex/hundred-instruments/paper/instruments/README.md) | Proposed physical demonstrator and future directions; not physical validation |
| Magnetics | [Studies and replay](https://github.com/a-bissell/Lakatos/blob/codex/magnetics/experiments/magnetics/README.md) · [workflow walkthrough](https://github.com/a-bissell/Lakatos/blob/codex/magnetics/experiments/magnetics/walkthrough.md) | Known-law recovery, published DFT comparisons, and independent numerical strain calculations. No laboratory measurement or resolved physical stability boundary implied |

## GitHub branch map at review

All comparisons below were made against `main` at [`c34aaed`](https://github.com/a-bissell/Lakatos/commit/c34aaed9f785f67a2c54b4424e82eedd9e737f9f).

| Branch | State in this snapshot | Related work |
| --- | --- | --- |
| `main` | Phase 0 integrated | [PR #1](https://github.com/a-bissell/Lakatos/pull/1) |
| `codex/lakatos-discovery` | Draft PR #2 | Learner and transfer harness |
| `codex/hidden-starts-publication-21dec-a7f3` | Draft PR #3 | Manuscript |
| `codex/switch-maxcut-proofs` | Draft PR #4 | Graph proofs |
| `codex/hidden-starts-proofs` | Draft PR #5 | Card proof expansion |
| `codex/rotary-homing` | Research branch | Rotary solver and proof kit |
| `codex/microrobot-maze` | Research branch; descended from rotary in the observed history | Micromaze, detectors and latency |
| `codex/hundred-instruments` | Research branch; diverged from current maze tip | Instrument paper, with shared rotary/maze history |
| `codex/magnetics` | Research branch | Empirical domain and DFT studies |

Do not treat this as a merge queue. Check the current [branch list](https://github.com/a-bissell/Lakatos/branches), [PR list](https://github.com/a-bissell/Lakatos/pulls) and [Actions](https://github.com/a-bissell/Lakatos/actions) before changing any branch. New research can be added to the index once its evidence is published and its scope reviewed.

## Evidence vocabulary

For each study, retain the conjecture, exact assumptions, test oracle, counterexamples, seeds, revision and proof status. Unresolved questions and refutations belong next to successful findings; the research index must not preferentially erase them.
