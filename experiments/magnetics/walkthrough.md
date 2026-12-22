# How to use Lakatos on a materials question

**One experiment you can run in a minute.** From the repository root
on `codex/magnetics`, run these commands with CPython 3.11. The first
replays the state screen. The second regenerates it in memory and
prints the first counterexample and the film shortlist. Neither runs
a solver or requires packages or a network connection.

~~~sh
python -B -S -m domains.magnetics.magnetic_states --check
python -B -S -c "from domains.magnetics.magnetic_states import run; r, _ = run(); v = r['volume']; print(v['status'], v['witness']['formula'], r['leads'])"
~~~

The second command prints `REFUTED Mn2FeAl ['Mn2TiSn']`. Why two names?

## 1. Read a counterexample

We asked whether the larger-volume state always has the larger moment
magnitude in a panel of regular cubic Heuslers. We took the closest
qualifying pair per formula. Ninety of 99 pairs followed the rule.
One counterexample is enough to rule out "always".

| Mn₂FeAl, same cubic ordering | Volume (Å³/atom) | Moment magnitude (μB/f.u.) |
|---|---:|---:|
| Lower energy | 11.7667 | 0.9353 |
| 1.382 meV/atom higher | 11.6154 | 3.5291 |

The smaller cell has the larger moment. The [domain test](../../domains/magnetics/magnetic_states.py)
checks the sign of the product of the volume and moment differences.
It returns agreement, a witness on failure and the number of cases.
The [refuter](../../lakatos/refuter.py) first checks two motivating
examples, Fe₂MnSb and Rh₂NiSi, then tries other formulas. It records the
first failure, Mn₂FeAl. The 90/99 tally comes from a separate complete
pass through this panel. The test is marked `@sampled` because it covers
a selection of calculated structures.

## 2. Choose the next calculation

A useful counterexample can be a poor film candidate. For Mn₂FeAl, an
inverse tetragonal alternative already lies about 100 meV/atom below
the cubic reference. We asked a separate engineering question. Could
two competitive structures with the same chemical ordering respond
differently to a common imposed in-plane period?

The [screen](magnetic_states.md) compared 9,072 ternary formulas from
the DXMag data. There were 318 with competitive moments and energies
across the four prototypes. Eleven survived the additional energy-above-hull
cut. Matching the film geometry, varying the assumed elastic moduli,
and checking chemical ordering and the available phonon data left
Mn₂TiSn as the lead. Those selection rules were research decisions.
The screen did not measure a film.

## 3. Find the boundary between tools

| Who or what | What happened here |
|---|---|
| Researcher and coding agent | Choose questions, descriptors, cutoffs, data splits, control experiments and interpretations. Implement the domain-specific tests. |
| [Lakatos fitter](../../lakatos/empirical.py) and [repair search](../../lakatos/repair.py) | In the [initial study](README.md#original-pilot), search a bounded equation family and try restrictions that exclude counterexamples. The known Slater–Pauling equation served as a calibration target. |
| [Lakatos refuter](../../lakatos/refuter.py) | Challenge an explicit claim on additional cases. Preserve scope, status and a failing example. The same interface works for chemical substitutions, state pairs and strain paths. |
| [Domain scripts](../../domains/magnetics/) | Read records, select comparable structures, convert units, construct solver inputs and verify output. |
| Quantum ESPRESSO | Solve the electronic structure problem and relax the allowed degrees of freedom. It has no role in choosing which hypothesis to test. |

This work uses the existing Lakatos Python interfaces. The frozen discovery
learner and the Lean proof pipeline are unchanged. A numerical witness
can rule out a statement about the computed data. It cannot prove a
material law.

## 4. Replay, then inspect the new witness

~~~sh
python -B -S -m domains.magnetics.endpoints --check
python -B -S -m domains.magnetics.stability --check --html Mn2TiSn-stability.html
~~~

Open `Mn2TiSn-stability.html` and compare **4.25** with **4.27**.
Each pilot path starts at a different end of the strain interval.
[The test](../../domains/magnetics/stability_analysis.py) asks whether
the final height, moment and energy remain distinguishable. The original
4.21 Å example motivates the conjecture. The 4.23, 4.25 and 4.27 Å
points challenge it. The other endpoint, 4.29 Å, is reported separately.
Check the stored [report](stability.json) under `track` for the claim,
verdict, witness and every pair. A match can reflect the behavior of the
optimizer even when another physical state exists.

Replay reads archived inputs, logs and XML. To commission new solver
runs, use the [calculation instructions](stability.md) in a fresh working
directory. Keep the original comparison thresholds intact when trying
a new hypothesis so both verdicts remain auditable.
