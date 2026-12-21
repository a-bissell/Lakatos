# Rotary homing and the limits of a priority claim

Targeted literature check, 21 December 2026. Priority remains open.

## Closest matches

**A robot on a cyclic track already appears in the sensor-design literature.**
Yulin Zhang and Dylan A. Shell, [Abstractions for computing all robotic
sensors that suffice to solve a planning problem](https://doi.org/10.1109/ICRA40945.2020.9196812),
ICRA 2020, pp. 8469–8475. In [§V.B and Fig. 5](https://arxiv.org/pdf/2005.10994#page=6)
the robot starts in segment 1 or 3 on a six-segment track. It moves forward
or backward to reach segment 5. A beacon and timer give angular
observations, with overlap where the track bends. The authors enumerate
sensor maps subject to fabrication constraints. The comparison to make here
is quantitative. For an arbitrary number of equally spaced detents, one
fixed binary marking and one policy must serve **all** starts. We charge
every unit command and optimize the worst-case time to a particular detent.

**Preserving full-information performance with fewer observations is also
an established question.** Alyzia-Maria Konsta, Alberto Lluch Lafuente and
Christoph Matheja, [What Should Be Observed for Optimal Reward in
POMDPs?](https://doi.org/10.1007/978-3-031-65633-0_17), CAV 2024, pp. 373–394.
Their [opening grid example](https://arxiv.org/pdf/2405.10768#page=2)
compares expected step counts for a random starting state under different
observation budgets. Here the cost is a guarantee over starts. The design
budget counts identically marked positions on a single binary track, even
when many layouts have the same number of possible readings.

**Adaptive synchronization to a designated state predates this model.**
Hüsnü Yenigün, Nina Yevtushenko and Natalia Kushik,
[The complexity of checking the existence and derivation of adaptive
synchronizing experiments for deterministic FSMs](https://doi.org/10.1016/j.ipl.2017.07.001),
*Information Processing Letters* 127 (2017), pp. 49–53. The
[publisher abstract](https://www.sciencedirect.com/science/article/pii/S0020019017301230)
addresses existence for complete and partial machines. Q. Guo's
[2006 thesis, §4.3, Def. 4.3.3](https://bura.brunel.ac.uk/bitstream/2438/3064/1/FulltextThesis.pdf)
explicitly describes identifying the current state and then transferring
to the desired one. In automata terminology *homing* can mean identifying
the current state. Mechanical homing here requires actually ending at zero.
Every move is a permutation, so two distinct starts that generate the
same readings under one policy remain distinct. A successful policy must
distinguish those starts, although it may move toward home while doing so.

## Other relevant precedents

| Work | What carries over and where the comparison ends |
| --- | --- |
| Blai Bonet, [Deterministic POMDPs Revisited](https://proceedings.mlr.press/r7/bonet09a.html), UAI 2009, [§§3–4](https://bonetblai.github.io/reports/UAI09-detpomdps.pdf) | Uncertainty confined to the initial state, worst-case optimization, and search over sets of possible states are standard. Bonet assumes absorbing goals and observations on entry. Our zero detent can be passed through, and the initial reading is free. |
| Michael Erdmann, [Understanding Action and Sensing by Designing Action-Based Sensors](https://doi.org/10.1177/027836499501400506), 1995 | A plan designed with perfect sensing can reveal how little sensing suffices. The rotary design restricts that sensing to one static binary pattern. |
| K. Chatterjee, M. Chmelík and U. Topcu, [Sensor Synthesis for POMDPs with Reachability Objectives](https://arxiv.org/abs/1710.00675), ICAPS 2018 | Studies additional observations and small-memory policies for almost-sure reachability. A deterministic deadline for every start is a stricter performance criterion. |
| G. Dudek, K. Romanik and S. Whitesides, [Localizing a Robot with Minimum Travel](https://cim.mcgill.ca/~mrl/pubs/dudek/siamj_abs.html), 1998 | The robot moves to resolve an unknown location on a known map. Terminal localization suffices in their polygon model. |
| R. M. Jungers and V. D. Blondel, [Observable Graphs](https://arxiv.org/abs/cs/0702091), 2007 preprint | Characterizes position recovery from edge-color sequences. The controller here chooses its path based on vertex readings and has a specified terminal position. |
| A. Bhattacharya, B. Gorain and P. S. Mandal, [Treasure Hunt in Graph using Pebbles](https://arxiv.org/abs/2209.00857), 2022 preprint | The oracle placing identical pebbles knows the start and target. A single fixed rotary pattern must handle all starts, and the controller knows its design. |
| V. Katter et al., [Synchronize or Reveal](https://arxiv.org/abs/2611.35907), November 2026 preprint | The warehouse planner bounds the number of possible configurations by merging possibilities or eliciting different observations. Reversible rotary steps rule out merging under a common command. |
| K. C. Wolfe and G. S. Chirikjian, [Error-Tolerant Cyclic Sequences for Vision-Based Absolute Encoders](https://doi.org/10.1007/978-3-642-55146-8_17), 2014, [Fig. 1](https://rpk.lcsr.jhu.edu/wp-content/uploads/2014/08/Wolfe12_Error-Tolerant.pdf#page=2) | Coded cyclic tracks identify wheel angles from local windows. The present objective charges movement to a destination and permits adaptive reversals. |
| G. Miljković et al., [Pseudorandom Position Encoder With Direct Zero Position Adjustment](https://indel.etf.unibl.org/2014/resources/Proceedings_2012/xPaper_21.pdf), INDEL 2012 | Discusses serial reading and two heads for handling reversals. The rotary model assumes that each commanded step and its direction are known exactly. One binary reader under that assumption does not solve direction or missed-step detection in hardware. |

## Scope and open checks

The comparison to report is the exact dependence of the required number
of ticks on the binary pattern, ring size and time of position disclosure.
The reviewed sources did not establish the same combination of bounds.
The cyclic geometry, use of sparse observations, search over sensor maps,
and recurrence on sets of possible states each have clear precedents.

An added identical mark changes the partition of positions. For example,
the layouts {0} and {0, 3, 6} on eight positions give incomparable
partitions. A controller that receives a genuine refinement can always
recover the old reading and run the old policy. A longer optimal time
after adding marks does not contradict that monotonicity.

Web and arXiv searches included the following terms and combinations.

- Robotics and controls — `"cyclic track" "robot" "sensor maps"`,
  `minimum travel robot localization`, `robot optimal observation sensor design`.
- Planning and testing — `"deterministic POMDPs" worst`,
  `"adaptive synchronizing" shortest`, `sensor synthesis reachability`.
- Graphs — `"observable graphs" coloring`, `agent localization colored ring`,
  `anonymous graph treasure hunt identical pebbles`.
- Instrumentation — `single-track serial encoder homing time`,
  `cyclic sequences rotary encoder`, `carousel single sensor home index`.

This screen used public papers, abstracts and indexed results. The
Yenigün et al. comparison relies on the publisher abstract. For Katter
et al. the indexed abstract and a [copy of the preprint](https://borowiecki.dev/pdf/2611.35907)
were accessible. Before making a priority claim, check forward citations
of Zhang and Shell, the full FSM article, and industrial literature on
distance-coded indicators and carousel initialization. No exhaustive
patent search or hardware validation is implied.
