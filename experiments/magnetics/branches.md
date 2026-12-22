# How much can another Slater–Pauling branch explain?

**Result.** In 313 regular full Heusler calculations, offset 24 alone
matches 146. Choosing the best even offset separately for every observed
moment could match at most 174. A composition rule learned with each X
element held out still matches 146. The data give us a reason to search for
better descriptors before adding more offsets.

[Full results and fold witnesses](branches.json) · [Pilot](README.md) ·
[Implementation](../../domains/magnetics/branch_study.py)

## Replay

Run from the repository root with CPython 3.11. The experiment and the
interactive graph require no network access or extra packages. The tests
use the repository's pytest extra.

```sh
python -B -S -m domains.magnetics.branch_study --check --html Heusler-branches.html
python -m pytest -q tests/test_magnetic_branches.py
```

Use `--json PATH` for a fresh machine-readable report. The optional
`--verify-raw PATH` validates the original mirror's SHA-256 and the two
control projections. The pilot command verifies the regular projection.

## Why one moment can fit two branches

We model the **magnitude** of the spin moment in μB per formula unit as
|Nv − C|. Nv counts valence electrons. In an ideal collinear spin-counting
model, the signed difference in spin populations is Nv − 2N↓. An integral
occupation N↓ therefore gives an even C. We supplied that model class.
An agreement alone cannot establish the spin-channel occupation or a gap.

For an integer Nv and a tolerance below 0.5, the predicted magnitude has
to be the nearest integer to the observed magnitude. Call it m. If that
integer is outside tolerance there is no match. Otherwise the **only**
integer choices are Nv − m and Nv + m. They coincide at zero. We count odd
choices separately as a diagnostic. No eligible choice fell outside 0–48.

The source of this question was V₂CrAl. Its Nv is 19 and calculated
magnitude is 0.9835. Both 18 and 20 predict 1. V₂CrSn fits 18 and 22, so
18 is the only common offset for that pair. The sampled Lakatos refuter
then finds V₂CrIn. Its value of 1.4251 misses the prediction of 1.
The three examples were chosen retrospectively.

## An exact finite limit on valence-only predictions

V₂CrAl and V₂CrIn have identical site valences (5, 6, 3). Their calculated
magnitudes differ by 0.4416 μB, exceeding twice our ±0.15 μB tolerance.
Any deterministic model receiving only that triple must miss at least one.

The same argument extends to all identical-input groups. Within each
group, a single prediction covers an interval of width 0.30. For any
nonempty group of hits, sliding the window's left edge to its smallest hit
preserves those hits. Trying every observed value as the left edge thus
gives the exact maximum. Sum the maxima over the groups. A lookup table of
midpoints attains the bound on the archive. A separate test independently
counts the largest overlap of the allowable prediction intervals.

| Information available to a deterministic rule | Distinct inputs | Best possible hit count for any real prediction | Best possible with one even offset chosen per input |
|---|---:|---:|---:|
| Total electron count | 17 | 174 | 148 |
| Three site valences | 117 | 254 | 169 |

These are ceilings with all 313 answers visible during optimization.
**At least 59 misses remain even with an arbitrary function of all three
site valences.** Element identity, structure and additional features are
outside that bound. The equality of 174 in two different calculations
(the real-valued Nv-only ceiling and the unrestricted even-offset
envelope) is incidental.

## What more offsets buy in hindsight

The primary sample excludes 27 exact formula repeats of the paper used
in the pilot. The 313 remaining L2₁ entries include 28 with X = Y.
The tolerance is the pilot's reporting convention, not an uncertainty estimate.

| Moment subset | Total | Fits 24 | Fits another even offset only if 24 fails | Odd only | No integer fits |
|---|---:|---:|---:|---:|---:|
| All | 313 | 146 | 28 | 42 | 97 |
| Above 0.15 μB | 246 | 115 | 13 | 21 | 97 |

For all 313, the best two offsets are either 18 and 24 or 24 and 26
(155 hits). The best three are 18, 24 and 26 (163 hits). Giving a
compound the benefit of whichever prediction was closer uses its answer.
That score is an upper bound on prediction with those branches.

The 67 near-zero moments merit separate treatment. Adding C = 28 to
the 24 branch gains seven hits overall, only one above 0.15. The two
strongest additional offsets above the band, 18 and 26, each gain six and
overlap on one. At tolerances of 0.10, 0.15 and 0.20, the number of
above-band misses admitting an even alternative is 11, 13 and 20.

### A small graph certificate

Represent each of the 13 above-band misses admitting an even offset by
an edge between its two possible offsets. A set of offsets explains all
13 exactly when it is a vertex cover. Three disjoint edges force at least
three additional vertices.

