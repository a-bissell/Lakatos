# Phase 4 — How much of Lakatos transfers to graphs?

The graph adapter ran without changes to any of the 13 Python files in
`lakatos/` present at the start of Phase 4. The shared code for fitting,
scheduling, refutation, oracle policy, repair and experiment selection
worked with graph inputs. The adapter supplies the objects, measurements,
candidate questions and definitions of valid moves.

Run `python -m domains.graphs` from the repository root. Compare the
[graph ledger](graphs.txt) and [combined regression run](graphs-full.txt).
An isolated copy containing only `lakatos/*.py`, `domains/__init__.py`
and `domains/graphs/*.py` reproduced the ledger line for line with
`python -S -W error::RuntimeWarning -m domains.graphs`. This excludes
the card modules and third-party packages. The adapter lives in the
checkout, outside the installable core package.

## Domain contract

| Framework requirement | Graph implementation |
| --- | --- |
| Deterministic decider | [space.py](../domains/graphs/space.py) enumerates bit masks over unordered pairs of distinct labeled vertices. It returns the first failure, witness and case count, or exhaustive success. |
| Candidate source | [discovery.py](../domains/graphs/discovery.py) asks which counts fit vertex and edge totals, and which of nine measurements survive a legal switch. |
| Known-result recognition | [known.py](../domains/graphs/known.py) checks the fitted coefficient vector and tests whether a quantity is determined by the labeled degree vector on the bounded domain. |
| Parameter signature | Vertex count advances by one. Counts cover 0–6 vertices. Switches cover 4–6. Costs are the exact numbers of graphs or directed switches at each size. |

All graphs are undirected, simple and labeled. The graph with zero
vertices has zero components and is treated as disconnected. A wedge
is an unordered pair of distinct edges sharing a center, including
wedges that belong to triangles.

## Blind count fit

The shared exact rational fitter tried a constant, vertex count, edge
count, and their three quadratic terms. The graph adapter measured degree
sum by counting neighbors at each vertex. The known-result module was
loaded only after the blind search. All 12 graphs on zero through three
vertices gave the coefficient vector (0, 0, 2, 0, 0, 0).

**Sum of vertex degrees = 2 × number of edges.** Each edge has two
endpoints, which explains the recovered factor. The scheduler tested
larger graphs through six vertices. In a separate run with only zero
and one vertex for training, the initial zero model failed on the
two-vertex edge. The engine added the failing size and refit once.
The experiment selector independently chose that same smallest graph
to distinguish the two fitted models.

Triangle and wedge counts were refused after escalation. A four-vertex
path and a triangle plus an isolated vertex both have three edges,
but their triangle counts differ (0 and 1) and their wedge counts
differ (2 and 3). No function of vertex and edge counts can separate them.

## Invariants under a two-edge switch

Remove two disjoint edges. Replace them with a different perfect matching
on the same four vertices, requiring both new edges to have been absent.
All other edges stay fixed. There are three choices of removed matching,
two alternatives and four constrained edge bits per four-vertex set.

| Vertices | Labeled graphs | Directed switches |
| ---: | ---: | ---: |
| 0–3 | 12 | 0 |
| 4 | 64 | 24 |
| 5 | 1,024 | 1,920 |
| 6 | 32,768 | 184,320 |
| **Total** | **33,868** | **186,264** |

All nine quantities passed on four vertices. Six survived every switch
through six vertices. Each affected vertex loses and gains one incident
edge, preserving the labeled degrees. Edge count, degree sum, sorted
degrees, isolate count and wedge count also follow from those degrees.
The oracle suppressed all six on a separate recognition pass.

**Five vertices suffice to break the other three claims.** Start with
edge 01 and a separate triangle on 2, 3, 4. Replace 01 and 23 with
02 and 13. The result is the path 0–2–4–3–1. Triangle count drops
from one to zero, component count drops from two to one, and the
graph becomes connected. The ledger records the first witnesses the
engine found for each quantity.

The [independent checks](../domains/graphs/__main__.py) recomputed
measurements via edge incidence, three-vertex subsets and transitive
closure. They checked switch legality, uniqueness, inverse moves and
cardinality. The 1,185,494 discovery cases reported by the engine
include repeat evaluations, training and repair, not unique objects.

## Transfer beyond the basic loop

[experiments.py](../domains/graphs/experiments.py) removes 01 and 23
and allows any two of the four cross edges to replace them. By relabeling,
this covers any pair of disjoint removed edges. The initial vocabulary
contained all six options together or one at a time. The shared repair
loop detected a vocabulary miss and asked the adapter for larger subsets.
It recovered exactly {02, 13} and {03, 12}. Exhaustive checks on five
and six vertices confirmed that each excluded option changes a degree.

The sampled switch control received ROBUST_SAMPLED. A partial identity
match produced ABSTAIN. One cosmetic card dependency remains in the
generic oracle's partial-match explanation, which mentions card sampling.
The graph ledger checks the verdict independently of that wording.

These are known relationships with bounded computational checks.
ROBUST_CONJECTURE is the strongest discovery verdict earned here.
The proof kernel and the permutation-specific synthesis modules were
not exercised in the graph experiment. The graph vocabulary is finite,
and exhaustive labeled graph enumeration grows as 2 raised to the
number of possible edges. Performance beyond six vertices remains open.
