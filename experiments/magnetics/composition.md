# Does elemental chemistry improve prediction in regular Heuslers?

**Task 2 · Retrospective DFT study.** Adding X-site electronegativity to
a simple valence model recovered ten near-zero moments and lost six
previous hits. On whole substitution series that moved the score from
162 to **166 of 313**. Mean absolute error rose slightly. The extra hits
disappeared when holding out X or Y elements.

A different question looks more promising. When Fe is replaced by Ru or
Co by Rh, can we predict **which substitutions cause a substantial drop**
in the calculated moment? The screen below gives six further test pairs.
One striking counterexample to the broader claim also exposed a large
disagreement between calculations for the same formula.

[Task 1](branches.md) · [Recorded results and pairs](composition.json) ·
[Algorithm](../../domains/magnetics/composition.py) ·
[Substitution tests](../../domains/magnetics/substitutions.py) ·
[Elemental data and source license](../../domains/magnetics/data/elements.md)

## Reproduce

From the project root with CPython 3.11, no external packages or network
are required for the study. Use the repository test extra for pytest.

~~~sh
python -B -S -m domains.magnetics.composition_study --check --html Heusler-composition.html --predictions predictions.csv
python -m pytest -q tests/test_magnetic_composition.py tests/test_magnetic_override.py tests/test_magnetic_elements.py
~~~

The HTML works offline. Switch panels or inspect the restored Fe₂MnAl pair.
The CSV includes every held-out prediction, its group and both fitted rules.
The check reproduces the entire JSON including a SHA-256 of that CSV.
Use `--json PATH` to save another copy.

## Absolute moment prediction

Predict the magnitude of the calculated spin moment in μB per formula unit.
A hit is within ±0.15 inclusive. The tolerance is our reporting choice.
The pilot's 313 regular L2₁ entries exclude all formulas in the Galanakis
panel. These entries were already examined in the pilot and Task 1. We keep the
learner frozen and perform an empirical search in the magnetics domain.

Our primary split holds out each **pair of X and Y site valences** as
one group, including every Z and any isovalent X alternative. For example,
Fe₂ScZ and Ru₂ScZ go into the same test fold. In the XY split only
the exact X and Y species are grouped. Site folds omit all instances of
one element on that site at a time. Every row is scored once per split.
An element withheld on one site may occur on another.

| Held out | Folds | Fixed \|Nv − 24\| | Valence | Enriched | Enriched minus valence |
|---|---:|---:|---:|---:|---:|
| X and Y valences | 45 | 146 | 162 | 166 | +4 |
| X and Y species | 57 | 146 | 162 | 166 | +4 |
| X species | 8 | 146 | 136 | 133 | −3 |
| Y species | 8 | 146 | 162 | 159 | −3 |
| Z species | 9 | 146 | 162 | 171 | +9 |

The primary difference comes from four of 45 folds. The changes by
(vX, vY) are (8,3) +6, (8,4) +3, (8,5) −2 and (10,5) −3. All other
folds tie in hit count. The ten gains are all at observed magnitudes
≤0.15. On the 246 rows above that band the score falls from 115 to 112.
Median absolute error improves from 0.1290 to 0.1132, while mean absolute
error increases from 1.32490 to 1.33434. These repeated splits are
sensitivity checks on the same data. They cannot establish a general gain.

### How little information does the rule use?

Both models default to |Nv − 24|. The training search can replace that
prediction by a single constant in 0 to 10 μB at 0.05 steps, under one
inequality or a conjunction of two. A split uses ≤ or > at a training
value below the observed maximum. Keep the baseline if no gain is possible.
For tied hit counts prefer fewer tests, then fewer elemental tests, fewer
lost baseline hits, smaller constant and finally deterministic enumeration
order. There is no second stage selecting descriptors on the test set.

The valence inputs are Nv, vX, vY, vZ and their three signed site
differences. The enriched search allows **one** elemental test in place
of a valence test, with thresholds learned afresh in each training fold.
For period, covalent radius, Pauling electronegativity and atomic mass we
use the three site values, all three signed differences and their absolute
values. Orbital inputs are the tabulated s, p, d and f counts at each
site. Only ordered symbols enter the feature builder. No calculated
compound properties, polarization or measurement metadata are inputs.

