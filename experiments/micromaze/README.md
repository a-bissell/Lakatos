# Magnetic microrobot maze

## When is sensor latency free?

Open [the latency map](latency.html) offline and choose **Controller’s Eye**
at the top. The replay follows one fixed run with a one-pulse delay. You
can change the geometry and delay on the map independently of the replay.

* **Why UP at 8?** pauses after seven pulses. B could occupy rail cell
  27, 28 or 29. A shared UP catches any bead at a junction.
* **Why RIGHT at 14?** pauses after thirteen pulses. Compare the best
  guaranteed finishes for the four possible next commands. Choosing UP
  would cost a pulse in the worst case, even though it would park A on
  this particular run.
* **Go to crossing** shows the state after pulse 14. Switch between
  **Actual positions** and **Controller’s Eye**. Advance one pulse to
  see the hit arrive. The 18 remaining starts shrink to three, all with
  the same present positions.

The replay filters all 36 starting pairs using only the delivered bits.
At time t the newest bit describes the state at t−1. The matrix keeps
distinct starts even when their present positions coincide. A dashed
bead marks a possible position. A solid bead in Controller’s Eye means
all compatible starts agree on the position of that bead.

The [research draft](../../paper/micromaze/latency.pdf) extends the
two-junction spacing law. Each robot starts between k+1 and 2k cells before
its goal column. The gap g is at least k, the height h is positive, and
the two robots receive identical pulses. One freely placed detector reports
anonymous occupancy. Its sample after u pulses is first available at decision
u+d, including the initial sample at u=0. All parameters are integers.

* **Full visibility.** The best worst-case time is 2k+h+1 exactly when
  g+d ≤ k+2 or k=2. To preserve every individual shortest time, place the
  detector from Q−k−2 through P−d inclusive, with turns P=3k and Q=P+g.
  This interval can be empty even when k=2 ties by blind control.
* **Instantaneous sensing.** Put c=g−k. For positive delay the optimum
  stays unchanged in the full-speed cases, when g ≥ 2k (blind is already
  optimal), or in one reversal regime. That regime requires 3 ≤ c < k,
  d=1, and either c ≥ 6 or (k,c)=(6,5). Its sole winning site is P+1.
  The comparison allows each controller to choose its own fixed site.

At k=4, g=6, h=1, d=2, treating delay as extra gap predicts 12 pulses.
An up pulse buys time for the return of a reading and 11 suffice. At
k=8, g=11, h=1, d=3, the best right/up policy takes 22 but unrestricted
motion takes 21. The draft gives the forward formula and an exact finite
search for the unrestricted cost outside the two equality tests.

Run the following commands at the repository or kit root with Python 3.11.
The first command recomputes the [audit](latency-results.json), including
the Lakatos refutation, all-site searches, and constructed policy replays.
The second runs the maze tests. Both use only the standard library.

```sh
python -B -S -m experiments.micromaze.latency_audit --check
python -B -S -m unittest discover -s tests -p "test_micromaze*.py"
```

Run `node experiments/micromaze/check_latency.js` to check the map against
the recorded audit, reconstruct each replay frame from full histories,
and solve all 68 choices of prefix and forced next command independently.
Each displayed finish includes pulses already spent and assumes optimal
control thereafter. Each observation branch can stop separately.
Striped bars mark bounds when the exact unrestricted cost needs further
search. The classification of free latency is exact at every map cell.

For a quick calculation in Python, use [the closed tests and exact
optimizer](latency.py). The residual search can be exponential. The
[delayed controller](delay_solver.py) accepts row-major maze cell indices
for experiments with a fixed installation, including stem detectors.

```python
from experiments.micromaze.twins import Comb
from experiments.micromaze.latency import best_time, downstream_witness

board = Comb(6, 11, 1)
policy = downstream_witness(board)
assert (board.full, board.best_single, best_time(board, 1), board.blind) == (14, 17, 17, 18)
assert policy.site == 19 and policy.check(board, 1) == 17
```

## Can four installed detectors always preserve the deadline?

**No.** The [new research draft](../../paper/micromaze/indispensable.pdf)
gives a five-site counterexample and a proof that the number of essential
installed sites is unbounded. It supersedes the conjecture on page 7 of
the earlier two-junction note. The spacing law for freely chosen sites
still holds.

Open [the five-detector simulator](four-detectors.html) offline. In **Wrong
stem**, B temporarily enters A's goal. Watch the compatible starts fall
from 70 to one as B waits and A moves left. **Two blanks** and **Early
alert** use the same controller on different starts. Toggle sites to
switch between optimal controllers for all 32 subsets of the installed set.

