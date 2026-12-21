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

## Autonomous discovery, Phase 3

From a clean checkout with the environment above, run

```sh
python -X utf8 tools/inquire.py --preset smoke
```

The command prints a new ignored run directory. Use `--out PATH` for a
specific fresh directory or `--train-only` to keep validation closed. Replay
the same code, budget and seeds to reproduce the public results. The
comparison requires all 15 scheduler runs and three controls to freeze
before the first scorer starts. Check `comparison.json` for every result,
including misses. Each case/seed/policy directory records the configuration,
source digests, raw training transitions, event stream, frozen claims, scores
and process status. Compare deterministic files separately from `status.json`.
An incomplete campaign returns 2. A missed agenda gate returns 1. A baseline
may fail to find the targets and still give a valid comparison.

### Inputs, search and limits

| Supplied | Selected or constructed during the run |
|---|---|
| Finite carrier, ordered relation and legal pair toggles with both endpoints | Scalar and unary programs, their observed values and rejected alternatives |
| Count, combination binding, variable lookup, relation membership and conjunction | Subset width, variable wiring and conjunctions within the grammar |
| Conservation, affine dependence, sensitivity, repeated action and conditional schemas | Measured quantities, affine parameters, questions, counterexamples and guarded revisions |
| Agenda weights, sampling schedule, refuter and repair library | Priority order, parent links, predictions and empirical promotions |
| Separate evaluator with named reference functions and independent coverage checks | No proofs. The evaluator labels matches only after freezing |

`measurements.py` enumerates 478 well-typed trees. It binds each selection
once, optionally appends a free argument, and counts satisfying selections.
Every slot must occur. The restricted count costs two nodes plus the width
and predicate cost. Increasing a conjunction by one relation test costs
four nodes. The grammar includes loops, reversed tests and disconnected
conjunctions. Reversal and adjacent swaps probe order dependence. Pilot
collisions keep the discarded tree and its representative in the record.
A pilot can miss a distinction. Neither filtering nor reordering establishes
a universal identity.

The smoke preset caps each run at cost 16, depth 8, 100,000 steps per
measurement call, 10,000 candidates including rejects, 20,000 transitions,
60 seconds, 512 MiB per worker and 16 MiB stored. Research doubles the
candidate, transition, time, memory, storage and round limits. Each action
batch contains 64 sampled rows. A single batch acquisition charges all 64
before the first question. Reusing the batch costs no simulator calls.
Six pilot rows fit candidate programs and affine lines, and two more score
predictions. The agenda in `agenda.py` weights compression and prediction
at 0.24 each, surprise and nontriviality at 0.14 each, coverage and shared
predicate use at 0.12 each and normalized cost at −0.12. The record includes
all components and penalties. Every fifth selection explores randomly.
Development calibration raised the schedule from 12 to 20 selections
before validation to allow four complete exploration intervals. All three
policies share the same budget, batch and automatic follow-up rules.

`inquiry.py` sends relations between measurements to the refuter. A failed
conservation check triggers an existential sensitivity test and a repair
attempt. Repairs compare up to six low-cost varying scalar counts against
one another or zero using equality, inequality and strict order. IDs and
example lists cannot serve as predicates. The repair loop sees the first 48
rows. The final 16 can kill a repair without selecting a replacement.
All training and promotion records stay sampled. An even number of identical
toggles is an identity and an odd number repeats the one-step question.
These periodicity proposals remain visible as redundant controls.

The per-run installation extends the Phase 1 allowlist only in inquiry mode.
The adapter and scorer run in separate processes. A deliberate read of the
scorer fails inside the learner. The installation, audit hook and reviewed
Python are trusted against accidental contamination. They do not form a
security boundary against hostile code. The grammar, synthetic rule family
and benchmarks are public design choices. Treat these cases as inspected
regression fixtures for any future tuning.

### Gate 3 evidence

The clean code revision was `bd2c67e6b29a929035e117589ad953131e500f6e`.
The five seeds were 11, 23, 37, 53 and 71. Each switch run trained on six
atoms. The evaluator covered every directed legal switch on labeled simple
graphs through five atoms. Orders 1–3 have none, order 4 has 24 and order 5
has 1,920. Across 710 distinct endpoint states and 19,392 endpoint vertex
positions, edge count and every degree were conserved. Triangle count
changed on 480 of the 1,944 transitions. The renamed, reordered control
recovered all three behaviors.