Across the primary folds, allowing only one extra descriptor family at
a time gave 162 for period, 156 for radius, 166 for electronegativity,
156 for mass and 156 for orbital counts. The full search chose this
exception in 43 of the 45 fits and also on the whole sample.

> Predict zero if vX − vY > 3 and χX > 1.88. Otherwise use |Nv − 24|.

The matched valence fit predicts zero for vX > 9. Elemental thresholds
can stand in for identity. In this sample χX > 1.88 simply selects Ni,
Ru and Rh. These results give no causal interpretation to that cutoff.

As a separate control with free-valued predictions, take the median of
the five closest training moments, including all ties at the fifth
distance. Distance is the sum of absolute site-valence differences,
optionally adding the sum of absolute site-period differences. Adding
period improves primary hits from 40 to 52 and mean absolute error from
1.09615 to 1.03193. The error reduction and low hit count illustrate why
the choice of loss matters.

### Information versus prediction

For each signature, place a width-0.30 window to cover the most observed
magnitudes and sum over signatures, as in [Task 1](branches.md). This
uses every answer. The ceiling applies to one deterministic function on
the panel. Cross-validation fits different functions in different folds.

| Inputs appended to site valences | Signatures | In-sample ceiling |
|---|---:|---:|
| None | 117 | 254 |
| Period of X | 141 | 276 |
| Period of Z | 266 | 286 |
| Period of X minus period of Z | 283 | 296 |
| Both periods | 313 | 313 |
| Covalent radius of X minus radius of Z | 313 | 313 |

One radius difference already separates every valence collision on this
sample. A lookup table can therefore memorize all 313 results. The
held-out scores show how little that fact says about generalization.

### Source checks

Purge every training row sharing an X and Y valence pair with any test
formula in the given paper, then refit once per paper. The panels are
retrospective, small, selected and overlap in chemistry. The Faleev
test here uses only the 32 endpoints of its matched Fe/Ru and Co/Rh pairs.
The Galanakis signed totals are converted to magnitudes.

| Source | Train | Test | Fixed | Valence | Enriched |
|---|---:|---:|---:|---:|---:|
| Galanakis | 251 | 30 | 19 | 8 | 13 |
| Xie | 302 | 5 | 1 | 1 | 1 |
| Faleev | 278 | 32 | 13 | 13 | 13 |

## A different target that can be tested directly

Hold Y and Z fixed and change only X within its periodic group. Compare
the later-period X magnitude to the earlier one. A change larger than
0.30 μB in either direction means no single real prediction can hit both
observations. Equality at 0.30 remains inside. We report **all** pairs
so the number of small changes is visible.

| Matched panel | Pairs | Drop > 0.30 | Within ±0.30 | Rise > 0.30 |
|---|---:|---:|---:|---:|
| Original 313, Fe→Ru or Co→Rh | 47 | 27 | 20 | 0 |
| Additional pairs after restoring exclusions | 13 | 4 | 8 | 1 |
| Full 340, union of the preceding rows | 60 | 31 | 28 | 1 |
| Galanakis, same two substitutions | 5 | 2 | 3 | 0 |
| Faleev, same two substitutions | 16 | 10 | 6 | 0 |
| Faleev, Ni→Pd | 12 | 0 | 10 | 2 |
| Half-Heusler C1b, Fe→Ru or Co→Rh | 108 | 30 | 63 | 15 |

All 27 original large drops and all ten in Faleev exceed 0.50 μB too.
Of those 16 Faleev pairs, four have both formulas in the 313, seven
have one and five have neither. Only **Co₂FeSb → Rh₂FeSb** has both
formulas outside the 313 and the pilot paper. Its calculated magnitude
falls from 5.35 to 3.18 μB. We found that source after identifying the
trend. The papers and archive cannot be pooled as independent trials.

The Lakatos sampled refuter uses the original 47 pairs as inspiration
for the conjecture that a later X never increases the magnitude by more
than 0.30. Three independent calls return **REFUTED**.

