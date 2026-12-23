# Integration and future repository cleanup

[Home](../README.md) · [Research map](RESEARCH.md) · [Evidence](EVIDENCE.md)

## Pass 1: documentation only

This branch changes navigation and adds guidance only. It leaves imported module paths, branch histories, proofs, runtime code, tests, workflows, settings, manuscripts, datasets and frozen evaluation records untouched. The prior README is retained in [Baseline guide](BASELINE_GUIDE.md) with its original revision linked.

## Pass 2: integration after the active experiments stabilize

1. Inventory the live remote and local worktrees and ask their owners which revisions are frozen versus still changing. Do not assume remote tips include local work.
2. Record a reference SHA for main and for each proposed integration. Record branch ancestry and identify shared changes before selecting a merge order.
3. Resolve the existing verification discrepancy independently of any structural refactor. The [card-proof PR #5](https://github.com/a-bissell/Lakatos/pull/5) expanded its audit inventory; the [observed red run](https://github.com/a-bissell/Lakatos/actions/runs/50916555145) must be investigated at its current head before merge. Align the intended completion contract; do not weaken exact counts or dependency checks.
4. Review the mathematical manuscript and corresponding proof revisions together; scope, attribution and evidence are separate from whether a PR builds.
5. Integrate domain changes in isolated reviewable steps. In the December 23 branch comparison, rotary was an ancestor of the micromaze branch, and the instruments branch diverged from the current maze branch. Use that relationship as a starting point, not a fixed prescription. Recheck before merging.
6. Keep the materials branch independent of the learner unless a shared interface change is proven necessary. Retain its existing inputs, licenses, raw outputs and sampled-evidence labels.
7. For discovery, respect registered frozen source hashes and private evaluator custody. Keep new independent evaluations separate from implementation cleanup.

Only after the candidate integration passes its own tests and relevant full/replay/proof checks should it become a merge candidate. Archive or delete branches only after confirming all desired work is reachable from retained refs or tags, collaborators have finished, and the owner decides to do so.

## Pass 3: deliberate path consolidation

The architectural goal is reusable algorithms in `lakatos/`, adapters in `domains/`, research evidence under `experiments/`, manuscripts under `paper/`, and orchestration in `tools/`.

Legacy root card files are referenced by existing scripts and package wrappers. Before moving them:

- Enumerate imports, CLI entry points, subprocess working directories, tracked input paths, generated files, Markdown links and the CI manifest.
- Establish a pinned clean baseline and run supported Python 3.9/3.11 verification, plus relevant Lean and reference checks.
- Maintain compatibility wrappers or migrate all consumers explicitly.
- Compare deterministic outputs with the baseline; document intentional changes rather than silently regenerating research answers.
- Use separate commits for path moves, behavior changes and verification-contract changes.
- Never rewrite existing public branch history or move private evaluator sources into a shared clone without explicit authorization.

## Before merging any cleanup

- [ ] Diff is limited to the agreed scope.
- [ ] Current main and active branch heads are rechecked.
- [ ] Old guide and evidence references remain reachable.
- [ ] Documentation links resolve against the intended branch or pinned revision.
- [ ] No benchmark input, key, private prototype, or unrelated local record is introduced.
- [ ] Behavior verification is run if any executable path or content changes.
- [ ] The owner reviews the merge decision.

This is a roadmap, not an authorization to implement the later phases.