The rail extends from 0 to 79. A starts at 10 through 19, B at 29 through
38. Their goals are the cells above 30 and 49 respectively. Each detector
gives one anonymous occupancy bit. Every combination of starts counts.

| Enabled sites | Worst-case pulses |
| --- | ---: |
| Full visibility or rail detectors at both turns | 22 |
| Rail 10, 11, 15, 52 and the stem above 30 | 28 |
| Drop just rail 10, rail 11 or the stem from that set | 29 |
| Drop just rail 15 or rail 52 from that set | 30 |
| Blind | 30 |

The 32 policy records in the HTML and [summary](installed-results.json)
use bit positions 0 through 4 in the listed order. The 100 words in
each record use ascending A start, then ascending B start. The controller
looks up each command by observation history, including stop.

The [family construction](indispensable.py) gives r+3 essential sites
at k = 5 × 2^r + 3 for each positive integer r. It is a separate family
from the small example above. The [audit](installed_audit.py) checks
every one of the 32 finite optima with an independent shorter-deadline
test and a policy replay. It also runs the Lakatos refutation, checks
the original selection rule at k = 9, and exercises the family through
r = 4. The proof of necessity for arbitrary r is in the draft.

Run at the repository or extracted kit root with Python 3.9+ and optionally Node 18+.

```sh
python -B -S -m experiments.micromaze.installed_audit --check
python -B -S -m unittest discover -s tests -p "test_micromaze*.py"
node experiments/micromaze/check_four.js
```

Remove `--check` to refresh the summary and the policies embedded in
the viewer. All experiments are in the idealized discrete model.

## When can two junctions share one detector?

Read the [two-junction draft](../../paper/micromaze/two-junctions.pdf) and open
[the offline explorer](two-junctions.html) in a browser. Choose scale 4 and
height 1. Try **Last overlap**, **Past overlap** and then gap 8. With one
detector the worst-case time rises from 10 to 11 to 12 pulses. At gap 7,
switch to **Both junctions** to recover the full-visibility deadline of 10.
Each playback command, including stop, is looked up by the bit history.

This extension gives each robot a separate upward branch. The turns are at
P = 3k and Q = P + g on a rail ending at 6k + g. The branches have height h.
Each start is independently k+1 through 2k steps before its turn, with g >= k >= 2.
The one-site penalty over full visibility is min(k-2, max(0, g-k-2)). The
first junction always attains that bound. A single site matches every
individual shortest time exactly when it lies in [Q-k-2, P]. If that site must
always start dark, the only solution is P at g = k.

[The model](twins.py) also supports regular rows of branches and replays a family
with unequal spacing where temporarily entering the wrong stem saves time.
[The installed-site study](twins_sites.py) asks how many existing sites
are needed to preserve the best available deadline. At k=5, g=15, h=1,
all four sites {5, 16, 20, 31} together give 14 pulses. Every proper subset
takes 15. The conjecture passed all layouts on twelve small boards by
comparing the smallest and largest placements with the same extrema.
The 10,820 classes are a finite check. The larger examples above resolve
the general conjecture negatively.

Run from the checkout or extracted kit root with Python 3.9+ and optionally Node 18+.

```sh
python -B -S -m experiments.micromaze.twins_audit --check
python -B -S -m unittest discover -s tests -p "test_micromaze*.py"
node experiments/micromaze/check_twins.js
```

The [audit](twins_audit.py) compares the formulas with unrestricted command
search. Remove `--check` to regenerate [twins-results.json](twins-results.json).
The array `rail_times` is indexed by x. The array `stem_times` lists pairs
of sites from the top row downward in A, B order. All entries are optimal
worst-case pulse counts. Two selected examples are checked a second time
by [independent finite-horizon recursion](audit.py). The draft contains
mathematical arguments and finite checks. Physical validation and Lean
formalization remain open.

## When is one bit as fast as full visibility?

Read the [eight-page research draft](../../paper/micromaze/one-bit.pdf) or open
[the T-junction explorer](junction.html) directly in a browser. Set the scale to 4 and
the height to 1. Choose **Two-site example** and toggle sites 4 and 13. The best
worst-case times are 12 pulses blind, 10 with either detector alone and 9 with both.
Nine is the full-vision deadline. Selecting site 9 alone also matches the shortest
time of every individual start. A positive reading at site 4 can occur at startup.

