# Mn₂TiSn retains two moments at 4.21 Å and the pilot paths first agree at 4.27 Å

**Task 6 · 22 December 2026 · Quantum ESPRESSO calculations**

At 4.21 Å two unconstrained spin solutions survived a denser grid and
a fresh relaxation of the cell height and ions. The larger moment,
3.147 μB per formula unit, came with a taller cell and an energy
12.02 meV/atom lower than the 2.023 μB result. At 4.25 Å the pilot
scan still found two outcomes. By 4.27 Å both paths gave about 2.030 μB.
This is a result about the solutions recovered by this procedure.

**The [predicted reversal](magnetic_states.md) remains unresolved.**
At the last separated pilot point the energy difference is inside the
predefined ±1 meV/atom band. At the next point the optimizer returned
essentially the same state from both directions. There is no measured
positive gap between distinct relaxed states on the far side. A nearly
zero difference between two copies of one solution cannot locate a crossing.

[Protocol and follow-ups](stability_protocol.md) · [How Lakatos is used](walkthrough.md) ·
[Results](stability.json) · [New PWscf records](mn2tisn-stability.zip) ·
[Parent runs](endpoints.md)

## The counterexample

Increase the square in-plane period p from the Task 5 **long A** result
at 4.21 Å. Independently, decrease it from the Task 5 **short-start**
result at 4.29 Å. At each step, initialize from the preceding structure
and species-average site moments, then start fresh electrons and relax
the height and ions under the same pilot settings. Each column follows
a path, even if the calculation changes state. M denotes the magnitude
of the total spin moment per formula unit. ΔE is increasing minus
decreasing at the same p. Negative favors the increasing path.

| p (Å) | c ↑ (Å) | c ↓ (Å) | M ↑ (μB) | M ↓ (μB) | ΔE (meV/atom) | Within all three tolerances? |
|---:|---:|---:|---:|---:|---:|---|
| 4.21 | 6.67445 | 6.37609 | 3.05009 | 2.06199 | −10.085 | No |
| 4.23 | 6.62822 | 6.33169 | 3.03146 | 2.04162 | −5.234 | No |
| 4.25 | 6.57457 | 6.29169 | 2.99690 | 2.03325 | −0.522 | No |
| 4.27 | 6.25208 | 6.25346 | 2.02946 | 2.02960 | +0.030 | Yes |
| 4.29 | 6.21442 | 6.21458 | 2.02818 | 2.02819 | +0.013 | Yes |

The [Lakatos test](../../domains/magnetics/stability_analysis.py) asks
whether the results stay distinct from 4.21 through 4.27 Å. **REFUTED,
sampled scope.** The first witness is 4.27 Å. Differences in c, M
and energy are 0.00137 Å, 0.00013 μB/f.u. and 0.02987 meV/atom.
All are below 0.01 Å, 0.05 μB/f.u. and 0.5 meV/atom respectively.
The maximum fractional coordinate mismatch modulo one is 0.0000093.
Ordered site moments agree within 0.00075 μB allowing overall spin
reversal. We kept the final endpoint outside the refuter's three
challenges because the earlier independent starts had already agreed there.

On the increasing 4.27 Å run the first trial cell had c = 6.5346 Å
and M ≈ 2.965 μB/f.u. By trial 7 they were 6.4671 Å and 2.330 μB/f.u.
The twelfth trial reached 6.2521 Å and about 2.030 μB/f.u.
The final refreshed stress passed. These are optimizer steps. They give
neither a switching trajectory in time nor a bound on the spinodal.
A denser strain grid or a different way of preserving the electronic
state could recover a second solution beyond 4.25 Å.

## Numerical sensitivity at 4.21 Å

First freeze the same two Task 5 geometries throughout. Change one
setting group at a time. Keep the spin guesses from their respective
original DXMag starts. The gap is long A minus short start.
All calculations use half-shifted grids and cold smearing.

| Grid | Cutoffs (Ry) | Width (Ry) | M shorter | M taller | Gap (meV/atom) | Max absolute σzz (kbar) |
|---|---|---:|---:|---:|---:|---:|
| 4 × 4 × 4 | 55 / 600 | 0.020 | 2.0616 | 3.0501 | −10.107 | 0.31 |
| 4 × 4 × 4 | 70 / 700 | 0.020 | 2.0616 | 3.0507 | −9.861 | 11.62 |
| 8 × 8 × 6 | 70 / 700 | 0.020 | 2.0569 | 3.0436 | −10.013 | 11.38 |
| 8 × 8 × 6 | 70 / 700 | 0.015 | 2.0032 | 3.0464 | −11.085 | 13.74 |

The three successive changes in gap are +0.245, −0.151 and −1.072
meV/atom. Narrowing the smearing changes the shorter cell's M by
−0.0537 μB/f.u. Both changes at this last step exceed the corresponding
Task 5 sensitivity thresholds. The sign survives. The size is sensitive.
The order of these tests matters because the settings can interact.

### Release the height and ions at 8 × 8 × 6, 70 / 700 Ry and 0.015 Ry