| Compound | Possible offsets |
|---|---|
| Mn₂ScIn | 14, 26 |
| V₂CrAl | 18, 20 |
| Fe₂CoGa | 22, 34 |

The unique minimum additional cover is **18, 22 and 26**. It attains
128/246 together with 24. This proves a combinatorial statement about
these records. It supplies no evidence for three new physical mechanisms.

We also held the 13 electron counts fixed and reassigned the multiset
of their rounded moments within even and odd Nv groups, keeping only
assignments that still miss 24. There are 6 × 12 = 72 distinct legal
assignments. In 63, some extra offset covers at least six, matching or
beating our strongest extra offset. These rearrangements ignore chemistry
and condition on the selected misses. This is a descriptive control.

## Can we choose the offset before seeing the answer?

We kept the three structure types separate. We enumerated all single
even offsets before applying literature baselines. The best single offsets
were 24 for regular L2₁, 18 for half-Heusler C1b and 24 for inverse XA.
For each prototype we learned a rule that can switch away from its fixed
baseline to one other even offset. Switch everywhere or on one threshold
of Nv or a site valence. Thresholds are observed training values.
Maximize hits, then minimize lost baseline hits, then switches. Prefer the
unchanged baseline on a tie. Any remaining ties use enumeration order.
The JSON gives lower and upper held-out scores across these tied rules.

Each column holds out every element on that site in turn. Each formula
is scored once per column, with no moment or polarization in the inputs.
The three runs reuse the same records. The archive has been inspected.

| Prototype | Rows | Baseline | Hold out X | Hold out Y | Hold out Z |
|---|---:|---:|---:|---:|---:|
| Regular L2₁ | 313 | 146 | 146 | 146 | 151 |
| Half C1b | 371 | 169 | 175 | 169 | 175 |
| Inverse XA | 95 | 47 | 54 | 54 | 54 |

For L2₁, the learned rule never switched on a held-out X. Across held-out
Y it switched 21 times with no gains or losses. Across held-out Z it
switched 20 times, gaining five. A separate control allowing a prediction
of zero instead of a second offset yielded 146, 162 and 162 hits.
This is a warning against interpreting near-zero agreements as branches.

For XA, fitting all 95 selects 18 at Nv ≤ 20 and 24 above it. The ten
low-count compounds include seven gains. With X held out, equally scoring
training rules lead to **48–54** total hits. Both other splits give 54
under all ties. The rule merits an independent test. It is not established
as a universal boundary.

### Second-source challenge

[Xie et al., Tables I and II](https://arxiv.org/abs/2508.16900v2) report
separate calculations for regular and inverse V₂YAl, Y = Cr, Mn, Fe, Co,
Ni. We used the five totals for each structure from the authors' own
calculations. We removed overlapping formulas from each archive panel
before refitting its selector. On L2₁, both the selector and 24 alone hit
1/5. On XA both hit 2/5. No gain carried over in these ten calculations.
The L2₁ value for V₂CrAl is 1.085 and the XA value is 0.145. Mixing those
orderings would obscure a large physical distinction. This small literature
check was selected after the pilot and was never a blind benchmark.

## Provenance and next test

- The [pilot](README.md) documents the public University of Alabama /
  Citrine [matminer archive](https://hackingmaterials.lbl.gov/matminer/dataset_summary.html#heusler-magnetic)
  and exact [CSV mirror](https://github.com/LaxmanChaudhary1/materials-machine-learning/blob/fcc5f48854d01baee8fc7d9c8811c50edb816e4d/data/heusler.csv).
  Added projections use the same pinned file and only the cubic C1b and
  Xa labels. Cu and Zn count as 11 and 12. Every site sum is checked.
- [Galanakis et al.](https://doi.org/10.1103/PhysRevB.66.174429) discuss
  24 for regular full Heuslers and 18 for half Heuslers.
  [Skaftouros et al.](https://doi.org/10.1103/PhysRevB.87.024420) discuss
  18, 24 and 28 in inverse Heuslers. We knew these relations before the
  search. The magnitude-only scores cannot determine a band structure.
- The offset grammar, cuts, bounds and validation splits are investigator
  choices. All evidence concerns calculated moments. No experimental data
  or new DFT jobs were used. The frozen learner and pilot remain unchanged.

The next experiment should compare valence-only rules against composition
features that distinguish isovalent elements, keeping complete substitution
series together. V₂CrAl versus V₂CrIn is a useful test pair. Keep signed
site moments and spin-resolved densities of states for diagnosis only.