**Replay a failure.** In `switch/11/agenda`, measurement 182 counts
three-element selections satisfying all three generated pair tests.
Question 5 asked whether this count stayed fixed. Training row 0 replaced
`tu–zo` and `li–pa` with `tu–pa` and `li–zo`. The count rose from two
to three. The refuter rejected it on the first observation. Child question
6 reused the same program and found changes on 26 of 64 development
actions. Its linked witness replays directly from `frozen.json`. Question
4 was discarded because toggling the same entries twice restores every
state. The seed-11 agenda frozen SHA-256 was
`ef5779aea0b055210c1935c8b415a3c13fa5d04292df4d72c89422887c42b059`.

**Repair and negative controls.** Synthetic development used four atoms.
Question 21 lost pair-count conservation on row 2 when a marked state
gained an edge. After two failed hypotheses, question 23 restricted the
claim to zero self-related atoms. It covered 32 of 64 development actions.
On the exhaustive three-atom fixture, all 12 eligible actions preserved
the count, with varying positive values. All 24 exclusions changed it.
A separate prediction failed on this domain. Question 17 saw changes in
the number of triples adjacent to one argument on 31 development actions
and zero of the 36 validation actions. The failed transfer remains in
`synthetic/11/agenda/score.json`. The null fixture yielded no promotions.

| Policy | Unique validated claims per seed, in seed order | Calls to first per seed | Redundant selections | Training refutations | False validation claims | All three targets |
|---|---|---|---:|---:|---:|---:|
| Agenda | 6, 6, 6, 6, 6 | 64 each | 15 | 65 | 0 | 5/5 |
| Random | 4, 5, 3, 4, 3 | 64 each | 40 | 48 | 0 | 2/5 |
| Low cost first | 6, 6, 6, 6, 6 | 64 each | 60 | 20 | 0 | 5/5 |

Unique counts deduplicate behavior within each run. Redundancy counts
selected duplicate flags, here repeated-action questions. Refutations and
false claims are totals over the five switch runs. The agenda matched
low-cost-first yield and spent fewer selections on redundant questions.
It tested more false hypotheses. Fixed batches preclude a call-efficiency
advantage. These data do not establish a generally superior policy.

The first 18-run campaign took 35.20 seconds on Windows with CPython
3.11.9. The largest worker peak reported by the Windows job was
25,088,000 bytes. The largest attempt stored 314,052 bytes. An unchanged
33.96-second replay reproduced all 109 deterministic files byte for byte.
All 35 refuted conservation questions had a replayable sensitivity child.
All 49 repair steps and 94 promotions retained sampled scope.

Both `python -X utf8 tools/verify.py fast` and
`python -X utf8 tools/verify.py full` passed 209 pytest cases. Fast passed
52/52 checks. Full passed 63/63 checks and seven additional scripts.
`python -X utf8 tools/verify.py wheel` passed on Python 3.9.13 and 3.11.9,
including an installed inquiry run. No proof artifacts changed.

## Autonomous discovery, Phase 4

Use the setup at the top of this guide, then run the comparison from a
clean checkout.

```sh
python -X utf8 tools/represent.py --preset smoke
```

The CLI prints a fresh directory under `.runs`. Use `--out PATH` to
choose an unused directory or `--train-only` to stop before evaluation.
The driver freezes four searches before opening any validation packets.
Inspect `comparison.json` and each case's `manifest.json`, `training.json`,
`events.jsonl`, `frozen.json`, `score.json` and `status.json`. Each
candidate ID indexes the frozen program array. The last event identifies
the selected programs and the parent of the follow-up question. Exit 0
means the finite gates passed, 1 indicates a missed gate and 2 indicates
an incomplete run.

### Representation search and attribution

| Supplied by the experiment | Searched or fitted |
|---|---|
| Ordered lists of opaque tokens before and after a move | Rank-to-rank observations by following each token |
| Arithmetic, tuples, projection, bounded iteration and folding | Update and emission expressions, inverse expressions and literals |
| Raw positions and a separate native positional codec | Native scale selection and an independent arithmetic program search |
| Relative projection grammar, cost proxy and first-return question schema | Projection sources, signs, offsets, translations, fallback, question trigger and forecasts |
| `deck_sim` adapter, structured size families and a separate evaluator | No learned proof. The evaluator checks every starting position at the listed sizes |