- Restoring the 27 excluded archive rows creates 13 extra pairs. Nine
  share one endpoint with the original set. Fe₂MnAl → Ru₂MnAl gives
  0.0001 → 2.1106, an increase of 2.1105. The original 0.0001 is in the
  raw archive. Galanakis Table III gives 1.979 for Fe₂MnAl and Faleev
  Table I gives 2.00 for regular Fe₂MnAl. Retain the discrepancy.
  A matched calculation checking magnetic initialization, relaxed volume
  and ordering is needed to diagnose it. Never mix endpoints across sources.
- Extending to Ni→Pd fails on Ni₂CoGe → Pd₂CoGe, 1.32 → 1.64, and also
  on Ni₂CoSb → Pd₂CoSb, 1.36 → 1.81. Ni₂MnSb → Pd₂MnSb at exactly
  +0.30 is inside by construction.
- Changing prototype to C1b fails on FeVAl → RuVAl, 0.8768 → 1.6167.
  Changing the site also matters. In the original regular panel the 245
  isovalent Z pairs include 46 large rises and 14 large drops. Many pairs
  share a formula or a series.

### Can we flag a drop before seeing either moment?

For the two original regular X substitutions we explored this screen.

> Flag a drop strictly greater than 0.30 μB if Nv < 24 or vY ≥ 8.

We chose the two-clause form **after inspection**. Fit cutoffs from
training values, allowing either clause to be disabled. Minimize binary
mistakes, then active clauses, then use enumeration order. This is a
yes/no forecast for every pair, including small changes. A large rise
can correctly receive no drop flag while refuting the earlier conjecture.

| Evaluation | Correct / total | Flagged correctly | False alarms | Missed drops |
|---|---:|---:|---:|---:|
| Refit per X–Y series | 46 / 47 | 26 | 0 | 1 |
| Refit per X substitution | 37 / 47 | 17 | 0 | 10 |
| Refit per Y element | 36 / 47 | 16 | 0 | 11 |
| Refit per Z element | 46 / 47 | 26 | 0 | 1 |
| Fixed rule on additional archive pairs | 10 / 13 | 1 | 0 | 3 |
| Fixed rule on Galanakis | 3 / 5 | 0 | 0 | 2 |
| Fixed rule on Faleev | 14 / 16 | 8 | 0 | 2 |

Always flagging a drop gives 27/47 on the original data. Fe₂VSn →
Ru₂VSn is the sole miss in the series split (−0.8784 μB). Withholding
Y = Fe also loses ten drops. The fitted screen is an exploratory
one-sided candidate for prioritization. An unflagged substitution may still change the moment substantially.

### Six frozen challenges

Cross the observed Y and Z vocabularies. Require two ternary formulas,
both outside the regular panels used here, with a positive drop flag.
All six surviving swaps are Co₂YZ → Rh₂YZ. The prediction for **each**
is a drop greater than 0.30 μB in a matched regular-cubic calculation.

| Y | Z | Nv |
|---|---|---:|
| Fe | As, P | 31 |
| Ni | In | 31 |
| Ni | As, P, Sb | 33 |

These pairs are unscored in this experiment. Their absence from these
panels implies neither novelty nor phase stability. The Ni cases also
extrapolate beyond the original paired Y range. Test all six under the
same DFT protocol, record competing magnetic solutions and retain failed
or unstable cases. No new DFT, film growth or laboratory measurements
were performed.

## Sources

The [pilot](README.md) and [offset study](branches.md) document the
archive and the Galanakis and Xie projections. The added
[Faleev projection](../../domains/magnetics/data/faleev.csv) uses
[Faleev et al., Phys. Rev. B 95, 045140 (2017)](https://doi.org/10.1103/PhysRevB.95.045140),
[Table I, pages 5–6](https://www-old.mpi-halle.mpg.de/mpi/publi/pdf/13170_17.pdf#page=5).
Use the regular cubic total moment column mᵣ for every available matched
Fe/Ru, Co/Rh and Ni/Pd pair there with Y = Mn, Fe or Co and Z = Ga, Ge,
Sn or Sb. A regular calculation may represent a metastable ordering.
This selection concerns moment magnitudes per formula unit. It cannot
establish half-metallicity, a ground state, or thin-film behavior.