The cutoff change produced large residual stresses. We added three
relaxations using the denser settings, initialized as described in
the [protocol addendum](stability_protocol.md#follow-up-added-during-the-run).

| p (Å) | Start | c (Å) | η | M (μB/f.u.) | σzz (kbar) |
|---:|---|---:|---:|---:|---:|
| 4.21 | Short | 6.40263 | 1.07538 | 2.02334 | −0.254 |
| 4.21 | Long A | 6.74994 | 1.13371 | 3.14667 | −0.097 |
| 4.29 | Short | 6.23494 | 1.02768 | 1.98767 | −0.069 |

The moment contrast at 4.21 Å grows from 0.9884 to 1.1233 μB/f.u.
The gap changes from −10.107 to −12.021 meV/atom between the
corresponding pilot and denser relaxed pairs. The lower-moment cell
still falls in the intermediate shape band, 1.05 < η < 1.08, for
η = c/(√2 p). We keep the original [Task 5 decision](endpoint_protocol.md).
Only one 4.29 Å geometry was released at baseline. No tight-grid
relaxation or continuous dense strain scan was performed.

## What controls the result at 4.25 Å?

At this period, the pilot paths find two different heights.
Cross both independent spin guesses with both frozen relaxed structures.
The two pilot columns change only initial spin at each geometry.

| Geometry | c (Å) | Pilot M, low guess | Pilot M, high guess | Denser M, one guess | Denser σzz (kbar) |
|---|---:|---:|---:|---:|---:|
| Increasing | 6.57457 | 2.99690 | 2.99685 | 2.93401 (high) | +9.28 |
| Decreasing | 6.29169 | 2.03325 | 2.03325 | 1.98747 (low) | +7.35 |

Changing the starting spin at a fixed geometry changes the pilot M by
less than 0.00005 μB/f.u. Changing geometry at fixed starting spin
changes it by about 0.964 μB/f.u. At a third, common geometry
(c = 6.50 Å and the 4.21 Å short-start fractional sites), the two
denser runs yield 2.77399 and 2.77425 μB/f.u. with stresses of
+18.49 and +17.98 kbar. This common cell is far from relaxed.

For the high guess on the taller geometry minus the low guess on the
shorter one, the fixed-geometry gap changes from −0.522 to −0.959
meV/atom with denser settings. Both lie in the ordering deadband.
The spin guesses tested here do not by themselves recover two different
moments on one fixed geometry. The data point toward coupled structural
and magnetic changes. They cannot exclude unseen electronic solutions
or isolate height from small internal-coordinate changes.

## Reproduce and audit

Use CPython 3.11 from the repository root. The default is offline.
The command rebuilds the original decks from the frozen parents,
validates the job records, reads log and XML observations, reruns
the refuter, and compares the full report. The CSV includes the two
inherited Task 5 anchors. In the explorer, open **How Lakatos tested
persistence** to inspect the witness and its optimization history.

~~~sh
python -B -S -m domains.magnetics.stability --check --html Mn2TiSn-stability.html --csv Mn2TiSn-stability.csv
python -m pytest -q tests/test_magnetic_stability.py tests/test_magnetic_fixed_cell.py
~~~

The [new archive](mn2tisn-stability.zip) holds 28 PWscf 7.5 jobs,
each with input, console log, process receipt and final XML.
The [parent archive](mn2tisn-pilot.zip) supplies the Task 5 geometry,
spin and trajectory data. All new jobs used the same solver binary
and two OpenMP threads per job. The new archive's SHA-256 is
`840f10c70201f2bbe00974e2b84f8ac5f2ad2d4638728bbcc5f6245b799b2847`. The inputs derive from the NIMS Spin Theory Group DXMag
HeuslerDB, 16 September 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
See the [source and solver credits](endpoint_protocol.md#reproduce)
for the database, PAW files, Quantum ESPRESSO and citations.

All accepted relaxations passed electronic and ionic convergence,
the final basis refresh, maximum absolute force component ≤0.0005
Ry/Bohr, and absolute out-of-plane stress ≤0.5 kbar. QE reports
a large *relative* SCF correction to tiny forces on 25 of 28 final
evaluations. The largest printed final total SCF force correction
among accepted new relaxations is 0.000071 Ry/Bohr. The report retains
these diagnostics. Avoid interpreting very small force differences.
Tighter electronic convergence is warranted for precision force work.

### Run new calculations

This command requires a separate Quantum ESPRESSO executable and
downloads the pinned UPFs if missing. Select a fresh working directory.
The default is serial. Up to six workers can run independent jobs.
A completed directory is verified before reuse. A partial directory
blocks reuse to protect interrupted work. Do not expect different
machines to reproduce optimization trajectories or file hashes.

~~~sh
python -B -S -m domains.magnetics.stability --root .runs/mn-check --pw pw.x --workers 2 --fetch --json .runs/mn-check.json --archive .runs/mn-check.zip
~~~

### Next discriminating test

Relax both 4.25 Å geometries at baseline and test 4.26 and 4.27 Å
from both sides at those settings. If the high-moment solution is
missed, use a fixed-spin scan to look for it, then release spin and
test stability. Only a resolved sign change between **distinct** relaxed
solutions could support the proposed reversal. These calculations
alone do not establish film growth, metastability or hysteresis.
