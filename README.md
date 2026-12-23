# Lakatos

**An experimental discovery engine for generating, challenging, and repairing conjectures.**

Lakatos began with self-working card tricks and finite graphs. The research has expanded into information-limited control, magnetic microrobot routing and computational materials science. Its organizing principle is to make a claim executable, attack it with counterexamples, retain the resulting evidence, and mark its scope honestly.

Not all work is in the default branch. Experimental branches are research checkpoints, not released capabilities or claims of scientific priority.

## Start here

| Goal | Entry point |
| --- | --- |
| Understand the system | [Architecture and ownership](docs/ARCHITECTURE.md) |
| Find a research result or active branch | [Research map](docs/RESEARCH.md) |
| Reproduce or assess evidence | [Evidence guide](docs/EVIDENCE.md) and [contributor guide](CONTRIBUTING.md) |
| Understand integration and cleanup boundaries | [Integration roadmap](docs/INTEGRATION.md) |
| Read the original card/graph walkthrough and full inventory | [Baseline research guide](docs/BASELINE_GUIDE.md) |

## Research directions

- **Mathematics:** card shuffles, invariants, information costs, graph switching and MaxCut.
- **Autonomous discovery:** concept formation, conjecture selection, representations, repair and frozen transfer evaluation.
- **Robotics:** rotary homing and the cost of hidden starting positions; minimal sensing, shared actuation, and detector latency in discrete mazes.
- **Materials:** empirical conjecture formation, tests of magnetic moment rules, and reproducible first-principles calculations.
- **Instrumentation:** proposed physical demonstrations and future experimental model testing.

See the [research map](docs/RESEARCH.md) for source links, evidence categories and branch status. Formal, finite computational and numerical results are deliberately distinguished.

## Run the baseline

From the repository root, using Python 3.11 for the research checkout:

```sh
python -m pip install -e ".[proof,dev]"
python -m lakatos
python -m domains.cards
python -m domains.graphs
python tools/verify.py fast
```

The core package declares Python 3.9+ and has no mandatory runtime dependencies. The proof extra adds SymPy. See [CONTRIBUTING.md](CONTRIBUTING.md) for the separate replay, full, wheel and Lean jobs.

## Research integrity

A candidate can be refuted, remain a conjecture, survive sampled or exhaustive tests within a stated envelope, or become a theorem only with a valid proof artifact. A successful finite search or DFT run is not by itself a mathematical proof. Known-law recovery is not novelty, and publicly rehearsed transfer tasks are not independent blind evaluation.

Read the [attribution policy](ATTRIBUTION.md), [provenance ledger](PROVENANCE.md), [experiment index](experiments/README.md) and [proofs](formal/README.md). Preserve negative findings rather than removing them. Independent human review and physical validation remain separate work.

## Repository organization

```text
lakatos/      reusable engine
domains/      problem-specific adapters and solvers
experiments/  experiment definitions, results and replays
paper/        manuscripts and independent verification
formal/       Lean proof sources and certificates
tools/        orchestration and verification entry points
tests/        regression and adversarial checks
docs/         architecture, research and integration navigation
archive/      preserved historical material
```

Legacy root modules and scripts remain supported research entry points; no code relocation is implied by this directory map.
