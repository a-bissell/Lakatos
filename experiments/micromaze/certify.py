"""Independent replay and shortest-path checks for the two demonstration mazes.

Only the submitted traces cross the boundary from the planner. All motion,
sensor readings, feasible information histories and distances are recomputed.
"""

from collections import deque
from itertools import permutations, product
from math import inf

from .audit import step


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _graph(rows, goals):
    """Rebuild the joint motion graph and shortest full-vision distances."""
    cells = [i for i, c in enumerate("".join(rows)) if c == "."]
    pairs = list(permutations(cells, 2))
    moves = {a: {s: step(rows, s, a) for s in pairs} for a in "URDL"}
    previous = {s: set() for s in pairs}
    for transitions in moves.values():
        for s, t in transitions.items():
            previous[t].add(s)
    distance = {goals: 0}
    queue = deque([goals])
    while queue:
        current = queue.popleft()
        for parent in previous[current]:
            if parent not in distance:
                distance[parent] = distance[current] + 1
                queue.append(parent)
    return moves, distance


def _blind_word(starts, goals, moves, distance, deadline):
    """Breadth-first search over sets of possible joint positions.

    Discard a set only if already reached sooner or some member would miss
    the deadline even with full vision. The first success is shortest.
    """
    initial = frozenset(starts)
    seen = {initial}
    queue = deque([(initial, "")])
    while queue:
        group, word = queue.popleft()
        if group == {goals}:
            return word
        left = deadline - len(word) - 1
        for action, transitions in moves.items():
            child = frozenset(transitions[s] for s in group)
            if child in seen or any(distance.get(t, inf) > left for t in child):
                continue
            seen.add(child)
            queue.append((child, word + action))
    raise ValueError("No blind policy found by the claimed deadline")


def verify(rows, goals, starts, mode, spot, traces):
    """Validate a one-bit policy, matching each trace by its initial pair.

    Equal reading prefixes must prescribe equal commands, including stop.
    Counting distinct current pairs per prefix also checks every belief size.
    Return the elapsed pulse counts in the supplied start order.
    """
    starts = tuple(map(tuple, starts))
    goals = tuple(goals)
    cells = {i for i, c in enumerate("".join(rows)) if c == "."}
    _require(starts and len(set(starts)) == len(starts), "Invalid start list")
    for pair in starts + (goals,):
        _require(len(pair) == 2 and pair[0] != pair[1]
                 and all(type(x) is int and x in cells for x in pair), "Invalid pair")
    _require(mode in ("binary", "A", "B"), "Expected a one-bit sensor")
    if isinstance(spot, (tuple, list)) and len(spot) == 1:
        spot = spot[0]
    _require(type(spot) is int and spot in cells, "Invalid sensor location")
    times, commands, beliefs, sizes = {}, {}, {}, {}
    for trace in traces:
        states, actions = trace["states"], trace["actions"]
        counts, readings = trace["counts"], trace["readings"]
        _require(isinstance(actions, str) and set(actions) <= set("URDL"),
                 "Invalid command")
        _require(len(states) == len(readings) == len(counts) == len(actions) + 1,
                 "Trace must include exactly one terminal reading")
        start = state = tuple(states[0])
        _require(start in starts and start not in times, "Unexpected or repeated start")
        times[start] = len(actions)
        history = ""
        for t, action in enumerate(actions + "!"):
            _require(tuple(states[t]) == state and all(type(x) is int for x in states[t]),
                     f"Invalid position at {start}, tick {t}")
            hit = spot in state if mode == "binary" else spot == state["AB".index(mode)]
            bit = "1" if hit else "0"
            _require(readings[t] == bit, f"Invalid reading at {start}, tick {t}")
            history += bit
            _require(commands.setdefault(history, action) == action,
                     f"Conflicting decisions for history {history}")
            _require(type(counts[t]) is int and sizes.setdefault(history, counts[t]) == counts[t],
                     f"Conflicting belief sizes for history {history}")
            beliefs.setdefault(history, set()).add(state)
            if action == "!":
                _require(state == goals, f"Stopped off target from {start}")
            else:
                state = step(rows, state, action)
    _require(set(times) == set(starts), "Missing start")
    for history, group in beliefs.items():
        _require(len(group) == sizes[history], f"Wrong belief size for history {history}")
    return [times[start] for start in starts]


def certify(wide_traces, all_traces):
    """Check both claimed minimax equalities and the stronger first result."""
    wide = ("....#.", "...#..", "....#.", "......", "......")
    zones = tuple(product((7, 13, 14, 20), (18, 24, 25, 26)))
    small = ("...##", ".#.#.", "...#.", "##...")
    anywhere = tuple(permutations([i for i, c in enumerate("".join(small)) if c == "."], 2))
    _require(len(zones) == 16 and len(anywhere) == 156, "Unexpected demonstration sizes")
    report = {}
    for key, rows, goals, starts, mode, spot, traces, optimum in (
        ("wide", wide, (5, 0), zones, "binary", 21, wide_traces, 15),
        ("all", small, (1, 0), anywhere, "B", 5, all_traces, 13),
    ):
        times = verify(rows, goals, starts, mode, spot, traces)
        moves, distance = _graph(rows, goals)
        distances = [distance[s] for s in starts]
        _require(max(distances) == max(times) == optimum, f"Wrong minimax value for {key}")
        _require(all(d <= t for d, t in zip(distances, times)), "Inconsistent shortest path")
        result = dict(starts=len(starts), full=max(distances), limited=max(times),
                      pointwise=times == distances, distances=distances, times=times)
        if key == "wide":
            _require(result["pointwise"], "Some zone starts incur a delay")
            word = _blind_word(starts, goals, moves, distance, 19)
            _require(len(word) == 19, "Unexpected blind optimum")
            result.update(blind=len(word), blind_word=word)
        report[key] = result
    return report
