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

## Autonomous discovery, Phase 1

Run `python -X utf8 tools/discover.py --preset smoke --case suite` in a Git
checkout. No environment setup beyond CPython and Git is required for this
command. It creates a new directory under `.runs/` and prints its path.
Use `--out PATH` for an explicit new directory. Use `--train-only` during
development, or select one case with `--case standard`, `renamed`,
`unrelated` or `no-pairs`. Run the full suite for gate evidence.
Exit 0 indicates the selected checks passed or training finished when
requested. Exit 1 preserves a completed miss and exit 2 marks incomplete
work or a command error. The earlier CLI and proof boundary are unchanged.

### What was supplied

| Responsibility | Source and scope |
|---|---|
| Universe | The public adapter supplies only an opaque carrier and ordered membership rows. No statistics or actions. |
| Representation | Programmer supplied unordered pairs by generic combinations, with one orientation chosen by carrier order. The learner can project either component. Each undirected edge is present in both directions in the raw relation. No edge set is supplied. |
| Vocabulary | The programmer supplied [typed primitives](lakatos/discovery/language.py) and the [integer grammar](lakatos/discovery/grammar.py). Each registry entry gives its type, cost, semantics, rationale and an example outside this benchmark. |
| Questions | Programmer supplied exact affine dependence. Runtime search chooses every unordered pair of distinct scalar ASTs in generation order. No ranking weights, designated targets, integer literals or random draws. Seed 0 is recorded for reproducibility. |
| Construction and parameters | Runtime enumeration constructs ASTs. The [existing fitter](lakatos/fitter.py) solves for intercept and slope by rational elimination on two columns. |
| Evidence | The [public scorer](tools/public_relations.py) supplies expected behavior independently. It reinterprets the frozen ASTs, reconstructs fit inputs and checks exact predictions. No theorem promotion, priority or blind transfer claim. |

One node costs one unit, including variable uses. Leaf depth is one.
Variables are de Bruijn indices into the innermost bindings followed by the
external arguments in order. Substitution shifts free references under
binders. Map preserves multiplicity, filter preserves source order, and count
and sum return zero on empty collections. Invalid types, unbound slots,
out-of-carrier arguments, malformed encodings and unsupported operations
are errors. Validation covers even unexecuted bodies. Step exhaustion
interrupts evaluation without inventing a result.

The enumerator builds measurements of arity zero through two by increasing
cost. Terms are variables or projections. Predicates compare same-sort
terms for equality, test raw membership or combine predicates by conjunction.
A collection is a source or one restriction of a source. An integer is its
cardinality or a sum of mapped integers. The interpreter accepts more
expressions than this search grammar. The search records unused variables
and excessive depth as rejections. It keeps symmetric operand orders.
Constant vectors and identical observations cannot establish a nontrivial fit.
Equality on training data never implies formal equivalence.

### Bounds and replay

| Per case | Smoke | Research, opt in |
|---|---:|---:|
| AST cost / depth | 10 / 6 | 11 / 7 |
| Complete candidate trees plus scalar questions, including rejections | 10,000 | 50,000 |
| Raw state queries | 20,000 | 100,000 |
| Interpreter steps per invocation | 100,000 | 100,000 |
| Wall time | 60 s | 300 s |
| Memory per worker | 512 MiB | 1,024 MiB |
| Stored bytes | 16 MiB | 64 MiB |

A state query consumes one serialized training object. Local expression
evaluations on it are counted separately. There are zero action queries.
Each invocation charges node visits and terms summed. The launcher bounds
worker output, wall time and memory. Host timings omit time spent on other
cases. Windows reports peak committed job bytes, Linux reports peak resident
bytes with an address-space limit. The parent orchestrator is trusted and
its memory is outside the worker measurement.

Each case has a versioned `manifest.json` with the revision, dirty flag,
source and configuration hashes, registry, attribution, split IDs and
limits. `training.json` preserves state order. `events.jsonl` contains the
module inventory, trees, rejections, observation vectors and every scalar
question. Read argument vectors in state order, then Cartesian product order
over each carrier, including repeated arguments. Witnesses index the training
array from zero. Each AST contains its full construction. The question's
left and right IDs link to those ASTs and observations.