The adapter deals round-robin onto the tops of piles and gathers in deal
order. Only the ordered input and output lists cross into the learner.
Training sizes are 8, 16 and 32 for two piles and 27, 81 and 243 for
three. The size families deliberately favor positional structure. They
can indirectly reveal the scale. Case names, pile counts, simulator
formulas and target functions are absent from the installation. A negative
test injects a read of the scorer and requires failure. The process boundary
assumes trusted Python and reviewed code, as in Phase 1.

`representations.py` interprets typed lists with explicit dispatch.
`representation_search.py` tries literals 2 through 6 uniformly. Two is
the smallest nontrivial positive divisor. The same range applies to all
five arithmetic operators. Programs include singletons, unordered pairs
and the ordered product of update and emission expressions. A repeat
applies the update to both the rank and its upper bound, starting at
packet length minus one, and emits before updating. The bound must decrease
to zero. The two expressions can use different operations and constants.
Channels already identifying the input are pruned from larger candidates.
The independent inverse search tries projections and reverse folds using
addition, subtraction and multiplication, up to two operations and one
literal. Every retained lossless program must reconstruct each rank exactly.
Colliding singletons compete only on exact prediction of the next tuple.

`coordinate_model.py` fits the same rule family to every representation.
Each output coordinate reads relative to its own slot, the start or the
end, at offsets from −2 through 2. It may negate and translate the value.
A second projection can handle out-of-range reads. Each translation is the
modal residual. Minimize coordinate misses then rule cost. Share one
program across all widths. There are no index tables or size-specific fits.

The score is a **proxy in units**, with no bitstream or compression claim.
Count one per representation node, including references. Charge one per
projection, offset operation, negation, translation and fallback. Integer
literals and indices add one plus their absolute bit length. An incorrect
destination costs one exception plus one and the absolute error's bit
length. Invalid or noncanonical outputs use the target as the residual.
Lossy models instead pay for each missed tuple and each differing component.
Sum the structural description once across sizes and every correction.
Residuals never repair a scored prediction.

All tracks share the same observations, cost function and resource limits.
The search fits programs independently, then filters the candidate pool
for ablations. Tests also remove the disabled operators before enumeration
and check the resulting programs, models and costs. Disabling explicit
quotient and remainder leaves the native positional comparison available.
Disabling both sources removes positional decomposition from both tracks.

### Gate 4 evidence

The public run used code revision `fc5e2bcfdb215517fcb70504dd80e538485760f8`
and seed 17. Development calibration increased the combined encoder and
decoder cost cap from 24 to 32 so every scale in the search range could
have a full inverse. Other smoke caps were depth 8, 4,096 interpreter steps,
32 iterations, 32 return steps, 10,000 candidates, 20,000 position
transitions, 60 seconds, 512 MiB per worker and 16 MiB stored per case.
Research doubles the candidate, position, time, memory and storage limits.

Each run considered 1,032 encoders. Of these, 26 reconstructed exactly,
10 were evaluated separately as lossy and 996 were rejected. The charged
work, including the 509-program decoder catalog, inverse attempts and
model hypotheses, was 9,030 candidates for two piles and 8,986 for three.
Training plus evaluation used 853 and 9,172 position transitions respectively.
A simulated packet step counts once per position and is shared across fits.

| Track | Two piles, correct out of 68 | Total units | Three piles, correct out of 738 | Total units |
|---|---:|---:|---:|---:|
| Raw positions | 0 | 453 | 2 | 7,415 |
| Native positional | 68 | 18 | 738 | 19 |
| Composed arithmetic | 68 | 32 | 738 | 33 |
| Explicit quotient and remainder disabled | 68 | 18 | 738 | 19 |
| Native positional disabled | 68 | 32 | 738 | 33 |
| Both disabled | 0 | 453 | 2 | 7,415 |

