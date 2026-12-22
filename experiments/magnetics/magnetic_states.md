# Can biaxial strain change which magnetic state wins?

**Task 4 · 22 December 2026 · Retrospective screen and a prediction to test**

**Run Mn₂TiSn at two fixed square periods first.** Start from all three
eight-atom regular Heusler structures at 4.21 and 4.29 Å. An illustrative
elastic model favors the higher-moment tetragonal-like family at the
short end and the lower-moment cubic-like family at the long end.
All three have Mn aligned opposite to Ti. The large difference is in
moment magnitude. They may relax into the same solution.

This is a proposal for six constrained DFT calculations, followed by a
nine-point scan if warranted. The input moments and energies come from
published relaxed calculations. No new strained DFT or measurements
enter this study.

## How the candidate emerged

We took the lowest calculated total energy per atom for each ternary
X₂YZ formula and compared it with **each** other entry for that formula.
The primary thresholds are a gap ≤10 meV/atom and a change in absolute
moment ≥1 μB per formula unit. We ran two separate screens. The first
holds the regular cubic prototype fixed. The second allows each reported
regular or inverse cubic or tetragonal structure to compete and chooses
the minimum again. Neither panel exhausts the possible phases.

| Filter | Regular cubic | All four prototypes |
|---|---:|---:|
| Rows from the 106,235-record release | 13,411 | 72,858 |
| Distinct ternary formulas | 9,072 | 9,072 |
| Minimum lacks a reported moment | 3,424 | 237 |
| Minimum and at least one alternative have moments | 2,208 | 8,835 |
| Both have moments within the 10 meV/atom window | 1,982 | 3,675 |
| Formulas meeting both primary cuts | **99** | **318** |
| Qualifying pairs, including repeated formulas | 137 | 460 |
| Formulas with at least one equal cell-size pair | 70 | 284 |
| Formulas with reference ≤50 meV/atom above reported hull | **0** | **11** |

For a fixed 1 μB cutoff, changing the maximum gap to 1, 2, 5, 10 or 20
meV/atom gives 5, 15, 45, 99 or 150 regular cubic formulas and 44, 74,
158, 318 or 542 across prototypes. The [recorded report](magnetic_states.json)
also sweeps 0.5 and 2 μB. These are exploratory choices. Counts describe
the coverage and sampling of this database. Multiple rows may be nearly
equivalent cells. They do not establish distinct metastable magnets.

The lowest energy is selected **before** checking moment availability.
A blank remains unknown. A reported zero counts. Signed totals must
agree between cell and formula unit after multiplication by 4/N.
Comparing magnitudes removes global spin reversal. We use total energies
to rank entries. The reported hull distances can imply different
reference levels for the same formula across orderings. We use them
only as a separate filter on the reference state. Even a zero distance
does not establish thin-film stability.

## A rule that fails inside the cubic panel

The rule “the larger-volume state has the larger moment magnitude”
works for 126 of the 137 qualifying cubic pairs. Counting only the
closest qualifying alternative per formula gives **90 of 99**.
We gave the Lakatos refuter two retrospective examples (Fe₂MnSb and
Rh₂NiSi), then considered other formulas in increasing order of the
reference hull distance. Its first counterexample was **Mn₂FeAl**.

| Regular Fm-3m entry | Atoms | Volume (Å³/atom) | Moment (μB/f.u.) | Gap (meV/atom) |
|---|---:|---:|---:|---:|
| Lower energy | 4 | 11.7667 | 0.9353 | 0 |
| Higher energy | 4 | 11.6154 | 3.5291 | 1.3818 |

The Mn and Fe site moments change from opposite to parallel signs.
The inverse tetragonal entry lies **100.02 meV/atom below** the cubic
reference. This makes Mn₂FeAl useful for refuting a simple rule within
a prototype and a weak choice for the first film test. None of the
137 cubic alternatives has a reported commensurate phonon result.
The status is `REFUTED` at sampled scope. The rule and its examples
were chosen after inspecting the data. The discovery learner is unchanged.

## From energy gaps to a common film geometry

