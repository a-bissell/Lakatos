"""Fast regression checks for the analytic T-junction profile and path criterion."""
import unittest
from itertools import product

from experiments.micromaze.junction import compare, junction, penalty, verify
from experiments.micromaze.pairwise import report, first_difference
from experiments.micromaze.theory import refutation


class JunctionTests(unittest.TestCase):
    def test_all_single_sites(self):
        for k,h in product(range(2,6), (1,2)):
            record = verify(k,h)
            self.assertEqual(record["blind"] - record["full"], k-1)
            self.assertEqual(record["every_start"], list(range(2*k-2,3*k+1)))

    def test_paired_sensor_savings(self):
        m = junction(4,1)
        self.assertEqual(compare(m,4,1,[4]), (10,False))
        self.assertEqual(compare(m,4,1,[13]), (10,False))
        self.assertEqual(compare(m,4,1,[4,13]), (9,False))
        self.assertEqual(compare(m,4,1,[9]), (9,True))
        self.assertEqual(refutation()["disposition"],"REFUTED")

    def test_sharp_pair_gain(self):
        for k in range(2,36):
            improvement = max(min(penalty(k,[a]),penalty(k,[b])) - penalty(k,[a,b])
                              for a in range(k,2*k) for b in range(3*k+1,4*k+1))
            self.assertEqual(improvement,(k-1)//3 - (1 if (k-1)%6 == 0 else 0))

    def test_joint_compatibility(self):
        data = report()
        self.assertEqual((data["full"], data["limited"]), (5,6))
        self.assertEqual((data["checked"],data["winning"],data["minimum"]), (64,52,2))
        self.assertEqual(len(data["winning_pairs"]),11)
        # A stop and a move are different decisions even at the same time.
        self.assertEqual(first_difference((2,0),"",(2,4),"R"), {"tick":0,"cells":[0,4]})
        self.assertIsNone(first_difference((2,0),"R",(2,4),"R"))


if __name__ == "__main__":
    unittest.main()
