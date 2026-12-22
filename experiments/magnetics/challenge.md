# Six cobalt-to-rhodium predictions tested against published DFT

**Result · 6/6 at the lowest reported regular cubic energy, 5/6 across
every reported regular cubic state pairing.** Co₂NiP has three calculated
regular cubic states. Only the lowest-energy one passes. All 12 compounds
have a lower-energy noncubic alternative in the DXMag extract.

[Predictions before lookup](https://github.com/a-bissell/Lakatos/blob/7fd3388882461b78b3990a3082475bfa6caadf49/experiments/magnetics/composition.md#six-frozen-challenges)
· [Numerical report](challenge.json)
· [Scorer](../../domains/magnetics/challenge.py)
· [Input checks](../../domains/magnetics/challenge_data.py)

## What was fixed

Commit `7fd3388` records six regular cubic L2₁ pairs and predicts a
strict decrease greater than 0.30 μB per formula unit when both Co atoms
are replaced by Rh. We use the magnitude of the total spin moment.
Positive numbers in this report denote **drops**.

$$D = |M(\mathrm{Co}_2YZ)| - |M(\mathrm{Rh}_2YZ)|.$$

The code checks the earlier report's SHA-256, reads its six predictions
and uses the original rule without retraining. The data sources and the
choice of lowest energy within L2₁ were made during this analysis.
The earlier archive already contained these compositions in tetragonal
D0₂₂ calculations. None of those values score the regular cubic test.
These are predictions recorded before external lookup, evaluated against
existing calculations. This was neither a fully blinded trial nor a
new set of DFT calculations.

## Results in μB per formula unit

For each formula, restrict the NIMS DXMag extract to full Heusler
ordering with space group Fm-3m. Rank by increasing energy above the
convex hull **within that formula**. The reference energy cancels for a
fixed composition. The score uses the minimum on each side, independently
of the moments. The range takes every combination of reported regular
states, including high-energy alternatives. It is a sensitivity check,
not a confidence interval or a population of independent trials.

| YZ | Co₂YZ | Rh₂YZ | Drop | Range across states | Combinations passing |
|---|---:|---:|---:|---:|---:|
| FeAs | 5.7726 | 3.8421 | 1.9304 | 1.9173–2.2404 | 4/4 |
| FeP | 5.7784 | 3.6118 | 2.1666 | 2.1666 | 1/1 |
| NiAs | 2.5361 | 0.0768 | 2.4592 | 2.4592–2.6649 | 4/4 |
| NiIn | 3.0737 | 1.9491 | 1.1246 | 1.1246 | 1/1 |
| NiP | 1.9459 | 0 | 1.9459 | 0.000003–1.9459 | 1/3 |
| NiSb | 1.9042 | <0.0001 | 1.9042 | 1.8267–1.9042 | 2/2 |

The 112 target records include 19 regular cubic states. The smallest
selected drop, 1.1246 for NiIn, exceeds the threshold by 0.8246.
All six are positive calls from the same substitution family. An
always-drop predictor would score identically here. This sample alone
cannot estimate specificity or discriminate between predictive rules.

### The state-sensitive pair

For Co₂NiP, the regular state at the energy minimum has a calculated
moment of 1.9458792. Two other states, 16.7001 and 23.3035 meV/atom
higher, give 0.0438952 and 0.000003. The only regular Rh₂NiP state in
the extract gives zero. Lakatos's sampled refuter starts with the six
minimum-energy comparisons and refutes the stronger all-states claim
at the first of these alternatives. The JSON preserves its two UUIDs.

These states should be investigated in matched calculations with
parallel and antiparallel spin starts at multiple initial magnitudes,
retaining the final local moments, volumes and energy ordering.
The extract alone cannot diagnose why the states differ.

### What changes when the structure can change?

All 12 lowest regular states are 9.48–92.07 meV/atom above a lower
reported state of the same composition. The lowest states in this
extract have space group I4/mmm for ten endpoints and I-4m2 for Co₂NiIn
and Co₂NiSb. The drops still exceed 0.30 in all six comparisons if one
uses each endpoint's lowest reported structure. Two substitutions then
also change space group, so those comparisons are outside the frozen
test. A minimum in a structure search does not establish thermodynamic
stability, synthesizability, or the response of a film on a substrate.

## Checks against other calculations

Each value below uses both endpoints from one publication and the same
ordering. Missing or mismatched structures contribute no score.
Repeated measurements of these formulas do not enlarge the six-pair set.

| YZ | DXMag drop | Nguyen et al. drop | Gilleßen drop |
|---|---:|---:|---:|
| FeAs | 1.9304 | Co endpoint is inverse | — |
| FeP | 2.1666 | P absent | — |
| NiAs | 2.4592 | 2.258 | — |
| NiIn | 1.1246 | 1.114 | 1.00 |
| NiP | 1.9459 | P absent | — |
| NiSb | 1.9042 | 2.018 | 1.78 |

Nguyen's three matched pairs pass, as do the two pairs transcribed
from Gilleßen. In Nguyen's table the three Co parents have positive
formation energies, another reason to separate moment and stability.

## Testing beyond six positive calls

As an exploratory control, use the original X changes Fe→Ru and Co→Rh,
the eight Y species Sc through Ni and the nine Z species in the original
archive (Al, Ga, In, Si, Ge, Sn, P, As, Sb). Require both formulas to be
ternary. Remove all six frozen pairs from the resulting 126 possibilities.
Keep only matching regular cubic calculations in each source. Some
controls overlap with earlier work. These checks are descriptive.

The same rule flags a drop if Nv < 24 or Y contributes at least eight
valence electrons. A true positive has a drop strictly above 0.30.

| Source | Scored / 120 | True flags | False flags | Missed drops | Correct nonflags | Correct vs always flag |
|---|---:|---:|---:|---:|---:|---:|
| DXMag | 110 | 35 | 0 | 26 | 49 | 84 vs 61 |
| Nguyen | 89 | 26 | 2 | 33 | 28 | 54 vs 59 |

The rule finds a subset with frequent drops. It misses many others and
loses to always flagging on overall accuracy in Nguyen. Nguyen's false
flags are Co₂FeIn → Rh₂FeIn (drop 0.163) and Co₂FeSb → Rh₂FeSb (a
**rise** of 0.483). The latter is a particularly useful follow-up.
DXMag gives a 2.4351 drop and Gilleßen gives 1.99 for the same pair.
The [Task 2 Faleev projection](../../domains/magnetics/data/faleev.csv)
gives 2.17. Do not average away this change of direction.

The earlier Fe₂MnAl → Ru₂MnAl outlier is also source-sensitive.
DXMag gives 2.0073 → 2.1038 and Gilleßen gives 2.01 → 2.11, rises of
about 0.10 compared to 2.1105 in the earlier archive. Neither replication
establishes the cause of the discrepancy.

## Reproduce and audit

Run from the project root with Python 3.11. The replay is offline and
uses only the standard library and the repository. The tests use pytest.

~~~sh
python -B -S -m domains.magnetics.challenge --check --html Heusler-challenge.html
python -m pytest -q tests/test_magnetic_challenge.py
~~~

Use `--json PATH` for a new copy of the report. Two optional checks
regenerate the input projections from their pinned archives. Both were
run for this study. The third option checks the UUIDs against the
first-party NIMS file if available.

~~~sh
python -B -S -m domains.magnetics.challenge --check --verify-dx prop-moment.json.gz --verify-nguyen heulser_database_website.csv
python -B -S -m domains.magnetics.challenge --check --verify-original DXMag_HeuslerDB_2026-09-16.csv
~~~

- [NIMS Spin Theory Group, DXMag Computational HeuslerDB](https://www.nims.go.jp/group/spintheory/database/),
  [ternary release of 16 September 2026](https://www.nims.go.jp/group/spintheory/database/DXMag_HeuslerDB_2026-09-16.csv),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  E. Xiao and T. Tadano, [Acta Materialia 297, 121312](https://doi.org/10.1016/j.actamat.2025.121312),
  [method, page 3](https://arxiv.org/pdf/2502.17946#page=3). The ternary
  data use VASP PBE. The authors explored multiple initial spin states.
- The first-party CSV download timed out. We used the
  [pinned derivative](https://github.com/rd070672/ai.bussei/blob/0056fd35c9dd2cb45298214cecd03e85d260f843/data/lab/prop-moment.json.gz).
  Its [manifest](https://github.com/rd070672/ai.bussei/blob/0056fd35c9dd2cb45298214cecd03e85d260f843/scripts/property-files.json)
  identifies the release and upstream hash. Its
  [conversion code](https://github.com/rd070672/ai.bussei/blob/0056fd35c9dd2cb45298214cecd03e85d260f843/scripts/property_catalog.py)
  divides the absolute cell total by cell atom count, removes duplicate
  records using structural and magnetic signatures and rounds values
  above 10⁻⁶ to ten decimal places. We select the dx series, preserve the
  UUIDs and distances in [our extract](../../domains/magnetics/data/dxmag.csv)
  and multiply by four for X₂YZ. All-state claims refer only to retained
  states. During [Task 4](magnetic_states.md) the original NIMS download
  completed and the first-party comparison passed for every retained UUID.
  This check covers the retained rows only.
- Q. A. T. Nguyen et al., [J. Mater. Chem. C 12, 15082–15091 (2024)](https://doi.org/10.1039/D4TC02116A).
  [Authors' CSV](https://github.com/ComputMaterScience/cubic.full.heusler/blob/10af31941b36a78815139e622b7bfe53cd7ec302/data/heulser_database_website.csv)
  and [supplement](https://www.rsc.org/suppdata/d4/tc/d4tc02116a/d4tc02116a1.pdf).
  Check total moments for IDs 134/1717, 139/1722 and 141/1724.
  IDs 68/1651 differ in ordering. [Our extract](../../domains/magnetics/data/nguyen.csv)
  retains the structure tags to make exclusions auditable.
- M. Gilleßen, [RWTH Aachen dissertation (2009), Appendix B.1](https://publications.rwth-aachen.de/record/51488/files/Gillessen_Michael.pdf#page=107).
  [Eight transcribed totals](../../domains/magnetics/data/gillessen.csv)
  from regular-phase Tables B.1, B.2, B.8, B.10 and B.12.