`frozen.json` keeps the ASTs, scalar vectors and successful fits.
`freeze.json` records the four input and result digests. The driver freezes
**all selected runs** before any scorer opens fresh cases and checks file
and source hashes around scoring. `score.json` contains the evaluation
event, matches, scope, failures and counterexamples. `status.json` holds
completion and host metrics separately. Compare the training, event, frozen
and score bytes across replays. Manifest metadata can vary by checkout.
Never use inspected holdouts to retune the same campaign. New policies need
new versioned evaluation data.

A separate process serializes the universe. An isolated CPython worker runs
with `-I -S -B`, a minimal environment, fresh directory, empty package
initializers, only the three learner modules and the generic fitter. The
supervisor obtains the registry from another isolated invocation.
The scorer, expected answers, tests and legacy domains are absent from this
installation. Audit hooks restrict file, import, process and network access.
Tests inject both an answer import and an absolute file read. The experiment
trusts CPython, the audited worker, bootstrap, adapter and supervisor.
Python audit hooks cannot contain malicious native code or a hostile host.
The scorer shares the validated interpreter but computes reference values
independently. The fixture designers knew the targets.

### Gate 1 evidence

The clean smoke suite at `bbac8396da1c7ea128ff9732cd2a080ad3f1dca5`
trained on all 76 labeled simple graphs of orders 0 through 4. It generated
1,030 trees, rejected 638 for unused inputs and 144 for depth, retained
248 concepts and performed 190,304 local evaluations. Of 276 questions over
24 scalars, 156 involved constants, 33 repeated identical observations and
83 were inconsistent. Four orientation variants fit one identity.

| Public behavior | Representative ID | Cost | Exact matches |
|---|---:|---:|---:|
| Vertex count, direct cardinality baseline | 0 | 2 | 5 |
| Edge count | 86 | 8 | 2 |
| Degree | 24 | 6 | 14 |
| Degree sum | 134 | 9 | 2 |
| Common neighbors | 572 | 10 | 8 |

Full representative programs in table order, followed by the two
orientation alternatives for the fit, are shown below. Each line is one
input to `parse` with arities 0, 0, 1, 0, 2, 0 and 0 respectively.

```jsonl
["count",["items"]]
["count",["filter",["pairs"],["rel",["fst",["var",0]],["snd",["var",0]]]]]
["count",["filter",["items"],["rel",["var",0],["var",1]]]]
["sum",["map",["items"],["count",["filter",["items"],["rel",["var",0],["var",1]]]]]]
["count",["filter",["items"],["and",["rel",["var",0],["var",1]],["rel",["var",0],["var",2]]]]]
["count",["filter",["pairs"],["rel",["snd",["var",0]],["fst",["var",0]]]]]
["sum",["map",["items"],["count",["filter",["items"],["rel",["var",1],["var",0]]]]]]
```

ID 86 filters each possible unordered pair once. ID 134 sums the counts of
incoming neighbors over all items. They share no aggregate. Each incident
edge contributes once at each endpoint. The fitter returned slope 2 and
intercept 0 for every combination of inputs 86 or 88 and outputs 134 or 136.
The complete input multiset for each fit follows.

| Input | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Output | 0 | 2 | 4 | 6 | 8 | 10 | 12 |
| Multiplicity | 5 | 10 | 18 | 21 | 15 | 6 | 1 |

For comparison, the proposed affine dependence of 86 on 0 fails at
training indices 0, 1 and 3. The observations (0, 0) and (1, 0) imply zero
slope, while the third is (2, 1).

| Run | Result | Seconds | Peak worker MiB |
|---|---|---:|---:|
| Standard | All five behaviors and all four fits agreed on every case | 2.531 | 24.60 |
| Renamed | Same matching IDs after changing labels and reversing carrier, row and graph order | 2.594 | 24.48 |
| Unrelated | Both directions of strict divisibility recovered on 15 arguments in three fresh fixtures after seven development fixtures, sampled only | 0.423 | 13.37 |
| Without pair construction | Edge count and the handshake fit disappeared. The other four remained. The ablation passed its control and missed the full gate as expected. | 2.437 | 23.36 |