The 11 formulas give 17 pairs in the broader screen. Compare square
(001) periods p in the **intersection** of the two ±3% windows about
their relaxed periods pᵢ. We use the basal vectors of the eight-atom
representation. For four-atom fcc primitive vectors a, b, c we use c
and a−b. The code checks the square metric and takes the absolute cell
determinant divided by atom count for Vᵢ. A cubic conventional cell
has edge √2 pᵢ. This construction assumes a particular coherent
orientation and excludes other epitaxial relationships.

For energies in meV/atom, Vᵢ in Å³/atom and an effective biaxial modulus
Bᵢ in GPa, our model is

$$
E_i(p) = E_{i,0} + 6.24150907446\,B_i V_i (p/p_i - 1)^2 + \delta_i .
$$

The factor converts GPa Å³ to meV. The modulus multiplies the square
of the equal biaxial strain in the energy density. The 100–200 GPa
range, the local strain cutoff and the energy offsets are scenarios
we chose. They are neither measured elastic constants nor calibrated
DFT uncertainties. This assumes separate harmonic branches with
fixed parameters over the window. It omits strain-dependent moments,
anharmonicity, substrates, interfaces, disorder, temperature and kinetics.

Only **10 of 17** pairs share an allowed interval. For a pair we require
opposite energy preferences at the two ends for every independent pair
of moduli in [100, 200] GPa and every constant relative gap shift
in [−1, 1] meV/atom. The sign of each elastic term gives the worst
cases directly. Failure of this sufficient test leaves crossings possible.

| Comparison | What the model and data say |
|---|---|
| Fe₂MnGa, closest pair | Just 0.0276 meV/atom apart. The ±3% windows do not overlap. |
| Mn₂NiSi | Two inverse I-4m2 entries. A crossing near 3.703 Å for equal 150 GPa disappears at 100 GPa. Useful sensitivity control. |
| Mn₂AuGa | Two pairs pass the endpoint test. They change chemical order and the reference failed the commensurate phonon check. |
| **Mn₂TiSn** | **Two pairs pass without changing chemical order.** The reference passed the commensurate phonon screen. Neither alternative has a reported result. |

Thus only Mn₂TiSn survives these additional requirements. A pass on
commensurate modes alone cannot establish full dynamical stability.
The ledger preserves the source's `fixmag` flag for phonon calculations.
It also retains all 597 panel comparisons, including overlaps between
panels. The interactive viewer compares the 17 pairs one at a time.

## A stronger conditional result for Mn₂TiSn

The reference is 37.31 meV/atom above the reported hull. The table
shows all regular entries. The near-duplicate four-atom row is retained
for sensitivity. The three eight-atom rows supply matched DFT starts.

| UUID prefix | Parent | Atoms | pᵢ (Å) | Relaxed μB/f.u. | Relative meV/atom |
|---|---|---:|---:|---:|---:|
| d1dac882 | Fm-3m | 8 | 4.33589 | 1.9707 | 0 |
| 9b42fc74 | Fm-3m | 4 | 4.33618 | 1.9924 | 0.3710 |
| 0654f0a6 | I4/mmm | 8 | 4.19996 | 3.0775 | 3.8687 |
| 1655479a | I4/mmm | 8 | 4.17921 | 3.2044 | 3.8980 |

Let D be the least tetragonal-like energy minus the least cubic-like
energy at the **same** p. At imposed strain the names refer to parent
shapes. Over [4.21, 4.29] Å every tetragonal curve strictly increases
and every cubic curve strictly decreases, since the relaxed periods
lie on opposite sides of this interval. The minimum of finitely many
strictly increasing continuous functions is continuous and strictly
increasing, and likewise for decreasing functions. Thus D strictly
increases even if the best member of a family changes.

Allow each state its own constant offset of ±1 meV/atom, twice the
pairwise gap budget, and independent Bᵢ in [100, 200] GPa. Bound D from
above by taking all tetragonal moduli at 200 and cubic at 100 and
adding 2 meV/atom. Reverse those choices and subtract 2 for the lower
bound. The nominal column sets all Bᵢ to 150 GPa and all offsets to zero.