All 26 lossless programs passed all 20,956 validation round trips across
the two original cases. The composed costs comprise seven encoder nodes,
six decoder nodes, six transition units and 13 or 14 constant units, with
zero corrections. Native primitives cost less under this convention. The
best recorded competing rule on the same composed coordinates got 34/68
and 246/738. Mismatched native scales 3 and 2 got 0/68 and 1/738.
Lossy program 26 retained just rank parity. It predicted next parity on
34/68 and 738/738 positions respectively, with no claim to recover ranks.

**One trace.** Program 793 independently combined quotient by two as the
update and remainder by two as the emission. Its decoder repeatedly
doubles the accumulator and adds the next item in reverse order. The
fitted rule reads the next slot, negates it and adds one. At the boundary
it copies the first slot. On 64 cards, zero-based rank 3 encodes as
`[1,1,0,0,0,0]`, becomes `[0,1,1,1,1,1]` and decodes to 62, exactly as
dealt. Program 820 used scale three and translation two. Candidate 16
doubled the rank but failed the bounded inverse search. That rejection
reflects the decoder vocabulary.

An exact composed fit cheaper than the raw baseline triggered a question
about the first simultaneous return of all positions. The fitted maps
predicted 4 and 12 steps for sizes 4 and 64, and 4 and 12 steps for sizes
9 and 729. Repeated simulator calls confirmed all four minima. The fitted
raw model predicted one step each time. Independent relabeling and reversed
size enumeration preserved the full learner event streams and scores.

**Limits.** The same rules got 0/9 and 0/28 positions on the two
off-family packets. On the separate top-two swap they got 1/4 and 1/9.
These misses are retained in the score files. The evidence covers the
listed finite families and a restricted hypothesis class. The public
splits are now regression data. Any retuning needs new validation cases.

The Windows campaign ran in 3.06 seconds on CPython 3.11.9, with a
maximum worker peak of 14,262,272 bytes and at most 510,479 stored bytes
per case. The 3.28-second replay matched all 25 deterministic artifacts.
A Python 3.9.13 development replay matched all 12 training, event and
frozen files across the four cases. Status metadata is excluded.

Both `python -X utf8 tools/verify.py fast` and
`python -X utf8 tools/verify.py full` passed 263 pytest cases. Fast passed
52/52 ledger checks. Full passed 63/63 and the seven additional scripts.
`python -X utf8 tools/verify.py wheel` passed on Python 3.9.13 and 3.11.9
with an installed representation search. No proof claim or proof artifact
was added.

## Autonomous discovery, Phase 5

### Running a campaign

Run these commands from a clean checkout with Python 3.9 or 3.11. Pick
unused paths for the database and export directory. Omit `--stop-after` for
an uninterrupted run. It counts new checkpoints in the current invocation.

```powershell
python -X utf8 tools/campaign.py start .runs/campaign.db --stop-after 2
python -X utf8 tools/campaign.py inspect .runs/campaign.db
python -X utf8 tools/campaign.py resume .runs/campaign.db
python -X utf8 tools/campaign.py replay .runs/campaign.db
python -X utf8 tools/campaign.py replay .runs/campaign.db --job persisted
python -X utf8 tools/campaign.py export .runs/campaign.db --out .runs/report
```

Open `report.md` in the export directory. Each case links to its definitions,
evidence, attribution and replay commands for training and scoring. The
ordered record in `traces.jsonl` includes inputs and rejected candidates.
If a database moves, use its new path in the commands. Inspection and
export read completed work even after an interruption. Resume recomputes
only uncommitted jobs. Replay reruns each selected job using its frozen
dependencies and compares the complete payload, including event order.

Source fingerprints cover exact bytes. Use the same line endings when
sharing a database. To reproduce a recording made with LF, use
`git clone -c core.autocrlf=false` into a new directory. Changing a
fingerprinted file, registry or policy invalidates resume and replay.
Documentation alone can change. Start a new database for a changed policy.

### Checkpoints and isolation

SQLite schema 1 commits each job and its progress marker in one transaction.
A digest chain binds the policy and semantic payloads. Separate checksums
protect host metrics, which do not affect replay equality. The store checks
schema, size, order, hashes and stale writers. It detects accidental damage.
It cannot authenticate a malicious rewrite of the entire database.

