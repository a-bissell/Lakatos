# Mn₂TiSn relaxes to two different moments at 4.21 Å and one at 4.29 Å

**Task 5 · 22 December 2026 · Quantum ESPRESSO pilot**

At 4.21 Å the high-moment solutions finished about 10.1–10.2 meV/atom
below the low-moment solution. At 4.29 Å the two initially elongated
cells contracted and lost their larger moments. All three calculations
there finished near 2.028 μB per formula unit. We could no longer
measure an energy difference between two distinct solutions.

**The proposed crossover is unresolved.** The [Task 4 elastic model](magnetic_states.md)
assumed that both solution families survived throughout the interval.
This pilot did not recover both at the long-period end. Either the
high-moment solution loses stability as p increases or the optimizer
missed it. Numerical sampling is another open question. A calculation
from three starts cannot establish that a solution is absent.

## Six independent starts

We used the [published protocol](endpoint_protocol.md) and
[committed comparison rule](https://github.com/a-bissell/Lakatos/commit/683df1a7679128e5e0db0c1e4bb64fc472376e24).
The in-plane square period p stays fixed. The height c and internal
coordinates relax within the imposed symmetry. The table reports
the last checked result per start. The energies refer to the smallest
final total energy **at the same period**. Differences below 0.001
meV/atom describe numerical agreement, not physical resolution.

| p (Å) | Start (DXMag UUID prefix) | Final c (Å) | η | Moment magnitude (μB/f.u.) | ΔE (meV/atom) | σzz (kbar) |
|---:|---|---:|---:|---:|---:|---:|
| 4.21 | Short · d1dac882 | 6.37560 | 1.07084 | 2.06166 | 10.191 | +0.099 |
| 4.21 | Long A · 0654f0a6 | 6.67445 | 1.12103 | 3.05009 | 0.085 | +0.451 |
| 4.21 | Long B · 1655479a | 6.67642 | 1.12136 | 3.05167 | 0 | −0.206 |
| 4.29 | Short · d1dac882 | 6.21458 | 1.02433 | 2.02819 | 0 | +0.046 |
| 4.29 | Long A · 0654f0a6 | 6.21498 | 1.02440 | 2.02821 | <0.001 | +0.235 |
| 4.29 | Long B · 1655479a | 6.21504 | 1.02441 | 2.02822 | <0.001 | −0.021 |

**4.21 Å.** The two elongated results differ by 0.0020 Å in c, 0.0016
μB/f.u. in moment and 0.085 meV/atom in energy. The other start yields
a clearly different result. Its final η = c/(√2 p) falls between the
predefined short (≤1.05) and elongated (≥1.08) classes. The absolute
moment differences from it are 0.9884 and 0.9900 μB/f.u., both below
the 1 μB threshold. We preserved the criteria. The raw energy separation
is informative even though the rule returns `unresolved_shape`.

Mn site moments integrated in atomic spheres increase from about 1.34
to 1.97 μB per Mn in the elongated solutions, while Ti changes from
about −0.50 to −0.70 μB. The sign pattern survives. Use the total
cell magnetization divided by two for the reported formula-unit
moment, as site projections omit interstitial contributions.

**4.29 Å.** The two elongated starts had initial self-consistent moments
of about 3.31 and 3.47 μB/f.u. and ended near the short result. Their
heights contracted by about 0.52 and 0.62 Å. Across all three final
calculations the spreads are 0.00046 Å, 0.000029 μB/f.u. and 0.000034
meV/atom. Matching sites by input index and allowing global spin reversal,
the largest difference in corresponding site moments is under 0.0003 μB.
After removing homogeneous strain, corresponding fractional coordinates
differ by less than 0.000007 along any axis, modulo translations by a
lattice vector. These are diagnostics of agreement in the sampled cell.
Other orderings, spin textures and lower-symmetry phases remain possible.

The site and coordinate checks are additional diagnostics. They do not
change the protocol's `indistinguishable_observables` decision. BFGS
reported curvature warnings along the contraction. The sequence of
solver evaluations is neither a dynamic trajectory nor evidence for
a transition barrier.

## Numerical controls

PWscf 7.5 ran locally with one process and two OpenMP threads per job.
The pilot used a half-shifted 4 × 4 × 4 mesh, 55/600 Ry cutoffs,
0.020 Ry cold smearing and scalar-relativistic PBE PAW. Total energies
use QE's smearing functional, not extrapolated zero-temperature values.
The atomic positions were free subject to symmetry. The [input module](../../domains/magnetics/qe_inputs.py)
pins all three pseudopotentials. See the [protocol](endpoint_protocol.md)
for citations, DFT settings and the source-data license.

Only one first pass met the stress criterion after QE refreshed the
basis. Five otherwise converged runs had residual |σzz| >0.5 kbar.
The largest absolute energy shift on the initial basis refresh was
14.06 meV/atom, larger than the gap of interest. Comparing pre-refresh
energies would have been misleading.

| p (Å) | Start | First refreshed σzz (kbar) | Basis shift (meV/atom) | New start c (Å) |
|---:|---|---:|---:|---:|
| 4.21 | Short | −3.328 | −5.562 | 6.37474 |
| 4.21 | Long A | +0.451 | +1.533 | Already passed |
| 4.21 | Long B | +0.684 | +3.715 | 6.67642 |
| 4.29 | Short | −0.743 | −1.877 | 6.21458 |
| 4.29 | Long A | −1.817 | +12.422 | 6.21498 |
| 4.29 | Long B | −2.875 | +14.056 | 6.21504 |

We added a [repeat procedure](../../domains/magnetics/qe_refine.py)
after observing the first failed stress check. Each affected calculation
used its own final fractional coordinates and original spin guesses.
We estimated a new height by extrapolating the last resolved local
stress slope to zero using the refreshed stress. The correction was
limited to 0.02 Å. We repeated the full variable-cell optimization with
fresh electrons and unchanged cutoffs, grid, smearing and thresholds.
No energies or wavefunctions passed between starting structures.
All six final results satisfy the original force and stress tests.

**This is a coarse pilot.** The successful repeats address residual
stress. They cannot establish convergence with respect to mesh, smearing,
basis or pseudopotential. We have not run the baseline or tight profiles.
The NIMS inputs were relaxed using a different DFT workflow. We make
no growth, thermal stability, hysteresis or device claim. The observed
[bulk hexagonal phase](https://doi.org/10.1063/1.3672395) lies outside
this constrained Heusler calculation.

## What to test next

First check the two 4.21 Å outcomes and the shared 4.29 Å outcome on
denser meshes with smaller smearing and higher cutoffs. Then follow
the high-moment geometry from 4.21 Å upward in small p increments,
and the low-moment geometry back downward. Compare unconstrained
magnetic solutions at the same p. A fixed-spin scan can help locate a
missed solution, but release the constraint and test local stability
before counting it. This separates a persistent second solution from
loss of stability or sensitivity to the initial guess.

## Reproduce or audit

From the checkout root with Python 3.11, the offline command reparses
the [raw archive](mn2tisn-pilot.zip) and compares the entire [report](endpoints.json).
The HTML explorer includes both periods, all trial geometries and a
CSV export of the eleven runs. Each XML step is matched to the PWscf
energy in the text log. Intermediate moments use the rounded log value.
Final results use the XML. Optimization histories can differ on reruns.

~~~sh
python -B -S -m domains.magnetics.endpoints --check --html Mn2TiSn-relaxations.html
python -m pytest -q tests/test_magnetic_endpoints.py tests/test_qe_run.py tests/test_qe_results.py tests/test_endpoint_analysis.py
~~~

To perform new calculations, first [prepare and run the six jobs](endpoint_protocol.md).
Collect the first pass. When only refreshed stress fails, run one
additional pass for the affected jobs and collect both. If every job
passes immediately, omit the final two commands.

~~~sh
python -B -S -m domains.magnetics.endpoints --root .runs/mn-film --json first-pass.json
python -B -S -m domains.magnetics.endpoints --root .runs/mn-film --rerun-stress pw.x
python -B -S -m domains.magnetics.endpoints --root .runs/mn-film --with-refinements --json repeated.json --archive repeated.zip
~~~

The [Windows distribution](https://github.com/QMatSuite/quantum-espresso-windows-exe/releases/tag/qe-7.5-win-oneapi-msmpi)
was checked against its published asset SHA-256
`e50ec7368a5b7a964eb5084e0a13464ba2628d4e147c16227e876002ea34fdf7`.
The 45-file raw archive contains eleven sets of input, log, receipt
and final XML, plus one manifest. It excludes executable binaries,
wavefunctions and pseudopotentials. Its SHA-256 is
`38ff9f771b0476c1fc769dd5b4bfd714068f2271bfcb6f2b67f0a24fe298b7c7`.