Every graph run covered all 1,024 labeled simple graphs of order five,
including empty and complete graphs, 5,120 vertex arguments and 25,600
ordered pairs including the diagonal. A decoy comparing degree sum with
edge count failed 2 against 1 on the single-edge graph. In the directed
control the first item had one multiple and two divisors. Pair projections
can be order-sensitive for asymmetric relations. Only the tested behaviors
are claimed. The public finite check establishes controlled rediscovery.

Measured on Windows x64, Python 3.11.9. Standard frozen SHA-256
`cd6be7eafa7a7984c6dabfb57e159a2e74530864abe7bf733c49894a455a5177`.
Both a separate Python 3.11.9 working-tree replay and a clean Python 3.9.13
replay matched all 16 deterministic files byte for byte. Replays after
inspection are regression checks. The installed wheel passed on both
versions. The Phase 0 fast job passed 101 pytest cases and 52 ledger checks.
The clean full job passed the same 101 tests, 63 ledger checks and all seven
additional manuscript, witness, adversarial and certificate checks.

## Autonomous discovery, Phase 2

Reproduce the comparison from a clean checkout. Each command creates a
separate ignored run. Both strategies finish training on every requested
fixture before any public scoring starts.

```bash
python -X utf8 tools/discover.py --strategy compare --case suite --preset smoke --hash-seed 17
python -X utf8 tools/discover.py --strategy compare --case suite --preset smoke --hash-seed 79
python -m pytest -q tests/test_discovery_optimization.py
```

The default strategy remains `baseline`. Use `--strategy optimized` for a
single arm and `--train-only` to keep scoring closed. The version 2 record
preserves the Phase 1 split, cost rules and per-arm caps. Each comparison
writes `baseline/`, `optimized/` and `comparison.json`. The comparison
checks frozen digests, complete vectors, minimum cost at each depth bound,
recovery IDs, shadow membership, split witnesses, macro check counts and
fitted relationships. A missing check or a failure to reduce interpreter
calls fails the comparison. Runtime and peak memory are host metrics.

### Exact reuse and sampled agreement

* [Grammar](lakatos/discovery/grammar.py) indexes terms by sort and cost.
  It joins compatible buckets in the same order as the reference Cartesian
  product. Both arms enforce the same scope and depth criteria.
* [Exact keys](lakatos/discovery/normal.py) include arity and the entire
  tree. De Bruijn slots already remove names from bound variables. Free
  arguments keep their order. Equal-sort equality and conjunction of total
  pure predicates commute. Relation membership remains ordered. A worst-case
  fuel bound covers both branches, so a cache hit cannot conceal step
  exhaustion from a change in short-circuit order.
* [Search](lakatos/discovery/search.py) memoizes only exact keys within one
  run. Every alias retains its original AST, charged work, observations and
  `exact_alias_of` reference. Scalar fitting still considers all original IDs.
* [Fingerprints](lakatos/discovery/fingerprints.py) group the remaining
  expressions on the first training state. All shadows survive. The existing
  selector uses already charged predictions to choose a distinguishing
  observation from the remaining training states, preferring the least
  expensive design and then the smallest worst surviving group. Each state
  costs one plus its carrier size and row count. Refinement processes all
  remaining states. No sampled agreement establishes an identity, and no
  state-query savings are claimed.
* [Macros](lakatos/discovery/macros.py) factor a varying unary expression
  already nested in a generated closed consumer. The least-cost eligible
  body wins, followed by consumer cost and structural serialization. Both
  the enclosing binding context and the whole program call the definition.
  A call-free body and distinct parent IDs keep the dependency graph acyclic.
  The scorer reconstructs the parents, checks costs, validates the complete
  expansion and compares lexical call execution with direct interpretation.
  Two additional program records count against the candidate cap.