The frozen FIFO queue has five development jobs, then five isolated scoring
jobs. The first synthetic batch supplies up to 16 distinct definitions
from supported development questions, in order. The next learner receives
only syntax-checked expressions from that prior. Each occupies a search
slot. No source ID, score, verdict or witness accompanies it. The controller
retains the dependency links. No evaluation feeds back into training. The
controller, Python installation and reviewed worker code remain trusted.

The smoke policy caps each case at 10,000 candidates, 20,000 queries,
60 seconds, 512 MiB per worker and 16 MiB of worker artifacts. The campaign
database has a separate 16 MiB cap, excluding temporary SQLite journals.
Action and packet cost limits are 16 and 32 respectively, depth 8 for both.
Action evaluation allows 100,000 interpreter steps and 20 agenda rounds.
Packet evaluation allows 4,096 steps and a 32-step return horizon.

### Gate 5 evidence

The Windows run used clean code `c33dbe359dd3559f27886a10a9cfa4c55b6497ea`.
The public fixtures are regression data. The graph switch run (seed 11)
matched edge count, per-vertex degree and triangle sensitivity over
1,944 transitions. Three-pile program 820 (seed 17) predicted 738/738
destinations and both return times. It missed all 28 off-family positions.

In the first synthetic run (seed 11), M4 counted related unordered pairs.
Q21 asked whether that count stayed fixed. Row 2 changed it from zero to
one. Q22 tested sensitivity. The learner used pre-state predictions to
choose row 52 from the reserved batch, splitting six hypotheses evenly.
The count stayed at three. Q23 restricted conservation to states with no
self-loops (M1 = 0). Its training evidence remains sampled. The independent
finite check found zero failures in 12 applicable transitions and excluded
24. Q17 failed validation because its target never changed there.

| Synthetic run | Definitions | Candidates | Training calls | Questions including follow-ups | Unique validated claims | False claims |
|---|---:|---:|---:|---:|---:|---:|
| Prior, seed 11 | 478 | 678 | 64 | 27 | 8 | 1 |
| Fresh, seed 23 | 64 | 155 | 64 | 24 | 8 | 0 |
| Reuse, seed 23 | 64 | 273 | 64 | 26 | 10 | 0 |

The two seed-23 runs used identical observations and limits. Eight earlier
definitions entered the reuse run. M182, a count of mutually related
triples absent from the fresh prefix, became M3. Q15 tested whether it
could change. Six validation transitions showed a change. The two
development seeds shared five transitions on four items. Validation used
three items. Prior construction cost extra, and reuse consumed more
candidates. One comparison cannot establish a general advantage, blind
transfer or a theorem.

The local CI smoke, a pause after job two and a forced process exit
between insert and progress update during job four all yielded identical
ordered payloads after recovery. The crash retained three completed jobs.
Python 3.9.13 replayed all ten jobs recorded on 3.11.9. A clean LF clone
took 5.56 seconds to run and 5.21 seconds to replay, with a peak worker
of 25,985,024 bytes. The LF and Windows recordings agreed on all events
and scores. Their different source fingerprints produce different digests.

Both `python -X utf8 tools/verify.py fast` and
`python -X utf8 tools/verify.py full` passed 289 tests. Fast passed 52/52
ledger checks. Full passed 63/63 plus all seven additional scripts.
`python -X utf8 tools/verify.py windows` passed 289 tests and 4/4 ledger
checks on the LF checkout. `python -X utf8 tools/verify.py wheel` passed
on Python 3.9.13 and 3.11.9.

### Bounded repetition

`python -X utf8 tools/campaign.py soak .runs/ten --preset ten-minutes`
repeats the frozen plan in separate databases for 600 seconds, reopening
each trial and comparing completed digests. It records progress in
`progress.jsonl`, preserves the last checkpoint and writes `summary.json`.
The database budget is 1 GiB. The optional day preset uses 86,400 seconds
and 16 GiB. Run it explicitly with
`python -X utf8 tools/campaign.py soak .runs/day --preset day`.
The fast CI step starts and inspects one campaign. The day preset was
not started.

The local soak ran for 600.016 seconds. All 121 completed trials matched
the uninterrupted digest. The deadline left three jobs committed in trial
122. All 122 databases reopened. Resuming a copy of the last database
reproduced the same ten payloads. Peak worker memory was 25,042,944 bytes
and the retained databases occupied 20,910,080 bytes.

## Autonomous discovery, Phase 6

