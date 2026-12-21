# The exact cost of hidden starts in three-pile shuffles

Run these commands from this directory with Python 3.9 or later and
assertions enabled. Only the standard library is needed.

    python -I -B verify_all.py
    python -I -B verify_all.py --exhaustive

The first command checks all 13 layer sizes, equality of the full sets
at depths 11 and 13, the diagram path and three 78-card examples.
The second repeats those checks and runs two additional calculations.

* referee_v3.py checks the forward curves and counts 1,638 eligible
  ordered pairs among 6,006. Gaps 1, 2 and 3 occur 168, 750 and 720 times.
* referee_check.py explores the unpruned closure. Expect 1,949,211 nodes
  and zero new nodes at termination. Allow several hundred MB of memory.

The timeout defaults to 1,200 seconds per subprocess. Use --timeout SECONDS
to adjust it. A nonzero exit indicates failure or a blocked run.

## Build the preprint

Run the following command three times with pdfLaTeX and the packages
listed in the preamble. Keep check.py and examples.py beside the source.
The appendices include those files directly.

    pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode hidden-starts.tex

## Scope

The runner checks Python computations only. Reproducing the formal claims
requires the separate Lean 4.37.1 proof work, including Count.lean and
Audit.lean. The base revision lacks Count.lean. Confirm the combined theorem
and its axiom dependencies against the matching proof revision before release.
