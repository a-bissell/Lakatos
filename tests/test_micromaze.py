"""Regressions for the two-robot hidden-start experiment."""
from copy import deepcopy
from math import inf
import unittest

from domains.micromaze import Maze
from domains.micromaze.campaign import campaign
from domains.micromaze.cases import examples, geometry
from experiments.micromaze.certify import certify, verify


class MicromazeTests(unittest.TestCase):
    def test_sixteen_shortest_paths(self):
        m = geometry()
        r = m.controller("binary", [21]).solve(0)
        self.assertEqual((m.full, r.horizon, r.pointwise), (15, 15, True))
        self.assertEqual(len(r.traces), 16)
        self.assertEqual({len(t["actions"]) for t in r.traces}, set(range(9, 16)))
        for t in r.traces:
            self.assertEqual(t["counts"][0], 16)
            self.assertEqual([pair.index(21) for pair in t["states"] if 21 in pair], [0, 1])
        blind = m.controller("blind")
        self.assertIsNone(blind.solve(3))
        self.assertEqual(blind.solve(4).horizon, 19)
        self.assertFalse(m.controller("binary", [19]).solve(0).pointwise)
        self.assertEqual(m.controller("binary", [22]).solve().horizon, 16)

    def test_identity_and_independent_certificates(self):
        m = examples()[2][2]
        self.assertEqual(len(m.starts), 156)
        for mode, sites in (("blind", []), ("binary", [5]), ("binary", m.cells)):
            self.assertEqual(m.controller(mode, sites).solve().horizon, inf)
        labelled = m.controller("B", [5]).solve(0)
        self.assertFalse(labelled.pointwise)
        report = certify(geometry().controller("binary", [21]).solve().traces, labelled.traces)
        self.assertEqual(report["all"]["limited"], 13)
        self.assertEqual(report["wide"]["blind"], 19)

    def test_tampering(self):
        m = geometry()
        original = m.controller("binary", [21]).solve().traces
        for key, value in (("counts", [1]*15), ("readings", ["1"]*15),
                           ("actions", "U"*14), ("states", [(7, 18)]*15)):
            bad = deepcopy(original)
            bad[0][key] = value
            with self.assertRaises(ValueError):
                verify(m.rows, m.goals, m.starts, "binary", 21, bad)

    def test_geometry_and_placement_sweep(self):
        r = campaign()
        rows = [x for x in r["geometries"] if x["full"] is not None]
        self.assertEqual(len(rows), 12)
        self.assertEqual(sum(len(x["sensor"]) for x in rows), 332)
        self.assertEqual(sum(x["best"] == x["full"] for x in rows), 11)
        self.assertEqual(sum(bool(x["pointwise"]) for x in rows), 3)
        self.assertEqual(r["geometries"][7]["pointwise"], ["C4", "D4"])
        self.assertEqual(len(r["two_spots"]["winning"]), 49)
        self.assertIn(["B2", "D4"], r["two_spots"]["winning"])
        self.assertEqual([x["disposition"] for x in r["refutations"]], ["REFUTED"]*2)

    def test_stopping_and_invalid_inputs(self):
        m = Maze(["..."], (0, 1), [(0, 1)])
        self.assertEqual(m.controller("blind").solve(0).horizon, 0)
        self.assertEqual(Maze([".."], (1, 0), [(0, 1)]).full, inf)
        for args in [([".#"], (0, 1)), ([".."], (0, 1), []),
                     ([".."], (0, 1), [(0, 0)]), (["..", "."], (0, 1))]:
            with self.assertRaises(ValueError):
                Maze(*args)
        for mode, spots in (("full",[1]), ("binary",[]), ("blind",[2]), ("tagged",[3]),
                            ("binary",[1,1]), ("bad",[])):
            with self.assertRaises(ValueError):
                m.controller(mode, spots)
        with self.assertRaises(ValueError):
            m.controller("blind").solve(-1)


if __name__ == "__main__":
    unittest.main()
