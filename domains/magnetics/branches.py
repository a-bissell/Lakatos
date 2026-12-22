"""Multiple Slater–Pauling offsets on an already inspected DFT archive.

The envelope uses observed moments to select offsets. Predictive tests in
branch_transfer.py must never use that assignment as a test-time input.
"""
from collections import Counter, defaultdict
from itertools import combinations, product

from .records import UNIT
from .pilot import BAND

ANCHOR = 24
EVEN = tuple(range(0, 49, 2))


def offsets(nv, moment, band=BAND):
    """All integer offsets, including both possible signs of the spin moment."""
    if not 0 <= band < UNIT // 2 or moment < 0:
        raise ValueError("expected a magnitude and a band below half a unit")
    nearest = (moment + UNIT // 2) // UNIT
    if abs(moment - nearest * UNIT) > band:
        return ()
    return (nv - nearest, nv + nearest) if nearest else (nv,)


def compatible(row, band=BAND):
    return offsets(row.nv, row.moment, band)


def masks(rows, band=BAND):
    """One bit per sample. A hit on multiple offsets must count just once."""
    result = {c: 0 for c in EVEN}
    for i, row in enumerate(rows):
        for c in compatible(row, band):
            if c % 2 == 0:
                if c not in result:
                    raise ValueError("widen the even-offset search range")
                result[c] |= 1 << i
    return result


def frontier(rows, band=BAND, anchor=None, limit=3):
    """Exact best unions, including ties, with optional compulsory anchor."""
    table = masks(rows, band)
    fixed = () if anchor is None else (anchor,)
    active = [c for c in EVEN if table[c] and c not in fixed]
    ceiling = 0
    for mask in table.values():
        ceiling |= mask
    answers = []
    for size in range(1, limit + 1):
        best, winners = -1, []
        for extra in combinations(active, size - len(fixed)):
            selected = fixed + extra
            union = 0
            for c in selected:
                union |= table[c]
            hits = union.bit_count()
            if hits > best:
                best, winners = hits, [selected]
            elif hits == best:
                winners.append(selected)
        if best < 0:
            break
        answers.append(dict(size=size, hits=best, winners=winners))
        if best == ceiling.bit_count():
            break
    return dict(rows=len(rows), ceiling=ceiling.bit_count(), best=answers)


def edges_for(rows, band=BAND):
    """Represent the residual even-offset problem as a graph with parallel edges."""
    edges = []
    for row in rows:
        pair = compatible(row, band)
        if row.moment <= band or not pair or ANCHOR in pair or pair[0] % 2:
            continue
        edges.append(dict(formula=row.formula, nv=row.nv,
                          mu=row.moment / UNIT, offsets=pair))
    return edges


def cover_certificate(edges):
    """Enumerate all minimum additional covers and seek a matching lower bound."""
    pairs = sorted({tuple(e["offsets"]) for e in edges})
    vertices = sorted({v for p in pairs for v in p})
    for k in range(len(vertices) + 1):
        covers = [subset for subset in combinations(vertices, k)
                  if all(not set(subset).isdisjoint(p) for p in pairs)]
        if covers:
            # A matching of this size certifies the minimum without relying
            # on the search. Non-bipartite graphs need not admit one.
            matching = next((batch for batch in combinations(pairs, k)
                             if len({v for p in batch for v in p}) == 2*k), None)
            return dict(extra=k, covers=covers, disjoint=matching)


def split(rows, band=BAND):
    parts = Counter()
    for r in rows:
        options = compatible(r, band)
        if ANCHOR in options:
            key = "anchor"
        elif not options:
            key = "no_integer"
        elif options[0] % 2:
            key = "odd_only"
        else:
            key = "even_rescue"
        parts[key] += 1
    return dict(total=len(rows), **{k: parts[k] for k in
                ("anchor", "even_rescue", "odd_only", "no_integer")})


def _assignments(group):
    """Enumerate each allowed assignment of the multiset once."""
    steps = Counter(e["nv"] - e["offsets"][0] for e in group)

    def visit(i, hits):
        if i == len(group):
            yield hits
            return
        n = group[i]["nv"]
        for m in steps:
            if steps[m] and abs(n - ANCHOR) != m:
                steps[m] -= 1
                yield from visit(i+1, hits + (n-m, n+m))
                steps[m] += 1

    yield from visit(0, ())


def residual_control(edges):
    """Exact, conditional on these 13 positions, parity and missing the anchor.

    Enumerate rounded magnitudes within Nv parity. Compare maximum support
    over all offsets. This breaks chemical structure and is descriptive.
    """
    if not edges or len(edges) > 13:
        raise ValueError("exact control is scoped to the small residual graph")
    groups = [[e for e in edges if e["nv"] % 2 == p] for p in (0, 1)]
    observed = max(Counter(c for e in edges for c in e["offsets"]).values())
    valid = [list(_assignments(group)) for group in groups]
    histogram = Counter(max(Counter(a + b).values()) for a, b in product(*valid))
    return dict(assignments=sum(histogram.values()), observed=observed,
                per_parity=[len(x) for x in valid],
                as_large=sum(n for k, n in histogram.items() if k >= observed),
                histogram={str(k): v for k, v in sorted(histogram.items())})


def representation_limit(rows, sitewise=False, band=BAND):
    """Sharp in-sample cap for one prediction per distinct input signature.

    Any real prediction covers an interval of total width 2*band. Slide
    its left edge to the smallest covered moment without losing a hit.
    For an even-offset rule the best choice can be counted directly.
    """
    groups = defaultdict(list)
    for r in rows:
        groups[r.features if sitewise else (r.nv,)].append(r)
    real = even = 0
    for cluster in groups.values():
        values = [r.moment for r in cluster]
        real += max(sum(lo <= m <= lo + 2*band for m in values) for lo in set(values))
        choices = Counter(c for r in cluster for c in compatible(r, band) if c % 2 == 0)
        even += max(choices.values(), default=0)
    return dict(signatures=len(groups), any_value=real, any_even_branch=even,
                unavoidable_misses=len(rows) - real)


def profile(rows):
    resolved = [r for r in rows if r.moment > BAND]
    return dict(all_rows=frontier(rows), above_band=frontier(resolved),
                by_nv=representation_limit(rows), by_sites=representation_limit(rows, True))


def primary(rows):
    resolved = [r for r in rows if r.moment > BAND]
    edges = edges_for(rows)
    counts = {}
    for c in EVEN:
        if c == ANCHOR:
            continue
        gains = [r for r in rows if c in compatible(r) and ANCHOR not in compatible(r)]
        if gains:
            counts[str(c)] = dict(total=len(gains), above_band=sum(r.moment > BAND for r in gains))
    return dict(all_rows=split(rows), above_band=split(resolved), gains=counts,
                anchored=frontier(rows, anchor=ANCHOR),
                anchored_above_band=frontier(resolved, anchor=ANCHOR, limit=4),
                edges=edges, certificate=cover_certificate(edges),
                control=residual_control(edges),
                sensitivity=[dict(band=b/UNIT, split=split([r for r in rows if r.moment > b], b))
                             for b in (500, 1000, BAND, 2000, 2500)])
