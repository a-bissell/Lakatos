"""A six-cell T where all three pairs tie separately but the triple loses.

From the repository root run python -B -S -m experiments.micromaze.pairwise.
Path enumeration uses audit.step and never consults the planner. We compare
the resulting prediction for each fixed set of occupancy sensors against
the planner's independent search over possible joint positions.
"""
from itertools import combinations, product
import json

from domains.micromaze import Maze
from .audit import step


ROWS = (".....", "##.##")
GOAL = (2, 7)
STARTS = {"x": (2, 0), "y": (2, 4), "z": (7, 4)}
SENSOR = 1


def _require(ok, message):
    if not ok:
        raise AssertionError(message)


def _path(start, word):
    """Include the starting state and the reading just before stopping."""
    states = [start]
    for pulse in word:
        states.append(step(ROWS, states[-1], pulse))
    return states


def _shortest(start):
    # Exhaust every word through the first successful length. A five-pulse
    # witness is part of this particular conjecture and is checked here.
    for n in range(6):
        winners = ["".join(w) for w in product("UDLR", repeat=n)
                   if _path(start, w)[-1] == GOAL]
        if winners:
            return sorted(winners)
    raise AssertionError("Missing five-pulse witness")


def first_difference(s, u, t, v):
    """Cells distinguishing the histories by their first differing command.

    Commands include X for stop. Return None if both words are identical,
    and an empty cell list if even all occupancy bits cannot tell the
    histories apart in time. The indexing is zero-based.
    """
    support = set()
    for i, (a, b) in enumerate(zip(u + "X", v + "X")):
        support.update(set(s) ^ set(t))
        if a != b:
            return {"tick": i, "cells": sorted(support)}
        if a == "X":
            return None
        s, t = step(ROWS, s, a), step(ROWS, t, b)
    raise AssertionError("Missing stop")


def _edges(words):
    result = {}
    for a, b in combinations(words, 2):
        edge = first_difference(STARTS[a], words[a], STARTS[b], words[b])
        if edge is not None:
            result[a+b] = edge
    return result


def _hits(sites, edges):
    return all(sites.intersection(e["cells"]) for e in edges.values())


def _witness(words):
    """Replay one policy at cell 1, including nonanticipation at stop."""
    decisions, readings = {}, {}
    for name, word in words.items():
        states = _path(STARTS[name], word)
        _require(states[-1] == GOAL, (name, word, states[-1]))
        bits = "".join("1" if SENSOR in s else "0" for s in states)
        readings[name] = bits
        for i, action in enumerate(word + "X"):
            prefix = bits[:i+1]
            _require(decisions.setdefault(prefix, action) == action, (words, prefix))
    _require(_hits({SENSOR}, _edges(words)), words)
    return {"words": words, "readings": readings}


def report():
    shortest = {name: _shortest(s) for name, s in STARTS.items()}
    _require(shortest == {"x": ["LRRDL", "RRDLL"], "y": ["LLDRR", "RLLDR"],
                          "z": ["LULDR"]}, shortest)
    choices = []
    for paths in product(*shortest.values()):
        words = dict(zip(STARTS, paths))
        choices.append({"words": words, "edges": _edges(words)})

    pairs = {}
    for words in ({"x": "RRDLL", "y": "RLLDR"},
                  {"x": "LRRDL", "z": "LULDR"},
                  {"y": "LLDRR", "z": "LULDR"}):
        _require(all(word in shortest[n] for n, word in words.items()), words)
        pair = Maze(ROWS, GOAL, [STARTS[n] for n in words])
        _require(pair.controller("binary", [SENSOR]).possible(5, strict=True), words)
        pairs["".join(words)] = _witness(words)

    maze = Maze(ROWS, GOAL, STARTS.values())
    _require(maze.full == 5, maze.full)
    winning, checked = [], 0
    for size in range(len(maze.cells) + 1):
        for spots in combinations(maze.cells, size):
            sites = set(spots)
            predicted = any(_hits(sites, c["edges"]) for c in choices)
            # Equivalent closed form after simplifying the four choices.
            formula = bool((sites & {0, 3, 4} and sites & {1, 2, 7}) or
                           (1 in sites and sites & {2, 7}))
            control = maze.controller("binary" if spots else "blind", spots)
            _require(predicted == formula == control.possible(5)
                     == control.possible(5, strict=True), spots)
            checked += 1
            if predicted:
                winning.append(list(spots))

    best = maze.controller("binary", [SENSOR]).solve(extra=1)
    _require(best is not None and best.horizon == 6, "Expected one pulse of delay")
    triple = _witness({"x": "URRDLL", "y": "URLLDR", "z": "URLLDR"})
    _require(checked == 64 and len(winning) == 52, "Unexpected placement count")
    return dict(rows=list(ROWS), goal=list(GOAL), sensor=SENSOR,
                starts={n: list(s) for n, s in STARTS.items()},
                full=maze.full, limited=best.horizon, shortest=shortest,
                pairs=pairs, triple=triple, choices=choices,
                checked=checked, winning=len(winning), minimum=len(winning[0]),
                winning_pairs=[p for p in winning if len(p) == 2])


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
