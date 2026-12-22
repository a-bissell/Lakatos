# A hundred instruments into the future

**Can a physical system be shaped so that a controller can afford to know less about it?**

[One-bit router drawing](one-bit-router.pdf) · [Editable drawing](one-bit-router.tex) · [Two-junction model](../../experiments/micromaze/twins.py) · [Mathematical draft](../micromaze/two-junctions.pdf)

This research note reconstructs the December 2026 Lakatos discussion. The numbers
mark ten stops in a thought experiment. Only the first has a bench drawing.
All proposed physical tests are open. The numerical routing results below
come from a discrete model.

## 1 · A one-bit magnetic router

Put two magnetic beads on a rail with two side pockets. One shared field
moves both beads. Each must reach its own pocket. The controller knows the
possible starts and sees a single optical window. The question is whether
it can match the time of a controller that sees the whole chip.

Print two interchangeable spacers. In one, the distance between turns is
12 mm. In the other, it is 14 mm. Keep the first turn and the optical window
fixed. This one change should make the difference between a free and a costly
loss of visibility in the ideal model.

For a start pair $s$, let $d(s)$ be its shortest joint route under full
visibility. For a set of detector sites $S$, let $\pi$ range over policies
that choose actions and when to stop from the history of readings. Define

$$
F=\max_s d(s),\qquad
R(S)=\min_\pi \max_s T_\pi(s),\qquad
\Delta(S)=R(S)-F.
$$

A policy that fails gets infinite time for that start. A deadline tie means
$\Delta(S)=0$. A stronger result would give one policy with
$T_\pi(s)=d(s)$ for **every** start. The distinction matters if the device
will see many easy starts.

### What moves the deadline?

Use scale $k=4$, branch height $h=1$, and a pitch of 2 mm. Turns are at
cells 12 and $12+g$. Each bead starts independently five to eight cells
before its own turn, giving 16 pairs. A pulse moves both beads at most one
cell in the same direction. Read the bit before the first pulse and after
every pulse, with no delay or time cost.

| Turn gap in cells | Full visibility | Window at 12 | Windows at both turns | Blind |
| ---: | ---: | ---: | ---: | ---: |
| 5 | 10 | 10 | 10 | 12 |
| 6 | 10 | 10 | 10 | 12 |
| 7 | 10 | 11 | 10 | 12 |
| 8 | 10 | 12 | 10 | 12 |

