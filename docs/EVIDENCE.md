# Evidence and reproducibility

[Home](../README.md) · [Research map](RESEARCH.md) · [Integration](INTEGRATION.md)

This guide describes how to navigate and report the existing project without changing its executable verdicts. The [engine's status ladder](BASELINE_GUIDE.md#the-engine) and [attribution schema](../ATTRIBUTION.md) remain the authoritative implementation and conventions.

## Keep the evidence classes separate

| Evidence | Meaning | Not sufficient for |
| --- | --- | --- |
| Refuted claim | At least one replayable counterexample under its stated assumptions | A revised replacement claim |
| Finite/exhaustive check | Every tested instance in a stated finite envelope passed | An unbounded theorem outside that envelope |
| Sampled numerical evidence | Predictions checked against listed samples, calculations or observations with stated tolerances | Universal mathematical claims or physical generalization |
| Formal proof | Exact formal statement checked against the specified proof system and dependencies | Fidelity to unstated assumptions, novelty, real-world validation or correctness of unrelated manuscript sections |
| Controlled rediscovery | Known relation or mechanism recovered under a documented search and input contract | Independent blind discovery or priority |
| Independent blind evaluation | Learner frozen before evaluator-generated cases; held-out answers and mechanisms remain outside learner access | Wider generalization than the registered design supports |
| Physical validation | Measured behavior with instrument, uncertainty, calibration and controls recorded | Universal guarantees in unmodeled environments |

The engine's verdict labels (`REFUTED`, `CONJECTURE`, `ROBUST_SAMPLED`, `ROBUST_CONJECTURE`, `THEOREM`) are not interchangeable with review or publication status.

## Minimum record for a new study

1. Research question and scope, including what would falsify it.
2. Provenance: source revision, dataset origin/license and external tools or versions.
3. Exact input/configuration or generation process; seed and hashes where relevant.
4. Learner/solver contract, permitted observations, budgets and thresholds.
5. Full results, including nulls, rejected candidates, failures and unexpected traces.
6. Independent checker or proof artifact when available; what was not checked.
7. Reproduction commands, output identifiers, and human/AI contributions.

Use [experiments/README.md](../experiments/README.md), [PROVENANCE.md](../PROVENANCE.md) and [ATTRIBUTION.md](../ATTRIBUTION.md). Preserve published and frozen artifacts. If a revised analysis is needed, create a new version that can be compared with the old one.

## Blind evaluation hygiene

Freeze the learner and record its source revision, config, scoring rules and limits before generating the independent cases. Separate learner input from evaluator-only keys, seeds, private generators and hidden simulator logic. A public development replay is a regression control, not a blind result. Avoid inspecting or tuning on held-out cases until the registered evaluation is sealed. New adaptations require new independent tests.

Keep evaluator-private material outside the research branch and its documentation until there is an explicit decision about release and the evaluation is complete. Do not use repository housekeeping as a reason to copy private benchmark inputs, answers, or prototypes between environments.

See the published [transfer protocol](https://github.com/a-bissell/Lakatos/blob/codex/lakatos-discovery/CONTRIBUTING.md#autonomous-discovery-phase-6) for the specific Phase 6 contract.

## Verification on main

```sh
python -m pip install -e ".[proof,dev]"
python tools/verify.py fast
python tools/verify.py full
python tools/verify.py replay
python tools/verify.py proof
```

The proof command requires the pinned Lean toolchain from `formal/lean-toolchain`. The wheel, Windows, fast, proof, replay and full job details live in [CONTRIBUTING.md](../CONTRIBUTING.md). Check both commands and actual outputs; a successful build is not the same as all audits passing.

For branch experiments, follow their reproduction docs and use fresh output directories. Main's CI does not automatically attest to every experimental branch or manuscript. If results are reproduced, record the commit and job or local command; never imply a check was run when it was not.
