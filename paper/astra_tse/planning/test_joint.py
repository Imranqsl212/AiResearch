"""Audit the planning arithmetic by enumeration and direct binomial sums."""
import csv
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb, fsum
import unittest

from ..future import power
from . import joint


@lru_cache(None)
def conditional(m,p):
    """Use the pilot's integer null cutoff and direct binomial terms, counting only wins."""
    lost = power.cutoff(m,40)
    return fsum(comb(m,i)*(1-p)**i*p**(m-i) for i in range(lost+1))


def independent(n,p,t):
    if t==0:
        return conditional(n,p)
    return fsum(comb(n,m)*t**(n-m)*(1-t)**m*conditional(m,p) for m in range(n+1))


def read(name):
    with (joint.HERE/name).open("r",encoding="ascii",newline="") as f:
        return list(csv.DictReader(f))


class Planning(unittest.TestCase):
    def test_enumerate_all_sign_vectors_including_ties(self):
        # Twenty equiprobable outcomes per project. Twelve favor the table,
        # three favor the program and five are ties. Check both tails.
        n = 9
        mass = (3,5,12)
        up = down = 0
        for signs in product((-1,0,1),repeat=n):
            k = signs.count(1)
            m = n-signs.count(0)
            extremity = min(k,m-k)
            null = sum(comb(m,j) for j in range(extremity+1))
            if 80*null<=2**m:
                weight = 1
                for z in signs:
                    weight *= mass[z+1]
                if 2*k>m:
                    up += weight
                else:
                    down += weight
        estimate = joint.tails(F(4,5),F(1,4),n)[n]
        self.assertEqual(estimate,(F(up,20**n),F(down,20**n)))
        self.assertGreater(estimate[1],0)

    def test_null_cutoffs_and_degenerate_cases(self):
        for m,k in enumerate(joint.cutoffs(400)):
            self.assertEqual(k,power.cutoff(m,40))
        self.assertEqual(joint.cutoffs(7),(-1,)*7+(0,))
        for ties in (F(0),F(1,4),F(1,2),F(1)):
            for a,b in joint.tails(F(1,2),ties):
                self.assertEqual(a,b)
                self.assertLessEqual(a+b,F(1,40))
        self.assertTrue(all(a==b==0 for a,b in joint.tails(F(1),F(1))))
        self.assertEqual(joint.tails(F(1),F(0),7)[7],(1,0))
        self.assertEqual(joint.tails(F(0),F(0),7)[7],(0,1))

    def test_exact_crossings_can_reverse(self):
        q = [F(0),F(4,5),F(79,100),F(9,10)]
        self.assertEqual(joint.crossings(q),(1,3))
        self.assertEqual(joint.crossings(q[:-1]),(1,None))
        self.assertEqual(joint.crossings([F(0)]*3),(None,None))
        self.assertGreater(joint.tails(F(3,4),F(0),8)[7][0],
                           joint.tails(F(3,4),F(0),8)[8][0])

    def test_joint_bounds_allow_dependent_control_failures(self):
        self.assertEqual(joint.bounds(F(9,10),F(9,10),F(0)),(F(4,5),F(9,10)))
        self.assertEqual(joint.bounds(F(9,10),F(19,20),F(1,20)),(F(4,5),F(9,10)))
        self.assertEqual(joint.bounds(F(3,5),F(1,2),F(1,4)),(0,F(1,2)))
        # Check every arrangement on four equally likely elementary outcomes.
        for a,b,failed in product(range(16),repeat=3):
            rate = lambda mask: F(mask.bit_count(),4)
            lo,hi = joint.bounds(rate(a),rate(b),rate(failed))
            both = rate(a & b & ~failed)
            self.assertLessEqual(lo,both)
            self.assertLessEqual(both,hi)

    def test_grid_against_direct_binomial_calculation(self):
        rows = read("probabilities.csv")
        self.assertEqual(len(rows),120)
        for r in rows:
            n,p,t = int(r["projects"]),int(r["win_pct"])/100,int(r["tie_pct"])/100
            self.assertAlmostEqual(float(r["upper_tail"]),independent(n,p,t),delta=5.01e-9)
            self.assertAlmostEqual(float(r["lower_tail"]),independent(n,1-p,t),delta=5.01e-9)
            self.assertAlmostEqual(float(r["two_sided"]),power.chance(n,round(p*100),round(t*100),40),
                                   delta=5.01e-9)

    def test_all_reported_thresholds_and_costs(self):
        rows = read("projects.csv")
        self.assertEqual(len(rows),27)
        for r in rows:
            p,t = int(r["win_pct"])/100,int(r["tie_pct"])/100
            f = int(r["either_control_failure_cap_pct"])/100
            first,stable = int(r["first_crossing"]),int(r["through_400"])
            self.assertLessEqual(first,stable)
            for n,meets in ((first-1,False),(first,True),(stable-1,False),(stable,True),(400,True)):
                value = max(0,2*independent(n,p,t)-1-f)
                self.assertEqual(value>=0.8,meets)
            for key,amount in (("full_min",728),("full_max",1088),("reduced",192)):
                self.assertEqual(int(r[key]),stable*amount)

    def test_author_table_matches_planning_scenarios(self):
        lookup = {(r["win_pct"],r["tie_pct"],r["either_control_failure_cap_pct"]):
                  r["through_400"] for r in read("projects.csv")}
        guide = (joint.HERE/"README.md").read_text(encoding="utf-8")
        for key in ("65","75","85"):
            entries = [lookup[key,t,f] for t,f in (("0","0"),("25","0"),("50","0"),("25","5"))]
            self.assertIn("| "+key+"% | "+" | ".join(entries)+" |",guide)
        for value in joint.budgets(int(lookup["75","25","0"])).values():
            self.assertIn(f"{value:,}",guide)

    def test_historical_budget_and_invalid_scenarios(self):
        self.assertEqual(7*joint.volume(6),5936)
        with self.assertRaises(ValueError):
            joint.bounds(F(1),F(1),F(-1,10))
        with self.assertRaises(ValueError):
            joint.tails(F(4,5),F(2))
        with self.assertRaises(ValueError):
            joint.tails(F(4,5),F(1,4),401)
        with self.assertRaises(ValueError):
            joint.volume(5,directions=1)


if __name__ == "__main__":
    unittest.main()
