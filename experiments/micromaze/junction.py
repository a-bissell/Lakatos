"""Exact sensor-cost profile for the T-junction family in the manuscript.

Geometric coordinates use y=0 for the rail, positive y up the stem.
The planner uses zero-based row-major indices from the top left.
"""
from itertools import product
from domains.micromaze.solver import Maze
from .audit import step


def junction(k, h):
    if type(k) is not int or type(h) is not int or k < 2 or h < 1:
        raise ValueError("expected integer k >= 2 and h >= 1")
    w = 5*k+1
    base = h*w
    return Maze(("#"*(3*k)+"."+"#"*(2*k),)*h+("."*w,),
                (3*k, base+5*k),
                product(range(base+k, base+2*k), range(base+4*k, base+5*k)))


def parameters(k, sites):
    """Return first residual x, identified prefix size, remaining count and distance.

    A negative site -v is the stem cell at height v. Downstream distances
    are capped at k since greater distances cannot improve on a blind scan.
    """
    left = max((s for s in sites if k <= s <= 3*k), default=k-1)
    a = min(2*k, left+1)
    d = min([k]+[s-3*k for s in sites if s > 3*k])
    return a, a-k, 2*k-a, d


def penalty(k, sites):
    _, b, n, d = parameters(k, sites)
    return max(0, min(n-1, 2*d-1) - b)


def optimal_each(k, sites):
    return any(2*k-2 <= s <= 3*k for s in sites)


def sensor_index(k, h, s):
    w = 5*k+1
    if type(s) is not int or not -h <= s <= 5*k:
        raise ValueError("site outside maze")
    return (h+s)*w+3*k if s < 0 else h*w+s


def plan(k, h, sites):
    """A default command string and a suffix per first active selected sensor.

    Only the chosen upstream site and possibly one downstream site are
    consulted. The remaining readings can be discarded.
    """
    a, _, n, d = parameters(k, sites)
    suffix = {}
    if a > k:
        u = max(s for s in sites if k <= s <= 3*k)
        suffix[sensor_index(k, h, u)] = "R"*(3*k-u)+"U"*h
    if n == 0:
        return "R"*(2*k), suffix
    if 2*d < n:
        count = 2*d
        suffix[sensor_index(k, h, 3*k+d)] = "L"*d+"U"*h+"R"*d
    else:
        count = n
    default = "R"*(3*k-a-count+1)+"U"+"RU"*(count-1)+"U"*(h-1)
    return default, suffix


def replay(m, k, h, sites):
    """Play the explicit construction using independently implemented motion."""
    default, suffix = plan(k, h, sites)
    durations = []
    for start in m.starts:
        state = start
        t = 0
        for tick in range(len(default)+1):
            trigger = next((site for site in suffix if site in state), None)
            if trigger is not None:
                for action in suffix[trigger]:
                    state = step(m.rows, state, action)
                    t += 1
                break
            if tick == len(default):
                break
            state = step(m.rows, state, default[tick])
            t += 1
        if state != m.goals:
            raise AssertionError(("wrong endpoint", k, h, sites, start, state))
        durations.append(t)
    return durations


def compare(m, k, h, sites):
    indices = [sensor_index(k, h, s) for s in sites]
    c = m.controller("binary" if sites else "blind", indices)
    # Independent search from F through the blind bound, no formula pruning.
    answer = c.solve(extra=k-1, replay=False)
    durations = replay(m, k, h, sites)
    expected = [m.dist[i] for i in m.initial]
    if not answer or not (answer.horizon == 2*k+h+penalty(k, sites) == max(durations)):
        raise AssertionError(("cost", k, h, sites, answer, durations))
    if not (answer.pointwise == optimal_each(k, sites) == (durations == expected)):
        raise AssertionError(("individual equality", k, h, sites))
    return answer.horizon, answer.pointwise


def verify(k, h):
    m = junction(k, h)
    expected = [3*k-x+h for x in range(k, 2*k) for _ in range(k)]
    if [m.dist[i] for i in m.initial] != expected:
        raise AssertionError(("full distances", k, h))
    blind, _ = compare(m, k, h, ())
    costs, exact = [], []
    for s in range(-h, 5*k+1):
        value, strict = compare(m, k, h, (s,))
        costs.append(value)
        if strict:
            exact.append(s)
    return dict(k=k, h=h, starts=k*k, full=m.full, blind=blind,
                sites=list(range(-h, 5*k+1)), limited=costs, every_start=exact)


if __name__ == "__main__":
    import json
    print(json.dumps(verify(6, 2), indent=2))