The paper gives a general finite criterion based on the first differing command,
a six-cell example where checking starts in pairs fails, and an exact formula for
arbitrary detector sets on a family of T-junctions. The theorem concerns the
specified start intervals, goals and movement rule. It does not rank arbitrary
T-shaped devices with other start sets. All results are for the discrete model.

Run the following at the repository or extracted kit root.

```sh
python -B -S -m experiments.micromaze.junction
python -B -S -m experiments.micromaze.pairwise
python -B -S -m experiments.micromaze.theory --check
node experiments/micromaze/check_junction.js
```

The [theory checks](theory.py) compare the [constructive policy](junction.py) with
the original exact solver. [Recorded results](theory-results.json) use nonnegative
numbers for rail cells and negative numbers for stem heights. In the separate
six-cell example, paper cell 5 has grid index 7 because the row-major indexing
includes two intervening walls. Regenerate the manuscript by running
`pdflatex -no-shell-escape -halt-on-error one-bit.tex` twice in `paper/micromaze`.

## Original four mazes

**One fixed occupancy detector matches full visibility on every one of 16 hidden starts in the Crossing maze.** The two robots finish together in 9–15 pulses. With the same actuator and no observations the shortest guaranteed sequence takes 19 pulses.

Open [micromaze.html](micromaze.html) locally in a browser. Everything it needs is embedded. Choose **Crossing**, select A at B3 and B at A4, and step through pulse 3. The limited controller still considers three possible pairs while the camera knows the exact pair. The two controllers choose different routes and both finish in 13 pulses. Click a new detector cell to rerun the comparison.

![One-bit control of the Crossing maze](crossing.gif)

## The experiment

A and B have distinct goals. A pulse moves both robots by up to one square in the same cardinal direction. Walls and stationary robots block motion. A follower may enter a cell the leader vacates. Neither robot can be controlled separately. A robot may leave its goal. Both must occupy their assigned goals when the controller stops. Each run may stop at a different time.

The full controller knows the ordered pair of starting positions. A blind controller has no readings. A limited controller reads its detector before each pulse and before stopping. It knows the maze and the set of allowed starts and can remember previous readings. The displayed true locations are available to the viewer. The limited policy chooses commands using only the sensor history.

We count equal-duration pulses. Readout has zero cost. This deterministic grid model assumes exact motion and sensing. It omits drag, diffusion, magnetic interactions, actuation error, and any delay while the sensor settles. The numbers describe simulated control time. Physical validation remains open.

