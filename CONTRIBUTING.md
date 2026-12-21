# Reproduce the baseline

Use CPython 3.11 for the checkout and manuscript scripts. The library
declares Python 3.9+ and has no required runtime dependencies. In an
activated virtual environment at the repository root run
`python -m pip install -e ".[proof,dev]"`. The proof extra supplies
SymPy. Only the plain package CLI may skip a missing proof kernel.
Use assertions enabled throughout. Set `PYTHONUTF8=1` for direct scripts.

| Run `python tools/verify.py JOB` | Coverage |
|---|---|
| `wheel` | Temporary source copy, wheel, clean isolated environment, public imports and CLI on Python 3.9 and 3.11 in CI |
| `fast` | `python -m pytest -q` then `python -X utf8 check_all.py` including both domains and `python -S paper/verify.py` |
| `windows` | pytest and package, cards and graphs ledgers |
| `replay` | Frozen clique discovery and validation, independent witnesses, information cover and adversarial controls, certificate source comparison |
| `full` | pytest, `python -X utf8 check_all.py --slow` (includes fast and both clique checks), `python -S paper/adversarial.py`, `python -S paper/round2-check.py`, `python -S paper/round2_test.py` and remaining replay controls |
| `proof` | Install Elan and `leanprover/lean4:v4.37.1` first. Runs `lake build`, `lake env lean Audit.lean` and `lake env lean Information.lean` inside formal, then `python -S paper/check_lean.py` at root |

For a subset use `python -X utf8 check_all.py --slow --only "clique" -j 1`.
The runner checks all selected processes for exit status and stdout
verdicts, with failure markers on either stream. Frontier probes t19 through
t22 have intentional below-bound failures and use overall verdicts.
The job wrapper checks completion markers and ledger counts, including
both PR replay entries. Update these counts when intentionally changing
the inventory. All 63 original checks retain text contracts. The tests also read structured
refuter and oracle results and verify a valid and a corrupt cut table.
The [card audit](formal/Audit.lean) permits only `propext`, `Classical.choice`
and `Quot.sound`. The [paper runner](paper/check_lean.py) requires the exact
three for its listed results. See [formal](formal/README.md) and
[paper](paper/README.md) for theorem scope.

[Actions](.github/workflows/verify.yml) runs wheel, fast, Windows and proof
on main and discovery pushes and all PRs. PRs add replay. Nightly and
manual runs substitute full for fast and replay. Schedules run on the
default branch only. Dispatch requires the workflow on the default branch
before selecting a ref. Use a branch push or PR before merge. Put local
logs in `.runs/`. CI retains failed verification logs for seven days.

## Ownership and evidence

* `lakatos/` owns reusable policy and algorithms. `domains/cards/` wires
  root card modules. `domains/graphs/` owns graph primitives. Keep the
  existing root CLI and imports for reference experiments and `tricks/`.
  `tests/` owns regression controls and `tools/` owns job orchestration.
* `paper/` owns manuscripts, independent scripts, Lean sources and reviewed
  versions. `formal/` owns hidden-start Lean sources, including generated
  `Certificate.lean`. Use `python formal/generate.py --check` for comparison.
* [Experiments](experiments/README.md) holds historical timings, plans,
  negative findings and frozen evidence. Preserve `*-plan.md`, JSON, CSV,
  text transcripts, reviewed PDFs and [provenance](PROVENANCE.md).
  [Framework](FRAMEWORK.md), [roadmap](ROADMAP.md) and the
  [archived assessment](archive/assessment.md.txt) describe research history.
  Use the [attribution schema](ATTRIBUTION.md) for new records.

| Frozen experiments | Consumers |
|---|---|
| campaign-cards, campaign-graphs | campaign, campaign_review |
| clique-model | clique_discovery, clique_validation, clique_review, clique_corollary, clique_selection, proof_clique |
| clique-validation, clique-certificate | clique_validation and clique_review, clique_prover and proof_clique respectively |
| gather-repair, reset-repair, expansion, radix-transfer, active-reset | repair_acceptance, reset_repair, expansion_acceptance, transfer_acceptance, selection_acceptance respectively |
| information-cover | information_certificate and formal/generate |

## Phase 0 inventory

Branch `codex/lakatos-discovery` started at the reference
`d8501d68dffea2f345a1caf40c62663e43cdf531` with no commit drift.
Local README and paper edits including an untracked Theorem 1 and
information draft were present. The committed paper audit covers Theorem 3.
No Actions workflow existed. The original `CHECKS` in [check_all.py](check_all.py)
remains the command manifest, with 26 fast named entries, 26 tricks and
11 additional slow entries. Compare names, arguments, working directories,
required markers and tiers against the reference. Package and domain
entry points are `python -m lakatos [module ...]`, `python -m domains.cards`
and `python -m domains.graphs`. No console script is installed.
Use `git grep -l __main__ d8501d6 -- "*.py"` for the original 99 guarded
files. Tracked evidence includes 30 experiment transcripts, 11 JSON
records, one campaign CSV, the Lean certificate and Lake manifest, and
three paper PDFs. No frozen answers changed.

Windows x64, Python 3.11.9, SymPy 1.14.0, mpmath 1.3.0 and Lean 4.37.1.
Before and after, exit 0 for fast (52/52, 25s then 39s) and full (63/63,
122s then 167s). Timings include concurrent work. Round-two scripts took
0.9s and 4.8s then 1.3s and 7.9s. The working-tree paper audit took
6.1s then 8.3s. The initial cached card build and dependency print took
1.4s. Local results do not establish hosted status.
