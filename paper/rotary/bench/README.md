# Eight-detent homing prototype

**Simulation only.** The header implements a four-tick controller for
marks at 1, 3 and 4. No physical run has been conducted. Position 4 is
four steps from home, so a four-tick guarantee meets the full-information
lower bound even with just one binary input.

## Try the printed discs by hand

Print [rotary-targets.pdf](rotary-targets.pdf) at actual size. Use a fixed
pointer at the top and turn a disc beneath it. A black sector produces 1,
white produces 0. Read only at the center of a settled detent. Disc D has
four adjacent marked samples, even though there is white space between
the sectors. The transition count in the paper refers to sampled bits.

```sh
python -B -S paper/rotary/bench/bench.py --disc C
python -B -S paper/rotary/bench/bench.py --disc D --one-error
```

Start with any of the eight detents aligned to the pointer. Enter only
the bit at the pointer. Follow each command, including the final command.
Positive steps rotate the printed disc clockwise and advance its index.
Confirm that position 0 is now at the pointer. The script receives no
starting index or ground truth. To test the second policy, deliberately
report the opposite color once during a run. Do not add a motion error.

The nominal settings A, B, C and D take 7, 8, 4 and 4 ticks respectively.
With one allowed reading error, use C for 8 ticks or D for 7. Run
`python -B -S paper/rotary/bench/bench.py --self-test` to replay the six
policies in software.

## Reproduce the model

From the checkout root, use Python 3.9+ and, optionally, a C99 compiler.

```sh
python -B -S paper/rotary/bench/generate.py
cc -std=c99 -Wall -Wextra -pedantic paper/rotary/bench/replay.c -o replay
./replay
```

The Python check derives the table from `domains.rotary.solve`, compares
the header with the generated version and prints every nominal trace.
Use `--write` to regenerate the header. The standalone C simulation needs
only `rotary8.h` and `replay.c`. Exit zero means it checked all eight starts,
the other eight four-bit words, nonbinary inputs, terminal behavior and
the undetected error below.

## Bench procedure

1. Number detents 0 through 7 so a positive command increments the index
   modulo 8. With the rotor settled, a single fixed detector must read
   1 at positions 1, 3 and 4 and 0 elsewhere. Verify the direction and
   readings over a full turn before testing.
2. Record the true index with an independent camera or reference encoder.
   Keep that signal, the chosen start and any physical home indicator out
   of the controller. Set a start and call `rotary_reset(&state)` with a
   `rotary_state state`. Use a fresh reset for each start.
3. For four ticks, sample the settled detector once and call
   `rotary_step(&state, bit, &move)` with an `int move`. Only a
   `ROTARY_TICK` permits execution. Move exactly one detent in the indicated
   direction, or hold for a full tick on zero. Wait for settling before
   the next reading. Stop on a fault or after command four, even if home
   was visited earlier. Further calls report `ROTARY_DONE` after completion.
4. Test all eight starts in shuffled order. Log the start, four readings,
   four commands, five measured positions, and any fault. Compare with
   the printed traces. Report the number of complete matches and final
   home positions separately, counting faults as failures. Repeat the
   sweep to characterize mechanical variability.

## Limits

The model assumes exact steps, reliable readings and common tick lengths.
It allows moving away from home after startup. An invalid value or an
unreachable observation prefix latches `ROTARY_FAULT` until reset. This
does **not** guarantee fault detection. From start 5, flipping the last
reading changes `0000` to the valid word `0001`. The controller finishes
at 7 without raising a fault. Completion counts commands issued. Only
the independent reference verifies the final position.

## Allowing one flipped reading

Run `python -B -S paper/rotary/bench/one_error.py` for a separate simulation.
It allows one incorrect bit anywhere, including the first reading, or none.
All moves remain exact. At each tick it tracks two sets of possible positions,
one with the error still available and one with it already spent. A hold
costs a tick and permits another reading.

All 256 layouts fail at six ticks. Exactly 12 layouts win at seven ticks,
each with four marks. The minimum is eight ticks for marks 1, 3, 4 and
seven for 0, 1, 2, 3. The script replays all starts with each possible
flip time and no flip, giving 72 and 64 runs, respectively.
Add `--json` to list all optimal layouts and both example policies keyed by the received bit
prefix, including the current reading. The C header remains the original
four-tick controller for ideal sensing.
