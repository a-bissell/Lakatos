# Can Mn₂TiSn retain two magnetic solutions under epitaxial strain?

**Task 5 • Endpoint protocol • 22 December 2026**

[Task 4](magnetic_states.md) predicted an energy reversal for the two
regular Heusler families. For elongated minus short, its nominal differences
were −7.436 and +8.748 meV/atom at 4.21 and 4.29 Å. Now test the prediction
with an independent electronic structure method at those two periods.
We specified this exploratory decision rule during the first electronic
iterations, before receiving any relaxed cells. The tolerances are screening
choices. They are not calibrated uncertainty estimates.

## Design

At each period, independently initialize the eight-atom regular structures
d1dac882, 0654f0a6 and 1655479a from the [DXMag extract](../../domains/magnetics/data/strain_seeds.csv).
All three have the same fractional site pattern and the same spin signs.
They differ in height and spin amplitude. No run inherits another run's
wavefunctions or charge density.

Use [Quantum ESPRESSO PWscf](https://www.quantum-espresso.org/Doc/INPUT_PW.html)
with collinear spin, PBE scalar-relativistic PAW, variable-cell BFGS and
`cell_dofree='z'`. Fix both in-plane vectors, relax the perpendicular height
and allow ions to move subject to QE symmetry. Symmetric starting positions
can hide symmetry-breaking instabilities. Do not constrain the total spin.
Convert site moments to initial polarizations by dividing by each potential's
valence count. These are initial guesses, not constrained local moments.
The cell has 112 valence electrons and two formula units.

| Profile | Shifted Monkhorst–Pack mesh | Wavefunction / density (Ry) | Cold smearing (Ry) |
|---|---|---|---|
| Pilot | 4 × 4 × 4 | 55 / 600 | 0.020 |
| Baseline | 8 × 8 × 6 | 70 / 700 | 0.015 |
| Tight | 12 × 12 × 8 | 85 / 850 | 0.010 |

A coarse pilot can reveal failure modes. Quantitative ordering requires
denser sampling, a cutoff and smearing study, and finer tests when the
controls disagree. Joint changes test sensitivity without identifying the
reason for any disagreement. All grids are shifted by half a grid step
along each axis. Electronic tolerance 10⁻⁸ Ry per cell, BFGS tolerances
10⁻⁵ Ry per cell, 0.0002 Ry/Bohr and 0.25 kbar. Use the [final basis
refresh](https://www.quantum-espresso.org/Doc/pw_user_guide/node11.html)
and report its energy shift. Require successful termination, electronic
and ionic convergence, unchanged basal geometry, final maximum absolute
force component ≤0.0005 Ry/Bohr and |σzz| ≤0.5 kbar. Epitaxial constraint
allows nonzero in-plane stress.

## Decision before examining relaxed outcomes

Use the signed cell moment divided by two, taking magnitude for contrasts.
Use total energy in meV per atom. Require all six converged results at
one set of settings. In each group of three at the same period p,

1. If c, |M| and energy spreads are all ≤0.01 Å, 0.05 μB/f.u. and
   0.5 meV/atom respectively, report indistinguishable observables.
   Confirm microscopic identity separately.
2. Classify **final** shapes by η = c/(√2 p). Short means η ≤1.05,
   elongated means η ≥1.08. Intermediate shapes or a missing family leave
   the reversal unresolved. Treat initial labels only as provenance.
3. Require the smallest elongated |M| to exceed the largest short |M| by
   ≥1 μB/f.u. Compare the two families' minimum energies. A difference
   within ±1 meV/atom remains unresolved.
4. An elongated preference at 4.21 and a short preference at 4.29
   support the predicted order. Record the opposite reversal or a shared
   preference explicitly. Agreement between baseline and tight also
   requires unchanged family assignments and endpoint decisions, per-seed
   changes ≤0.01 Å and ≤0.05 μB/f.u. and gap drift ≤0.5 meV/atom.

A sign change across endpoints would motivate tracking solutions between
them and testing stability. The experiment cannot establish continuity,
a switching barrier, epitaxial growth feasibility, or the ground state
against [hexagonal Mn₂₊δTiSn](https://doi.org/10.1063/1.3672395).

## Reproduce

From the repository root with Python 3.11 and a separate PWscf executable,
use an unused working directory under `.runs`. Only `--fetch` needs network.
The runner verifies all three UPFs and all six decks before execution.
Use `--pw PATH` for a different executable path. Each job runs in its own
directory. The default is one job at a time with two OpenMP threads.

~~~sh
python -B -S -m domains.magnetics.qe_run prepare .runs/mn-film --fetch
python -B -S -m domains.magnetics.qe_run run .runs/mn-film --pw pw.x
~~~

Use `--workers 6` for six simultaneous processes when resources permit.
Use `--job a4.21-d1dac882` with the run command to run one selected
directory, for example in a scheduler array. Apply the same
`--profile baseline` or `--profile tight` to both commands to prepare and
execute independent settings. Existing results are protected. To rerun,
choose another working directory. Keep failed calculations.

Inputs derive from the [NIMS Spin Theory Group DXMag ternary HeuslerDB](https://www.nims.go.jp/group/spintheory/database/),
16 September 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/),
[E. Xiao and T. Tadano](https://doi.org/10.1016/j.actamat.2025.121312).
The [input generator](../../domains/magnetics/qe_inputs.py) pins the
three [PSlibrary](https://doi.org/10.1016/j.commatsci.2014.07.043) files
from the Quantum ESPRESSO repository by SHA-256. See Giannozzi et al.
[2009](https://doi.org/10.1088/0953-8984/21/39/395502),
[2017](https://doi.org/10.1088/1361-648X/aa8f79) and
[2020](https://doi.org/10.1063/5.0005082) for Quantum ESPRESSO.
