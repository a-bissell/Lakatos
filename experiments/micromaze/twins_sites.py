"""Test whether four extrema retain the optimum of an installed detector set."""
from itertools import combinations

from .twins import Comb


def extrema(c, sites):
    """Keep the last approach site and first nearby overshoot site per turn."""
    chosen = set()
    for p in c.rail.turns:
        up = [x for x in sites if p-c.k*2 <= x <= p]
        down = [x for x in sites if p < x < p+c.k]
        if up:
            chosen.add(max(up))
        if down:
            chosen.add(min(down))
    return tuple(sorted(chosen))


def upstream(c, sites):
    """Optimal time for a layout without any nearby downstream sites."""
    n = 0
    for p in c.rail.turns:
        if any(p < x < p+c.k for x in sites):
            raise ValueError("outside the upstream case")
        last = max((x for x in sites if x <= p), default=-1)
        n = max(n, sum(p-r > last for r in c.arrivals))
    return c.full + min(c.k-2, max(0, n-1))


def controller(maze, sites):
    cells = [maze.w*(len(maze.rows)-1)+x for x in sites]
    return maze.controller("binary" if cells else "blind", cells)


def obstruction():
    c = Comb(5, 15)
    maze = c.maze()
    sites = (5, 16, 20, 31)
    values = []
    for size in range(len(sites)+1):
        for selected in combinations(sites, size):
            result = controller(maze, selected).solve(c.k-2, replay=True)
            if result.horizon != (14 if size == 4 else 15):
                raise AssertionError((selected, result.horizon))
            values.append(dict(sites=list(selected), time=result.horizon))
    return values


def envelopes(k, g, h=1):
    """The extrema map respects union. Track every class and its cardinality."""
    c = Comb(k, g, h)
    maze = c.maze()
    cells = tuple(x-h*maze.w for x in maze.cells)
    groups = {(): 1}
    for x in cells:
        for small, count in list(groups.items()):
            key = extrema(c, small+(x,))
            groups[key] = groups.get(key, 0)+count
    if sum(groups.values()) != 2**len(cells):
        raise AssertionError("incomplete partition")
    upstream_sets = checks = 0
    for small, count in groups.items():
        large = tuple(x for x in cells if extrema(c, small+(x,)) == small)
        if extrema(c, large) != small or count != 2**(len(large)-len(small)):
            raise AssertionError((small, large, count))
        time = controller(maze, small).solve(k-2, replay=False).horizon
        if time > c.full and count > 1:
            checks += 1
            if controller(maze, large).possible(time-1):
                raise AssertionError(("four-site conjecture", c, small, large, time))
        if not any(p < x < p+k for p in c.rail.turns for x in large):
            if time != upstream(c, small) or time != upstream(c, large):
                raise AssertionError(("upstream", c, small, large))
            upstream_sets += count
    return dict(k=k, g=g, h=h, cells=len(cells), classes=len(groups),
                comparisons=checks, subsets=2**len(cells), upstream=upstream_sets)


def compression():
    rows = [envelopes(k, g) for k in range(2, 6) for g in (k, k+3, 3*k)]
    return dict(boards=rows, counts={key: sum(row[key] for row in rows)
                for key in ("classes", "comparisons", "subsets", "upstream")},
                witness=obstruction())