The shared-field idea is related to [Becker, Demaine, Fekete and McLurkin, ICRA 2014](https://erikdemaine.org/papers/Tilt_ICRA2014/). Their tilt model runs until blocked. Here each pulse is limited to one cell.

## Two meanings of equal speed

For a start pair s, let d(s) be the shortest joint path under full visibility. F is the largest d(s). R is the smallest deadline one observation-based policy can guarantee across the entire start set. Every limited controller is also a candidate for the fully informed controller, so R ≥ F.

- **Worst-case tie** means R = F. Some easy starts may pay a penalty.
- **Every-start tie** requires a single policy taking exactly d(s) pulses for each s. A green cell in the placement map shows this stronger property. The search checks whether such a policy exists independently of how it breaks ties among worst-case-optimal policies.

| Maze | Ordered starts | Full F | Best one-bit R | Blind | Sites matching F | Sites matching every start |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Crossing | 16 | 15 | 15 | 19 | 5 of 27 | 2 of 27 |
| Pocket | 9 | 7 | 7 | 9 | 4 of 16 | 1 of 16 |
| All positions | 156 | 13 | 13 | Impossible | 1 of 13 | 0 of 13 |
| One wall | 16 | 14 | 15 | 15 | 0 of 29 | 0 of 29 |

Crossing, Pocket and One wall use an anonymous bit reporting whether **either** robot covers the detector. All positions requires a different one-bit sensor that responds **only to robot B**. Its 13 open cells admit all 13 × 12 ordered starts. If the sensor cannot distinguish labels, exchanging the two robots initially gives identical observation and command histories forever. Their positions stay exchanged. They cannot both satisfy the same two distinct labeled destinations. This also rules out blind control on that maze.

## Why D4 works

Coordinates use columns A–F and rows 1–5 from the top. Crossing has walls E1, D2 and E3. Robot A starts in B2, B3, C3 or C4 and must reach F1. Robot B starts in A4, A5, B5 or C5 and must reach A1. Every combination is included.

With the detector at D4 every start initially gives zero. The controller first moves right. Walls can hold one robot in place while the other advances, merging possible states. In the successful policy A crosses the detector first and B second on every run. The bit never identifies them directly. The times of those two events distinguish the remaining choices on the way to the goals.

Each entry is the number of shared pulses taken by **both** full and one-bit controllers.

| A start / B start | A4 | A5 | B5 | C5 |
| --- | ---: | ---: | ---: | ---: |
| B2 | 14 | 14 | 15 | 15 |
| B3 | 13 | 13 | 14 | 14 |
| C3 | 11 | 11 | 12 | 13 |
| C4 | 9 | 10 | 11 | 12 |

For the animated example the initial pair is B2 and B5. The one-bit commands are `RDRDRRULLLUUULL`. Before pulses 5 and 10 the sensor returns one. After eight pulses the current pair is already known. Detection and positioning happen on the same route.

## What Lakatos tested

[The campaign](../../domains/micromaze/campaign.py) enumerates all subsets of four wall cells E1, D2, E3 and D3 using the same starts and goals as Crossing. The bit mask uses weights 1, 2, 4 and 8 respectively. Four of 16 geometries have an unreachable start under full visibility. Across the remaining 12 geometries the search evaluates all 332 one-detector placements. Eleven geometries admit a worst-case tie and three admit an every-start tie. These counts apply only to this family, which was selected after exploration.

The Lakatos engine schedules two explicit conjectures and returns counterexamples for both.

1. Moving the detector west from D4 to C4 preserves the stronger property. B4 still ties the deadline but no matching policy can be individually fastest for every start.
2. Removing D2 preserves the possibility of a one-bit worst-case tie. Removing E1 as well leaves only E3. None of its 29 one-site detectors can attain the 14-pulse full deadline. Of 406 pairs of distinct detectors, 49 attain it. Try B2 and D4 together in **One wall**. Each gives a separate occupancy bit.

These are finite computational results. The engine checks proposed claims on the stated families. This experiment gives no estimate of the fraction of arbitrary mazes that permit a tie and makes no discovery-priority claim.

## How the simulator checks a claim

[The solver](../../domains/micromaze/solver.py) computes full-vision distances by reverse breadth-first search over ordered position pairs. It partitions the initial possibilities by their readings. For each group the controller must find a common action such that every new reading leads to a solvable group with one less pulse. Equal positions are merged. A group can stop only when it contains just the ordered goal. Searching deadlines from F upward gives an exact first success. The every-start test admits only moves decreasing every remaining pair's full-vision distance by one.

[The independent checker](certify.py) recomputes motion by advancing the leading particle first. It validates every observation, command prefix, possible-pair count and stop in the two principal examples. It separately computes the blind optimum by breadth-first search over sets of positions. [Differential tests](../../tests/test_micromaze_audit.py) compare 1,920 moves and 7,182 deadline decisions on small boards with [a second recursion](audit.py). No Lean proof is claimed here.

## Reproduce from the repository or extracted kit root

Python 3.9+ with the standard library suffices for the simulation, search and report. The viewer opens offline. Node.js 18+ runs the optional viewer check. Regenerating the included GIF uses Windows and .NET Framework 4.

```sh
python -B -S -m domains.micromaze
python -B -S -m domains.micromaze --spots B4
python -B -S -m domains.micromaze --maze single --spots B2 D4
python -B -S -m domains.micromaze --maze unknown --mode B --spots A2 --json
python -B -S -m domains.micromaze.campaign
python -B -S -m unittest discover -s tests -p "test_micromaze*.py"
python -B -S -m experiments.micromaze.build --check
node experiments/micromaze/check_viewer.js
```

Remove `--check` to regenerate [results.json](results.json) and [micromaze.html](micromaze.html). To render the animation run `python -B -S experiments/micromaze/render_gif.py`. The JSON uses zero-based row-major cells counting walls. A null full or blind time in the retained results indicates a proven obstruction. For custom requests exhausting `--extra` returns an unresolved deadline with exit code 2. The number of possible groups can grow exponentially. Use small grids.

### Define another maze

```python
from domains.micromaze import Maze

m = Maze(["..#..", "..#..", ".....", "..##."], (12, 14),
         [(a, b) for a in (1, 5, 6) for b in (11, 15, 16)])
r = m.controller("binary", [11]).solve()
assert (m.full, r.horizon, r.pointwise) == (7, 7, True)
```

Omit the start list for all distinct ordered pairs. Modes `A` and `B` detect one label, `binary` detects either, and `tagged` distinguishes empty, A and B. Each site has its own output. Modes `blind` and `full` take no site list.
