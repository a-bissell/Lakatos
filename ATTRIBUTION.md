# Attribution records

Each column is one record. Revision identifies the replay snapshot.
Unknown marks an undocumented origin. Replay cannot establish historical priority.

| Field | Clique fit | Two-cut certificate | Hidden starts |
|---|---|---|---|
| Question | Maximum absolute k-clique change | Bound gain on regular exteriors | How large can the report-only depth penalty grow? |
| Primitives | Legal two-edge switches and clique counts | Deleted and added terminal pairs | Three-pile deals, reports and common gather orders |
| Representation | Table indexed by order and clique size | 16 masks, reserve flags and bit colors | Ordered pairs, beliefs and reverse trit states |
| Search strategy | Sparse recurrences and expression enumeration on 11 observations | Increasing width, rational breakpoints and palette backtracking | Reverse reachability and closure by subset witnesses |
| Fitted parameters | Binomial offsets 4 and 2 | Width 2, charge 1/2 and 16 colors | None. The cover supplies finite transition witnesses |
| Supplied theorem | No target formula in fit | No target table. Certificate language supplied | Family and depth statements supplied to proof checker |
| Evidence | [Training and holdout](experiments/clique-discovery.md) | [Search](domains/graphs/cut_search.py) and 210 unordered pairs | [Cover](experiments/information-cover.json) and [audit](experiments/information-audit.md) |
| Proof method | [Separate certificate](PROOF_clique.md) | [Local inequalities](paper/Switch.lean) and degree cancellation in the manuscript | [Lean induction and kernel reduction](formal/README.md) |
| Author knowledge | Earlier bound known to designer per training report | Prior palette knowledge unknown | Origin of the family guess unknown |
| Revision | d8501d68dffea2f345a1caf40c62663e43cdf531 | d8501d68dffea2f345a1caf40c62663e43cdf531 | d8501d68dffea2f345a1caf40c62663e43cdf531 |
| Reproduction command | `python clique_discovery.py` | `python -S -m domains.graphs.cut_search` | `python information_certificate.py` |
