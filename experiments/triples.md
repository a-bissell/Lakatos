# Three-card digit diversity

Can the blind search recover a quantity involving three distinct positions?
Run `python triple_acceptance.py` from the repository root with the
[baseline environment](README.md). The default search remains v2.
Use `invariants.search(triples=True)` for the extension.

Both searches use the same pilot packets (9 cards and 3 piles, 8 cards
and 2 piles), all gather orders, and the same caps of 60 candidates,
30 million cases and 900 seconds. No random sampling is involved.
The extension adds the number of distinct digits per column under each
existing lens, aggregate and applicable transport.

| Blind run | Claims | Constant | Failed | Duplicate | Implied | Kept | Engine cases | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| v2 | 205 | 0 | 201 | 1 | 2 | 1 | 2,518,052 | 9.29 |
| With triples | 240 | 0 | 232 | 2 | 4 | 2 | 4,113,440 | 14.31 |

See the [run log](triples.txt) for witnesses and verdicts. Timings are
single observations. Both power-size claims earned ROBUST_CONJECTURE
on the tested instances. Both unrestricted probes failed at N=9, b=2
in one round. For triples the witness tracks positions 0, 1 and 2
and gathers piles in order 0, 1.

The [expanded regression suite](phase2-full.txt) passed 42/42 checks
in 102 seconds with four workers, including the original blind ledger.

## Why the pattern moves

Write each position in base b, least significant digit first. In each
column, count how many different digits the three positions contain.
For N = b^m the resulting tuple shifts left cyclically once per round.
This follows from [the pair theorem](../PROOF_conservation.md). Each
of the three pairwise equality vectors shifts together. A column with
0, 1 or 3 equal pairs has 3, 2 or 1 distinct digits respectively.
The triple result therefore extends the grammar but adds no independent
law. The [subsequent oracle extension](consequences.md) recognizes this dependency.

The independent check reconstructs the tuple from pair equalities and
computes destinations by arithmetic without calling the simulator.
It exhausts all ordered triples and gather sequences on three configurations
outside the pilot, which may overlap the engine schedule.

| Piles | Cards | Rounds | Cases |
| ---: | ---: | ---: | ---: |
| 2 | 16 | 2 | 13,440 |
| 3 | 27 | 1 | 105,300 |
| 4 | 16 | 1 | 80,640 |
