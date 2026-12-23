# Architecture and ownership

[Home](../README.md) · [Research map](RESEARCH.md) · [Evidence](EVIDENCE.md)

## Discovery loop

```mermaid
flowchart LR
    A[Problem domain and question grammar] --> B[Candidate generation]
    B --> C[Novelty recognition]
    C --> D[Conjecture formation]
    D --> E[Refutation and witnesses]
    E --> F{Disposition}
    F -->|Repair| D
    F -->|Retain scoped evidence| G[Research ledger]
    G --> H[Independent verification or proof]
```

The package in `lakatos/` owns reusable algorithms: fitting, scheduling, verdicts, refutation, repair and proof interfaces. The domain supplies the state/action vocabulary and reliable tests. The legacy card implementation also uses root-level modules; `domains/cards/` intentionally wraps those modules. `domains/graphs/` contains graph-specific primitives and checks.

This is a logical ownership map, not permission to move or rename files. A reorganization that changes module paths should be reviewed as a separate tested change.

## Boundaries

| Layer | Current owner | Avoid |
| --- | --- | --- |
| Reusable learner | `lakatos/` | Importing reference answers, private fixture generators or domain-specific oracle facts into generic learners |
| Domain model | `domains/`, legacy card modules | Confusing simulator state with independent observation |
| Experiment | `experiments/` and domain campaign scripts | Overwriting frozen inputs/results to fit later claims |
| Verification | `tools/`, `tests/`, `check_all.py` | Accepting exit zero alone when a verdict or manifest is required |
| Formal proof | `formal/`, paper-specific Lean sources | Treating sampled evidence as proof or silently weakening an audit |
| Manuscripts | `paper/` | Presenting exploratory research as peer reviewed or independently confirmed |
| Navigation | `docs/`, root README | Letting frequently changing summaries become the only source of evidence |

## Build and test entry points

- `python -m lakatos` runs the installed engine's ledgers.
- `python -m domains.cards` and `python -m domains.graphs` exercise baseline domain integrations.
- `python tools/verify.py JOB` orchestrates verification. Read [the contributor guide](../CONTRIBUTING.md) before changing that contract.
- Experimental branches may add domain entry points and their own replay commands. Follow the branch-specific research guide rather than assuming they are on main.

For the detailed historical module map, see [Baseline guide](BASELINE_GUIDE.md) and [FRAMEWORK.md](../FRAMEWORK.md). The design of the original engine is in [ENGINE.md](../ENGINE.md), its evolution in [CAPSTONE.md](../CAPSTONE.md).
