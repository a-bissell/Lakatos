# Lakatos magnetics

**Through Task 6 · 22 December 2026.** Two Mn₂TiSn relaxations still
give distinct moments at 4.21 Å on a denser grid. In the pilot strain
scan the two paths differ at 4.25 Å and first agree at 4.27 Å.
The [new study](stability.md) explains why the energy crossover
remains unresolved.

[How to use Lakatos on a materials question](walkthrough.md) takes
you from a one-line counterexample test to the new calculations.

## Open the studies

For **Task 6**, the last command below generates a standalone explorer.
The [Task 6 raw archive](mn2tisn-stability.zip) contains the new inputs,
logs, process records and XML.

**Through Task 5**, download [magnetics-offline.zip](magnetics-offline.zip), extract the
whole archive and open `index.html`. It contains six standalone explorers,
the CSV of all eleven Quantum ESPRESSO runs and the expanded strain kit.
The kit includes 27 VASP starting configurations, 597 comparisons and
the elastic model estimates. The inputs and complete PWscf output logs
for the pilot are in [mn2tisn-pilot.zip](mn2tisn-pilot.zip).

| Stage | Study and replay instructions | Recorded result |
|---|---|---|
| Pilot | [Electron counts and counterexamples](#original-pilot) | [JSON](results.json) |
| 1 | [Multiple offsets and their predictive limits](branches.md) | [JSON](branches.json) |
| 2 | [Elemental prediction and matched substitutions](composition.md) | [JSON](composition.json) |
| 3 | [Six frozen predictions against external DFT](challenge.md) | [JSON](challenge.json) |
| 4 | [Competing magnetic states and a thin-film test](magnetic_states.md) | [JSON](magnetic_states.json) |
| 5 | [Endpoint protocol](endpoint_protocol.md) and [Mn₂TiSn relaxations](endpoints.md) | [JSON](endpoints.json) |
| 6 | [Strain paths and sampling controls](stability.md) and [protocol](stability_protocol.md) | [JSON](stability.json) |

## Replay the complete series

Run these checks from the checkout root with CPython 3.11. They use
the committed inputs and need no network, packages or DFT executable.
For new electronic structure calculations see the [protocol](endpoint_protocol.md).

~~~sh
python -B -S -m domains.magnetics --check
python -B -S -m domains.magnetics.branch_study --check
python -B -S -m domains.magnetics.composition_study --check
python -B -S -m domains.magnetics.challenge --check
python -B -S -m domains.magnetics.magnetic_states --check
python -B -S -m domains.magnetics.endpoints --check
python -B -S -m domains.magnetics.stability --check --html Mn2TiSn-stability.html
~~~

The offline bundle captures the outputs at
[ac35c5e](https://github.com/a-bissell/Lakatos/commit/ac35c5e120d42e75646e51b6b0e3bc99a4715977).
The study pages describe data sources and licenses. Keep new solver
runs and scratch data under `.runs/` to separate them from frozen evidence.

## Original pilot

**Can a simple electron-count rule survive a change in chemistry?**

**Retrospective DFT pilot, 21 December 2026.** Lakatos recovered a known
Slater–Pauling relation. The claim that all cubic full Heuslers in this
sample follow it failed. A second, narrower claim based on composition
also failed. The next question is whether a descriptor available before
a calculation can predict where the relation applies.

### Reproduce the pilot

From the checkout root with CPython 3.11, no network or packages required
for the first command. The last command uses the repository's test extra.

```sh
python -B -S -m domains.magnetics --check --html Heusler-explorer.html
python -m pytest -q tests/test_magnetics.py
```

Use `--json PATH` for a new report. The check compares the complete
deterministic [result](results.json), including the input hashes, first
failures, search results, counts, and changes in verdict between sources.
The explorer runs locally. Select **Inspect the 91% miss** to see why
the cutoff did not transfer to vanadium. The sliders change the descriptive
plot, leaving the precomputed test table fixed.

### Evidence and limits

The candidates predict the signed spin moment in Bohr magnetons per formula
unit from three site valences. For a formula X₂YZ the selected expression is

```text
M = 2 v(X) + v(Y) + v(Z) − 24 = Nv − 24
```

The fitter received the individual site valences, with no total or target
coefficients. The designers knew the answer and the source paper discusses
the rule. This is a recovery test of a constrained search, with no claim
to novelty or blind validation. The paper has signed moments. For the
external panel and the plot, compare magnitudes. Agreement with an integer
moment alone cannot establish a half-metallic gap.

| Evaluation | In band | Selected / available | Median absolute error on selected (μB) |
|---|---:|---:|---:|
| Original fit, tables I and III | 13 | 15 / 15 | 0.058 |
| Same paper, tables IV and V | 6 | 15 / 15 | 0.223 |
| New formulas, unrestricted | 146 | 313 / 313 | 0.2152 |
| New formulas, first restriction | 82 | 211 / 313 | 0.7141 |
| New formulas, revised restriction | 66 | 124 / 313 | 0.12165 |

The tolerance is an analyst-selected **±0.15 μB** inclusive. It measures
agreement at a useful reporting scale. It has no statistical confidence
interpretation. The fixed equation covers 131, 146 and 156 of the 313
new formulas at 0.10, 0.15 and 0.20 μB. The inputs are calculated moments,
with no per-row uncertainty. A miss refutes a claim about these values
at the stated tolerance. It does not settle a physical mechanism.

### What the learner did

1. **Search.** [Integer consensus fitter](../../lakatos/empirical.py).
   Each of three weights ranges from −3 to 3 and the intercept from −64
   to 64, including constant models. All 44,247 scores use integer ticks
   of 0.0001 μB. Maximize support, then minimize total absolute error.
   Refuse a tied best score or a fit without a strict majority. In 99
   permutations of the training responses (seed 1907), the largest support
   was 7. This is a sanity check, with no adjustment for the choice of data
   or search language.
2. **Attack and repair.** The [domain](../../domains/magnetics/pilot.py)
   uses the existing sampled refuter and `repair_domain(require_exact=False)`.
   It tries at most two threshold conditions over site valences or total
   electron count, drawn from calibration values. Each subset needs at
   least four examples. Equivalent subsets keep the shortest conjunction,
   breaking ties in generation order. The engine seeks broad coverage and
   excludes previous witnesses. There is no exhaustive physical verdict.
3. **Change chemistry.** On the fit tables the first counterexample is
   Co₂TiAl. Restricting to v(Y) ≥ 5 retains 13/13 in band. On tables IV and
   V the first miss is Rh₂MnIn, with 4.223 versus 4.000. Recalibrating
   the restriction on all 30 rows yields v(Y) ≥ 5 and Nv ≤ 27, covering
   only 10/30. Only the external formulas test this revision. It misses
   58 of 124 selected. The selected equation was never refitted.
4. **Check overlap.** Of 340 external rows, 27 repeat formulas in the paper
   and 313 are disjoint from both original panels. Five of the 27 change
   in-band status. For example, Co₂TiAl is 0.130 in the paper, 1.0000
   in the external source, and 1.00 in the PBE column of
   [Meinert, Table I](https://arxiv.org/abs/1210.7738). Fe₂MnAl moves the
   other way, from 1.979 to 0.0001. Compare structural and magnetic
   configurations before interpreting either difference. The external
   set has 28 binary entries with X = Y. Restricting the new formulas to
   the 285 ternaries gives 134 within tolerance.

### Diagnostic using spin polarization

After inspecting the data we explored reported polarization at the Fermi
level. This and the moment come from the same DFT calculation, so this is
a **retrospective diagnostic**. It cannot save that calculation. On the
313 new formulas the 95% cutoff retains 35, all within tolerance. It
discards 111 other agreements.

We then held out each X element in turn. On the other seven, find the
lowest whole-percent cutoff with at least four accepted observations and
zero misses. Apply that value to the omitted element. Only the polarization
cutoff is fitted in these folds. The equation stays fixed. This is an
exploratory check of transfer within one database after feature selection.

| X omitted | Cutoff (%) | Selected / available | In band |
|---|---:|---:|---:|
| Co | 92 | 10 / 34 | 10 |
| Cr | 92 | 13 / 61 | 13 |
| Fe | 92 | 9 / 42 | 9 |
| Mn | 92 | 13 / 44 | 13 |
| Ni | 92 | 0 / 29 | 0 |
| Rh | 92 | 1 / 20 | 1 |
| Ru | 92 | 9 / 63 | 9 |
| V | 91 | 1 / 20 | 0 |

Of the 56 retained, 55 agree. No nickel formula qualifies. The sole
accepted vanadium formula, V₂CrAl, has Nv = 19 and 91.93% polarization.
Its calculated moment magnitude is 0.9835 μB against a prediction of 5.
A follow-up should check both spin channels, structural order and
competing magnetic states before assigning a cause. The cutoff is not
an established material constant.

### Inputs and attribution

- I. Galanakis, P. H. Dederichs and N. Papanikolaou,
  [Phys. Rev. B 66, 174429 (2002)](https://doi.org/10.1103/PhysRevB.66.174429).
  [Preprint v2](https://arxiv.org/pdf/cond-mat/0205129v2), tables I, III,
  IV and V. [Signed totals](../../domains/magnetics/data/galanakis.csv)
  transcribed once per formula. Co₂MnAl appears twice, and Fe₂VAl is
  qualitative in table III and omitted. Some table V structures use proxy
  lattice parameters. Table IV includes constrained magnetic configurations.
- Citrine Informatics, University of Alabama Heusler database, via
  [matminer heusler_magnetic](https://hackingmaterials.lbl.gov/matminer/dataset_summary.html#heusler-magnetic).
  [Pinned CSV mirror](https://github.com/LaxmanChaudhary1/materials-machine-learning/blob/fcc5f48854d01baee8fc7d9c8811c50edb816e4d/data/heusler.csv)
  (blob `0ead918bb671f723e1a4cb8ce3625f42c00636c1`), 1,153 entries.
  [Projection](../../domains/magnetics/data/l21.csv) selects exactly
  `Full Heusler` and `L21` and retains formula, electron count, moment
  (`mu_b`, not saturation magnetization), and Fermi polarization (%).
  Pass `--verify-raw PATH` with the original mirror CSV to verify its
  SHA-256 and regenerate the projection in memory. The raw CSV is not
  required for ordinary replay. Parsed site valences must reproduce every
  supplied electron count. This pilot uses no NIMS rows or employer data.

The project supplied the conjecture and refutation framework. The site
features, grammar bounds, tolerance, table split, restriction language,
diagnostic and tests were designed for this pilot. Evidence is sampled
and retrospective throughout. There is no change to the frozen discovery
learner. The baseline is Git revision `c34aaed`.