The public harness is runnable. A blind study and any Level 4 result
remain pending. No independently withheld generator has been supplied.

### Reproduce the public rehearsal

Use a clean checkout with LF line endings, for example a clone made with
`git clone -c core.autocrlf=false`. Work from the root with CPython 3.11.
Use new directories. Registration freezes the code, prior, input contract,
thresholds and budgets before study generation. The public fixture command
writes training observations and a separate answer file.

```sh
python -X utf8 tools/transfer.py register .runs/phase6-plan
python -X utf8 tools/transfer.py public .runs/phase6-plan .runs/phase6-development
python -X utf8 tools/transfer.py train .runs/phase6-plan .runs/phase6-development/training.json .runs/phase6-cohort
python -X utf8 tools/transfer.py replay .runs/phase6-plan .runs/phase6-cohort
python -X utf8 tools/transfer_evaluate.py .runs/phase6-plan .runs/phase6-cohort .runs/phase6-development/answers.json .runs/phase6-results
```

Open `report.md`, `summary.json` and `records.json` in the results directory.
Each record's zero-based index and arm identify the cohort directory, for
example `00-agenda`. Its ordered `events.jsonl` contains proposals, rejections
and witnesses. `frozen.json` binds definitions, decisions and observation
digest. The complete cohort seal covers all 60 trials. A separate receipt
binds time and memory measurements. Replay compares the ordered semantic
artifacts, excluding host telemetry. Exit zero means the command completed.
Pilot indicators are separate from execution status.

### Contract for an independent evaluator

1. Before accepting any new cases, give the independent designer the frozen
   revision, registration directory and digest of `plan.json`. Retain that
   digest independently. A documentation-only commit preserves replay.
   Changes to registered source bytes invalidate the plan.
2. Use a separate private environment to construct 10 positive cases across
   at least two generator families and five nulls. Withhold at least one
   entire positive generator family from the implementation team. Record
   authorship, generator versions, family boundaries, private seeds and
   custody outside the learner workspace. New seeds from a public mechanism
   only test instance generalization.
3. Submit only `training.json` to the training host. Keep the answer file,
   reference code and private seeds on the evaluator host. The two public
   example files show the wire format. Do not run the public generator for
   an independent study. Use the same train and replay commands with the
   independent input file. Retain the receipt before releasing the cohort.
4. On the evaluator host check the registration and cohort digests against
   the original receipts. Run `transfer_evaluate.py` with the private answer
   file only after the full cohort is sealed. Retain the entire output
   privately, including failed predictions and counterexamples. Review
   independence and family provenance separately before interpreting any
   threshold. The program cannot certify those conditions from a flag.

The wire format uses UTF-8 JSON. Hash the bytes produced by
`tools.discover.encode` (sorted keys, compact separators, ASCII escapes,
no nonfinite numbers or trailing newline). Use SHA-256 hexadecimal digests.

| Artifact | Required fields |
|---|---|
| Training envelope | `plan_sha256`, `key_sha256` of the full answers object, `cases` |
| Answers envelope | `plan_sha256`, `cases_sha256` of the cases array, `kind` set to `external`, `withheld` family names, `keys` aligned by case index |
| Training case | 64 ordered raw transitions with distinct sources on one fixed four-atom carrier |
| Raw transition | `before` and `after` contain `items` and `relation`. The nonempty `action` lists toggled ordered pairs. Use symmetric relations, both orientations of each link and one entry per loop |
| Answer key | `family`, `rows` covering exactly one nonidentity successor for each of the 64 three-atom states, and `target` |
| Target | JSON null or an object with a bounded scalar `measurement` and independent `values` pairs in validation row order |

The six independent bits of a three-atom state are three loops and three
unordered links. A plant must vary across states, be conserved in training
and validation, and agree with the reference on every validation endpoint
and all six orderings of each source. A questioned measurement must meet
the same behavioral comparison for concept recovery. Invariant recovery
also requires supported nontrivial conservation. An invalid plant or
incomplete design stops evaluation. Record infeasibility separately with
independent justification. Never drop a failed case to improve the rate.

### Registered comparison and trust boundary