Numbers are worst-case pulses. The [spacing law](../../experiments/micromaze/README.md#when-can-two-junctions-share-one-detector)
gives the optimum over freely chosen single sites. The first turn attains
that optimum. For these parameters the penalty is
$\min(2,\max(0,g-6))$.

At gap six, bead B starts at 10, 11, 12 or 13. A hit at cell 12 after
two, one or zero right steps identifies the first three possibilities.
Three dark readings identify the last. At gap seven, starts 13 and 14
both pass unseen. One needs a turn after six right steps and the other
after five. A controller can spend a pulse trying both turns.

**Latency changes this prediction.** The separate Living Frontier search
on `codex/lakatos-palace` delays every reading by one pulse, begins blind
and reoptimizes the rail site. The best deadlines for gaps 5, 6, 7 and 8
then become 10, 11, 12 and 12. At gap six only site 11 attains 11.
The drawing describes immediate readings. Log the sampling time and the
first command that actually used each reading to distinguish these regimes.

### What would count as a test?

Start with the short test channel on page two of the drawing. The proposed
0.5 mm ball, 0.8 mm channel and translated magnet array are design choices
to evaluate. First check that a step, a blocked turn, a parked bead and the
array return stroke behave as the discrete model assumes. Repeat with both
beads. If resets drag a bead or two beads interact, preserve the failed
trace and revise the transition model before comparing controllers.

Use the Microfluidic Causal Chamber for loading and logging. Stop flow
during a run. Randomize start pairs and modes, and keep the command period
fixed, including reset and settling. Record the overhead video independently
for scoring. Give the limited controller only the allowed bit history.
Count failed deliveries, missed steps, false readings, elapsed time and
pulses. Compare the per-start traces as well as the worst observed time.
Finite bench trials cannot establish a worst-case guarantee over unmodeled
disturbances.

## 2 · A topological particle router

Replace channel walls with a patterned magnetic substrate. Drive colloids
with closed loops in the orientation of the applied field. Treat a loop
as a command and record the cell reached from each allowed start. The
[magnetic colloid experiments](https://doi.org/10.1038/ncomms11745)
motivate this choice of hardware.

Try two nearby loops with the same intended displacement. Does the same
sparse policy work for both? Robust displacement alone does not imply that
ambiguous starts can be controlled on time. A pair of indistinguishable
starts that require incompatible next loops would make that distinction
visible. [Synchronous droplet logic](https://doi.org/10.1038/nphys3341)
is another precedent for organizing many objects with one drive.

## 5 · Magnetic domains as physical memory

Use a track with reproducible domain-wall pinning sites. Give the controller
the same local readout after two different preparation histories. Apply the
same pulse. If the observed wall position agrees but the next-state
distributions differ, position alone is an inadequate state description.
Ask how much preparation history restores predictive power.

## 10 · A skyrmion computer

Imagine a patterned film with several magnetic textures, common drive
pulses and a small number of electrical readouts. Use independent imaging
to score the run, with magneto-optical Kerr imaging only where resolution
and contrast permit. Start by testing a simple operation such as moving two
occupied sites into a prescribed pair of output regions.

Can interactions implement a repeatable collective operation that would
require separate feedback for independent objects? Compare single-object
and multi-object trials. Track loss, creation and edge escape explicitly.
If the objects cannot be labeled reliably, score final occupancy and
recompute the full-information baseline for that task.

## 20 · Artificial spin ice

Program an array of interacting magnetic islands with a global field
sequence. Two different microstates can give the same coarse readout.
Can a short common sequence bring both to the same target arrangement?
Compare a target specified by its full spin pattern with a target specified
only by its defects. A change in the target changes the control problem.

## 30 · A superconducting vortex router

Imagine a type-II film with a designed pinning landscape. A singly
quantized vortex carries a [flux quantum](https://physics.nist.gov/cgi-bin/cuu/Value?flxquhs2e)
$\Phi_0=h/(2e)\approx 2.068\times10^{-15}\ \mathrm{Wb}$.
Here $h$ is Planck's constant. The proposed translation is

| Bead experiment | Vortex experiment |
| --- | --- |
| Bead on a rail | Vortex occupying a pinning site |
| Channel walls and turns | Potential barriers and competing transport paths |
| Shared magnetic step | Common current pulse |
| Occupied optical window | Thresholded local flux reading |
| Two destination pockets | Target occupation of two pins |

Can two different initial flux arrangements reach the same final pin
occupancy on the full-information deadline? Check first whether an
identical pulse from the same observed state gives reproducible transitions.
Vortex entry, motion between samples and loss at the boundary can all
invalidate the fixed-particle model. Quantized flux alone gives no
guarantee of deterministic motion.

## 40 · Coupled magnetic and superconducting films

Could one layer reveal enough about the other to control it? Take
[skyrmion–vortex coupling](https://arxiv.org/abs/2103.09808) as the starting
point. Compare control using a readout of the magnetic layer alone with
control using both layers. Score the superconducting target independently.
Vary the preparation and test whether the same readout still predicts
motion. A correlation during preparation might disappear during a pulse.

## 50 · The energy cost of ignorance

Can thermal noise reduce sensing? Fix the task, allowed failure probability,
deadline and reset protocol. Compare the number of sites needed as the
noise changes. Then ask how much energy the best policy uses at each
information budget. Price the drive, readout, controller, resets and retries
separately. Specify whether cooling is inside the accounting boundary.

At 4.2 K, $k_B T\ln 2\approx4.02\times10^{-23}$ J. This is the ideal
[Landauer scale](https://doi.org/10.1038/nature10872) for erasing an
unbiased bit in a symmetric memory under the usual isothermal assumptions.
It does not give the energy of a sensor sample or a drive pulse. A tie
in command counts could coexist with an energy penalty in either mode.

## 75 · Quantum vortex states

First ask which observations distinguish coherent evolution between
candidate configurations from classical switching. Specify preparation,
the interference signature, a classical alternative and the measured
coherence time. If the evidence supports only classical hopping, continue
with a stochastic classical controller. Resolving a flux quantum by itself
does not establish coherent control.

## 100 · A quantum hidden-start experiment

A possible paper title is *The Exact Cost of Hidden Starts in
Quantum-Controlled Physical Systems*. The question is whether a controller
with limited measurement access can prepare a target as quickly and
reliably as one given the classical preparation label.

Start with a finite ensemble of prepared states. Both controllers have
the same microwave controls, allowed measurements, reset options and time
budget. Only one gets the label. The reference controller has no oracle
for the evolving quantum state. Specify the measurement back-action,
feedback delay, coherence loss and fidelity criterion before optimizing.
A possible instrument pairs a quantum-limited amplifier with an FPGA
feedback loop. [Fluxonium feedback](https://arxiv.org/abs/1912.06814)
illustrates one element of that architecture.

Compare an open-loop sequence, adaptive measurement and label-assisted
feedback at the same target fidelity. Measurement can change the state
being controlled. A classical hidden-start argument transfers only after
its assumptions have been checked for this new experiment.

## What Lakatos should keep

For each run, save the model version, preparation label, allowed inputs,
timestamped observations, actions, stop decision, independent score and
the reason for any exclusion. Keep the hidden label outside the limited
controller's input. A useful counterexample is a replayable pair of runs
in which the same available information calls for different actions.
For stochastic systems retain repeated trials and uncertainty estimates.

Reproduce the classical table from the repository root with
`python -B -S paper/instruments/check_router.py`. The delayed comparison
is checked separately with `node palace/check-frontier.js` on the Palace
branch. Build the drawing by running
`pdflatex -no-shell-escape -halt-on-error one-bit-router.tex` twice in
this directory with TikZ, Latin Modern and hyperref installed.
