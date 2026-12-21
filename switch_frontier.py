"""Independent enumeration and larger witnesses for the switch frontier claims."""
from fractions import Fraction
from itertools import combinations, permutations, product
from random import Random

from domains.graphs.switch_frontier import budget_cut, conditioned, witness, worst_gap
from domains.graphs.cut_search import synthesize, verify


def hosts(m):
    """One labeled representative per isomorphism class, no graph packages."""
    pairs = list(combinations(range(m), 2))
    remaining = set(range(1 << len(pairs)))
    bits = {e: 1 << i for i, e in enumerate(pairs)}
    while remaining:
        graph = remaining.pop()
        edges = {e for e in pairs if graph & bits[e]}
        for p in permutations(range(m)):
            remaining.discard(sum(bits[tuple(sorted((p[u], p[v])))] for u, v in edges))
        yield graph, edges


def direct(labels, edges, optional=()):
    """Count from scratch on the full before/after graphs."""
    n = len(labels)+4
    fixed = {(u+4, v+4) for u, v in edges} | set(optional)
    fixed.update((i, v+4) for v, mask in enumerate(labels) for i in range(4) if mask >> i & 1)
    old = fixed | {(0, 1), (2, 3)}
    new = fixed | {(0, 2), (1, 3)}
    delta = []
    for k in range(3, n+1):
        value = 0
        for vertices in combinations(range(n), k):
            pairs = set(combinations(vertices, 2))
            value += int(pairs <= new) - int(pairs <= old)
        delta.append(value)
    return delta


def contribution(mask):
    return int(mask in (5, 10)) - int(mask in (3, 12))


def signatures(m):
    # Merge only masks with identical single and pair responses against ALL
    # 16 labels. Retain the whole signed edge vector, even negative entries.
    reps = {}
    for x in range(16):
        reps[tuple(contribution(x & y) for y in range(16))] = x
    result = {t: set() for t in range(-m, m+1)}
    pairs = list(combinations(range(m), 2))
    for labels in product(reps.values(), repeat=m):
        tri = sum(map(contribution, labels))
        pos = neg = 0
        for i, (u, v) in enumerate(pairs):
            value = contribution(labels[u] & labels[v])
            if value > 0:
                pos |= 1 << i
            if value < 0:
                neg |= 1 << i
        result[tri].add((pos, neg))
    return result


def exhaust(m):
    scores = signatures(m)
    count = regular = 0
    record = {t: -1 for t in range(-m, m+1)}
    gaps = [0]*(m+1)
    for graph, edges in hosts(m):
        count += 1
        degrees = [sum(v in pair for pair in edges) for v in range(m)]
        uniform = len(set(degrees)) <= 1
        regular += uniform
        for t, vectors in scores.items():
            responses = {(pos & graph).bit_count() - (neg & graph).bit_count()
                         for pos, neg in vectors}
            actual = max(responses)
            record[t] = max(record[t], actual)
            magnitude = max(map(abs, responses))
            cap = budget_cut(m, edges, abs(t))[0]
            assert magnitude <= cap + worst_gap(m, abs(t))[0]
            if uniform:
                assert magnitude == cap
            if t < 0:
                continue
            cut, labels = budget_cut(m, edges, t)
            assert direct(labels, edges)[:2] == [t, cut]
            assert actual >= cut
            gaps[t] = max(gaps[t], actual-cut)
            if uniform:
                assert actual == cut
                if max(degrees, default=0) <= 3:
                    assert actual == min(len(edges), budget_cut(m, edges, 0)[0]+t)
    assert all(v == conditioned(m, t, 2) for t, v in record.items())
    assert gaps == [worst_gap(m, t)[0] for t in range(m+1)]
    print('m', m, 'hosts', count, 'regular', regular, 'largest excess by budget', gaps)
    return count, regular


def check_cuts():
    assert synthesize(1) is None
    width, charge, palette = synthesize()
    cases = verify(width, charge, palette)
    print('Cuts', width, 'degree correction', charge, 'palette', palette, 'pair types', cases)
    assert cases == 210
    for trial in ((width, 0, palette), (width, charge, [0]*16)):
        try:
            verify(*trial)
        except ValueError:
            continue
        raise AssertionError('invalid certificate accepted')


def check_gap():
    # Fit the sequence from the finite extremal optimization, then test
    # unseen sizes. The rounding argument in the report supplies the proof.
    training = [worst_gap(s, 0)[0] for s in range(18)]
    candidates = [(a, b) for a in range(-5, 6) for b in range(1, 65)
                  if all(round(Fraction((s+a)**2, b)) == v for s, v in enumerate(training))]
    print('Rounded shifted squares fitting s=0..17', candidates)
    assert candidates == [(-1, 12)]
    for s in range(18, 1001):
        assert worst_gap(s, 0)[0] == round(Fraction((s-1)**2, 12))
    for m in range(10):
        for t in range(m+1):
            gap, p = worst_gap(m, t)
            # p negative isolates. A clique of t+p gains joined to a
            # balanced complete bipartite graph on the remaining vertices.
            z = m-t-2*p
            labels = [3]*p + [5]*(t+p) + [7]*(z//2) + [13]*(z-z//2)
            edges = {(u, v) for u, v in combinations(range(p, m), 2)
                     if labels[u] == 5 or labels[u] != labels[v]}
            assert direct(labels, edges)[:2] == [t, len(edges)]
            assert len(edges)-budget_cut(m, edges, t)[0] == gap
    print('Rounded gap held out through s=1000 and witnesses through m=9 PASS')


def check_large():
    rng = Random(23122026)
    cases = 0
    for m in range(9):
        for t in range(-m, m+1):
            labels, edges = witness(m, t)
            for trial in range(3):
                optional = [e for e in ((0, 3), (1, 2)) if rng.randrange(2)]
                delta = direct(labels, edges, optional)
                if trial == 0:
                    assert delta[0] == t
                for r, value in enumerate(delta[1:], 2):
                    cap = conditioned(m, delta[0], r)
                    assert -conditioned(m, -delta[0], r) <= value <= cap
                    if trial == 0:
                        assert value == cap
                cases += 1
                labels = [rng.randrange(16) for i in range(m)]
                edges = {e for e in combinations(range(m), 2) if rng.randrange(2)}
    print('Direct checks including all clique sizes through N=12', cases)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    check_cuts()
    check_gap()
    totals = [exhaust(m) for m in range(7)]
    assert [n for n, _ in totals] == [1, 1, 2, 4, 11, 34, 156]
    check_large()
    print('SWITCH FRONTIER PASS')