Normal runs still use isolated Python. For explicit learner hash replays,
`-I` would ignore the seed. The launcher instead uses `-s -S -B` with an
allowlisted environment and the same disposable installation, audit hooks
and process limits. The bootstrap removes the seed before importing the
learner. A hash probe in host metadata confirms the interpreter used a
different hash function initialization. Both modes reject the deliberately
injected import and absolute answer-file read.

### Gate 2 evidence

The frozen implementation is `1740ea0972c87aa557c6873365f30a60f7c86d7a`.
The public Phase 1 fixtures are regression data. The tiny control enumerates
every directed relation, including loops, over carriers of orders zero
through two. Across those 19 states, both arms recovered 0, 2, 2, 6, 66 and
67 distinct behaviors at respective depth bounds 1 through 6. The comparison
uses only directly evaluated representatives in the optimized arm. It
matched the cheapest cost at every bound. Interpreter calls fell from
12,936 to 4,670.

| Standard training workload | Baseline | Optimized |
|---|---:|---:|
| Explored trees | 1,030 | 1,030 |
| Rejected for depth or scope | 782 | 782 |
| Directly evaluated trees | 248 | 101 |
| Exact aliases | 0 | 147 |
| Deferred pilot shadows | 0 | 98 |
| Final observed behavior classes | 28 | 28 |
| Raw training states | 76 | 76 |
| Scalar questions | 276 | 276 |
| Total candidate charges | 1,306 | 1,308 |
| Learner wall seconds | 0.875 | 0.390 |
| Learner peak committed MiB | 11.10 | 11.14 |
| End-to-end seconds | 2.704 | 2.249 |
| Largest worker peak committed MiB | 24.78 | 24.59 |

The typed join skipped 472 incompatible-sort and 722 incompatible-cost
operand combinations before tree construction. These counts are separate
from the rejected full trees. Deferred IDs are a subset of evaluated trees.
The optimized worker made 126,339 fewer interpreter calls on the standard
case, a 66.39% reduction. Timings are individual observations on Windows
x64 with Python 3.11.9, hash seed 17. They include launch overhead.

| Fixture | Baseline calls | Optimized calls | Verified macro comparisons |
|---|---:|---:|---:|
| Standard | 190,304 | 63,965 | 2,200 |
| Renamed and reversed | 190,304 | 63,965 | 2,200 |
| Strict divisibility | 7,784 | 2,699 | 20 |
| Pair source disabled | 177,056 | 57,534 | 2,200 |

All five public graph behaviors and all four orientation variants survived.
The pair ablation again lost edge count and the handshake fit. All 32
training, event, frozen and score files matched across hash seeds 17 and 79.
The standard optimized frozen SHA-256 was
`17bc133d9b5f9243104b9c45b2f9dce2d947e6e2f06d8481fda9336bf59401a7`.

**Recoverable coincidence.** IDs 0 and 1 both returned zero on the empty
carrier. The selector chose training state 1 with one item and no relation
rows. ID 0 returned one and ID 1 returned zero. Both survived the split.
The attempted affine fit from 0 to 1 was rejected at indices 0, 1 and 2
with observed pairs (0, 0), (1, 0) and (2, 1).

**Learned definition.** The search promoted ID 24, a six-node incoming
neighbor count, from the measured tree in ID 134. The two generated uses
return the bag of counts and its sum. Their compact forms follow.

```jsonl
["map",["items"],["call",24,["var",0]]]
["sum",["map",["items"],["call",24,["var",0]]]]
```

The definition costs six nodes. Each call costs one reference and one
argument. The total is 6 + 4 + 5 = 15 nodes compared with 8 + 9 = 17
when expanded separately. These are nested consumers of one learned
measurement. The measured reduction in search calls comes from exact
memoization. Macro expansion checks are counted separately in evaluation.

Verification on this revision passed 133 pytest cases, 52 fast ledger
checks, 63 full ledger checks and all seven additional full-job scripts.
The installed wheel executed both search modes and macro verification on
Python 3.9.13 and 3.11.9. The proof boundary is unchanged.
