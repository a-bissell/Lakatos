# Do the two Mn₂TiSn solutions persist?

**Task 6 · 22 December 2026 · Exploratory protocol.** We chose the paths
and comparisons as the first calculations ran. These tests follow up
the [coarse endpoint study](endpoints.md). Keep its original reversal
criterion and numerical tolerances [unchanged](endpoint_protocol.md).
Treat the two questions separately.

## 1. Does the electronic contrast survive a change of settings?

Fix the final cell and sites from each of three Task 5 runs. Use the
short start and long A start at p = 4.21 Å, and the short start at
4.29 Å. These labels specify ancestry. At 4.21 Å the first two had
different final *geometries*. Restart each electronic calculation from
atomic densities with its original DXMag spin guess. Leave total spin
free. Compare the magnitude of the signed total moment divided by two
and the signed long A minus short energy difference **within** a setting
at 4.21 Å. Use the baseline on all three geometries.

| Step | Half-shifted grid | Wavefunction / density (Ry) | Cold smearing (Ry) |
|---|---|---|---|
| Fixed pilot reference | 4 × 4 × 4 | 55 / 600 | 0.020 |
| Increase cutoffs | 4 × 4 × 4 | 70 / 700 | 0.020 |
| Densify grid | 8 × 8 × 6 | 70 / 700 | 0.020 |
| Narrow smearing (baseline) | 8 × 8 × 6 | 70 / 700 | 0.015 |

Report the signed gap and change from each preceding row. A change above
0.5 meV/atom or 0.05 μB/f.u. flags sensitivity on the Task 5 scale.
Treat ±1 meV/atom as unresolved for ordering. This sequence tests
conditional effects in one order. It cannot separate interactions.
Check stress and forces even for successful electronic solutions. A
fixed cell does not establish a minimum at the new settings.

At p = 4.25 Å, c = 6.50 Å, use the same fractional sites from the
4.21 Å short-start result twice at baseline. Change only the three
starting spin amplitudes (short vs long A). Ask if these two starts
alone give distinct final moments in this one frozen structure.

## 2. Does the relaxation retain a memory of its starting end?

Use identical pilot settings along both paths. Increase the imposed
period p from the 4.21 Å long A solution in 0.02 Å steps through 4.29 Å.
Decrease p from the 4.29 Å short-start solution through 4.21 Å. Include
the two Task 5 origins in the comparisons. For each step, take the
previous fractional coordinates and species-mean site moments, guess
c′ = c − 2(p′ − p), and relax z height and ions. Start from fresh atomic
densities each time. No charge density or wavefunction is transported.

Require the [same electronic, ionic, force and refreshed stress
checks](endpoint_protocol.md) at every step. Retain any failed pressure
check and use the same stress-based height correction before a fresh
relaxation. Never propagate a failed result.

Test whether the outputs remain distinguishable throughout the three
interior periods. At each common p, compare height, moment magnitude
and energy. Mark a match only when all differences are ≤0.01 Å,
≤0.05 μB/f.u. and ≤0.5 meV/atom. Also report the maximum fractional
coordinate difference modulo one and the largest site-moment discrepancy
allowing overall spin reversal. Report the first sampled match in
increasing p and all subsequent results, even if they separate again.
A match can arise from the initialization or the optimizer. It cannot
locate a physical spinodal or demonstrate a switching field, hysteresis
or the absence of another solution.

## Follow-up added during the run

After the cutoff-only tests gave more than 11 kbar of residual stress,
we added **three baseline relaxations**. Start each from its fixed-cell
baseline result. Carry the site averages and fractional coordinates.
For the initial height only, add σzz / K to c, capped at ±0.08 Å.
The approximate K values of 250, 220 and 335 kbar/Å respectively use
the local slopes from the pilot short 4.21, long A 4.21 and short 4.29
trajectories. They are initialization aids. Let BFGS choose the heights
and ions. Require the Task 5 acceptance tests. Allow up to two fresh
stress corrections per relaxation, retaining every attempt. Report
both 4.21 Å outcomes even if they coincide. Releasing just one 4.29 Å
seed leaves the number of solutions at that end open.

After the two fixed 6.50 Å starts agreed closely, we added a second
midpoint check. Cross the same two DXMag spin initializations with the
two relaxed pilot geometries obtained at 4.25 Å. Freeze each geometry
and use pilot settings for all four fresh SCFs. Compare the effect
of changing spin initialization at fixed geometry and the effect of
changing geometry with each spin initialization held constant. The
geometry includes the fractional sites as well as c. Two starts cannot
exhaust possible solutions.

Because the two pilot midpoint energies fell inside the ±1 meV/atom
deadband, we then repeated two of those four frozen-geometry SCFs at
baseline. Keep the high spin guess on the increasing-path structure
and the low guess on the decreasing one. Test how sensitive their gap
is to the settings change. This comparison does not release either
geometry, and it does not cross both spin guesses at baseline.

For pseudopotentials, sources, licenses, symmetry and solver conventions
see the [endpoint protocol](endpoint_protocol.md). All comparisons are
calculations on an ideal ordered, collinear film model.