| p (Å) | Lower D | Nominal D | Upper D | Units |
|---:|---:|---:|---:|---|
| 4.21 | −13.257 | −7.436 | **−1.615** | meV/atom |
| 4.25 | −4.968 | +0.544 | +6.901 | meV/atom |
| 4.29 | **+4.113** | +8.748 | +13.383 | meV/atom |

**Exactly one crossing follows within the model.** The nominal root
is 4.2473 Å. Bisection on the two bounds gives 4.2209–4.2686 Å
(rounded). This is a parameter range, not a confidence interval.
Allowing ±2 meV/atom per state already removes the guaranteed sign
at 4.21 Å. The ten inverse entries lie at least 84.61 meV/atom above
the relaxed reference after offsets, assuming only nonnegative strain
cost. The regular minima stay below 16.18 meV/atom. No extrapolation
of the inverse parabolas is needed to make that comparison.

## What would change the conclusion?

1. Relax the three eight-atom seeds independently at both endpoints.
   Fix the in-plane vectors and relax c and the ions. Track site moments,
   energy per atom, stress, final c and convergence. Repeat with other
   spin starts and converge energy differences well below 1 meV/atom.
2. If the seeds merge into one solution, lose their moment contrast,
   or fail to exchange energy order, record that outcome. A single
   smoothly varying magnetostructural branch can mimic the relaxed
   contrast. If distinct branches survive, run the remaining seven
   points and refine around any crossing. Test branch stability.
3. Include a **hexagonal Ni₃Sn-type competitor** and possible decomposition
   before drawing growth conclusions. [Kharel et al.](https://doi.org/10.1063/1.3672395)
   observed this structure in arc-melted and annealed Mn₂₊δTiSn.
   Related [hydrostatic calculations](https://www.sciencedirect.com/science/article/pii/S0927025623003592)
   motivate checking competing moments. The present question fixes two
   in-plane axes and allows out-of-plane relaxation.
4. For a film, establish phase, ordering and retained strain by diffraction
   alongside magnetic characterization. A change in MOKE or VSM by itself
   cannot identify the structural branch or prove reversible switching.

## Replay and inputs

Run from the checkout root with CPython 3.11. The replay and export use
the standard library and the repository. The destination for the seed kit
must be new. The tests use pytest.

~~~sh
python -B -S -m domains.magnetics.magnetic_states --check --html Heusler-states.html --csv states.csv
python -B -S -m domains.magnetics.strain_kit --out Mn2TiSn-test
python -m pytest -q tests/test_magnetic_states.py tests/test_magnetic_strain_kit.py
~~~

The [compressed extract](../../domains/magnetics/data/state_windows.json.gz)
contains all pairs needed for the 20 meV/atom, 0.5 μB sensitivity window
in either panel, both reference rows for retained formulas, all Mn₂TiSn
entries and aggregate coverage. The [seed table](../../domains/magnetics/data/strain_seeds.csv)
retains original coordinates, cell vectors, site order and signed site
moments. The exporter changes the in-plane vectors and writes POSCAR
and MAGMOM starting files. The kit requires separate computational
settings, potentials and constraint handling.

Both commands support `--verify-original DXMag_HeuslerDB_2026-09-16.csv`
to hash the original and rebuild their respective extracts in memory.
Both checks were run. The original CSV also verified the retained
[Task 3](challenge.md) UUIDs after the earlier download completed.
The JSON records the canonical projection digest and the CSV ledger
digest. Ordinary replay needs no download.

Data adapted from [NIMS Spin Theory Group, DXMag Computational HeuslerDB](https://www.nims.go.jp/group/spintheory/database/),
[ternary CSV dated 16 September 2026](https://www.nims.go.jp/group/spintheory/database/DXMag_HeuslerDB_2026-09-16.csv),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
See E. Xiao and T. Tadano, [Acta Materialia 297, 121312 (2025)](https://doi.org/10.1016/j.actamat.2025.121312)
for the DFT methods. For an example of an epitaxial Bain path,
see [New Journal of Physics 17, 023005](https://doi.org/10.1088/1367-2630/17/2/023005).