A fixed Phase 5 development job (synthetic seed 11) produced eight reusable
definitions from 678 candidates. The controller takes up to 16 distinct
targets of supported development questions, in order. These macros expand
to complete measurement expressions and pay their full cost. They occupy
slots in the 64-definition limit. The no-reuse arm starts with an empty
library. All other arms share the same definitions. Random selection and
simple lowest-cost-first enumeration operate on the same question pool
as the agenda. The learner seed is 23 in every arm. Each gets 64 raw
observations, eight pilot rows, 20 agenda selections plus follow-ups,
10,000 candidates, 20,000 queries, cost 16, depth 8 and 100,000 interpreter
steps. Worker limits are 60 seconds, 512 MiB and 16 MiB of output.

The controller replaces atom strings with ordinal positions and sorts
relation entries. Time order and atom binding remain meaningful. Only raw
rows, limits, public seed, policy and expanded definitions enter each
fresh learner process. The isolated installation excludes evaluators,
generators, keys, case names and private seeds. The audit tests attempt
file reads, imports and inherited environment access. These checks assume
reviewed Python, a trusted controller and honest input construction. They
cannot exclude deliberate encoding in transition order, hostile code or
rewriting both the artifacts and their digests. An independent study
requires separate environments even when all canaries pass.

The primary pilot requires at least six agenda recoveries among ten
positives, a recovery in a withheld family, a verified generated follow-up
on a positive and no unsupported theorem promotions. The evaluator rejects
nonempirical promotions. Null false discovery counts failed supported claims
over all supported null claims. True incidental findings remain separate.
Depth counts verified reuse and refutation-to-child edges. Gain is a proxy
for literals saved by the best scalar copy rule after charging its syntax
and one copy instruction. The first verified question is indexed from one.
Wall time measures batch availability because the learner returns all
questions together.

### Gate 6 public evidence

The frozen code revision was `3d15bc0e04437e65084d95bc3d8397ad6e8e1ded`.
The public generator used seeds 601 through 615. The first eight training
rows in each positive case preserve both candidate counts. Exchange moves
marks while perturbing links. Rotation permutes links while perturbing
marks. Null successors are drawn without conditioning on a target. The
prior already contained both planted measurements. These are public
regression cases for finding the applicable invariant in a new action.

| Arm | Concepts | Invariants | Unique findings / questions | False / supported | Null false / supported |
|---|---:|---:|---:|---:|---:|
| Agenda | 10/10 | 10/10 | 141/430 | 4/145 | 0/47 |
| Random | 8/10 | 4/10 | 42/338 | 1/43 | 0/8 |
| Cost first | 10/10 | 10/10 | 135/420 | 0/135 | 0/45 |
| No reuse | 10/10 | 10/10 | 110/395 | 0/110 | 0/35 |

For agenda, each family scored 5/5 (descriptive Wilson 95% interval
56.6% to 100%). The pooled interval was 72.2% to 100%. Related instances
can share behavior. The 79 verified positive follow-ups and 47 incidental
null findings all concerned sensitivity. The agenda tied both
deterministic controls on invariant recovery and made four failed claims
about changing triangle counts. On three atoms, rotating the links keeps
the total fixed, so a complete triangle cannot appear or disappear.
The random arm had one such miss. All failed claims remain in the record.

In `00-agenda`, Q0 recovered loop conservation. Q1 tested a different
reused count, M7, the number of related unordered pairs. The first eight
rows agreed. Training row 8 changed it from five to three. Child Q2 asked
whether change was possible. Independent evaluation found 43 changes in
64 transitions. The learner also discarded M8, the carrier size, because
it was constant on the fit rows. All training evidence stays sampled.

Training took 14.20 seconds and scoring took 4.13 seconds on Windows.
Learner and scorer worker peaks were 14,016,512 and 17,985,536 bytes.
CPython 3.11.9 and 3.9.13 reproduced all 60 trials with the same decisions and ordered
event streams in 14.93 and 16.49 seconds. The semantic cohort seal was
`80e379a39647f0fc86722170e7def6cae01c9901ad465b08f064f8bf3613c155`.

The clean baseline passed 289 tests and 52/52 checks. Both
`python -X utf8 tools/verify.py fast` and
`python -X utf8 tools/verify.py full` passed 342 tests including the 53 new
transfer tests. Fast passed 52/52 ledger checks and full passed 63/63
plus all seven additional scripts. No proof artifacts changed.
