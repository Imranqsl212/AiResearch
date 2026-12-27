"""Synthetic tests of exact ordering guarantees and profile regions."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import conventions as c
import check_conventions as proof


def synthetic(deltas,baseline=0):
    return {(i//4,9,i//2%2,i%2,"olmo"):((baseline,0),(baseline+s,0))
            for i,s in enumerate(deltas)}


def bounds(d):
    return c.project_bounds(d,"layout","olmo","both")


class ConventionTests(unittest.TestCase):
    def test_shared_interval_all_empty_singleton_and_interior(self):
        h = F(1,2)
        for pairs,answer in (([(0,0)],(0,1)),([(-1,-1)],(None,None)),
                             ([(-1,1),(1,-1)],(h,h)),([(-2,1),(1,-2)],(None,None)),
                             ([(-1,2),(3,-1)],(F(1,3),F(3,4)))):
            self.assertEqual(c.shared_interval([(F(a),F(b)) for a,b in pairs]),answer)

    def test_fixed_marginal_does_not_imply_common_probability(self):
        data = synthetic([6,6,-6,-6])
        free = bounds(data)
        pooled = c.project_bounds(data,"project","olmo","both")
        self.assertEqual(pooled["lower50"],0)
        self.assertEqual(free["center"],0)
        self.assertEqual((free["lower50"],free["upper50"]),(-F(3,20),F(3,20)))
        self.assertEqual(c.guarantee({"A":free})["radius"],0)
        self.assertEqual(c.guarantee({"A":free})["floor"],1)

    def test_tv_around_balanced_and_lower_floor(self):
        data = synthetic([6,6,-6,-6],baseline=1)
        result = c.guarantee({"A":bounds(data)})
        self.assertEqual(result["radius"],F(1,6))
        self.assertEqual(result["floor"],F(2,3))
        self.assertEqual(result["shared_min"],0)
        self.assertEqual(result["shared_max"],1)
        self.assertEqual(result["adverse_at_half"],1)

    def test_enum_and_price_dual(self):
        for delta in product((-2,-1,0,2),repeat=4):
            b = bounds(synthetic(delta))
            possible = [sum(delta[i] for i in sub) for sub in combinations(range(4),2)]
            self.assertEqual(proof.dual(delta),(min(possible),max(possible)))
            self.assertEqual(b["lower50"]*80,min(possible))
            self.assertEqual(b["upper50"]*80,max(possible))
        self.assertEqual(proof.dual([3]),(F(3,2),F(3,2)))

    def test_membership_coordinates_control_allowed_adaptation(self):
        z = synthetic((5,-5,3,-3))
        d = {level:c.project_bounds(z,level,"panel","both") for level in c.LEVELS}
        self.assertEqual([d[k]["groups"] for k in c.LEVELS],[1,1,4,4])
        self.assertEqual([d[k]["lower"] for k in c.LEVELS],[0,0,-F(1,10),-F(1,10)])
        with self.assertRaisesRegex(ValueError,"empty"):
            c.project_bounds(z,"profile","gemma","0")

    def test_scope_changes_sign_constraint(self):
        data = {(i,9,0,0,"olmo"):((1,-1),(1,-1)) for i in (0,1)}
        v = {t:c.project_bounds(data,"project","olmo",t) for t in c.JOINT}
        self.assertEqual(c.guarantee({"x":v["both"]})["unrestricted_safe"],1)
        adverse = c.guarantee({"x":v["0"],"y":v["1"]})
        self.assertIsNone(adverse["shared_min"])
        self.assertIsNone(adverse["radius"])
        self.assertIsNone(adverse["floor"])

    def test_extrema_change_inside_the_unit_interval(self):
        lines = {"P1":(F(-1),F(3)),"P2":(F(2),F(2)),"P3":(F(0),F(0))}
        curve = {r["p"]:r for r in c.extremal_lines(lines,(None,None))}
        self.assertEqual(set(curve),{0,F(1,4),F(1,2),F(3,4),1})
        self.assertEqual(curve[F(1,4)]["worst_projects"],"P1 P3")
        self.assertEqual(curve[F(3,4)]["best_projects"],"P1 P2")


class ProfileTests(unittest.TestCase):
    def test_point_edge_empty_or_all(self):
        for vectors,expected in (([(1,0,0)],3),([(-1,0,0)],2),([(-1,-1,0)],1),
                                 ([(-1,-1,-1)],0),([(1,-1,0),(-1,1,0)],2),
                                 ([(1,-1,0),(-1,1,0),(0,1,-1),(0,-1,1)],1)):
            points = c.vertices(vectors)
            self.assertEqual(len(points),expected)
            self.assertEqual(points,proof.corners(vectors))

    def test_halfspace_vertices_match_polygon_clipping(self):
        for a,b in combinations(product((-1,0,1),repeat=3),2):
            self.assertEqual(c.vertices([a,b]),proof.corners([a,b]),(a,b))

    def test_full_distance_geometry(self):
        for v in product((-2,-1,0,1,4),repeat=3):
            distance,w = c.distance(v)
            if min(v)>=0:
                self.assertEqual((distance,w),(None,None))
            elif sum(v)<=0:
                self.assertEqual(distance,0)
            else:
                self.assertEqual(sum(abs(x-F(1,3)) for x in w)/2,distance)
                self.assertEqual(sum(w),1)
                self.assertEqual(c.dot(w,v),0)
                self.assertEqual(min(c.dot(v,q) for q in proof.ball(distance)),0)
                self.assertGreater(min(c.dot(v,q) for q in proof.ball(distance/2)),0)

    def test_exhaust_one_profile_exactly(self):
        distance,w = c.distance([F(3),F(2),F(-1)])
        self.assertEqual(distance,F(1,3))
        self.assertEqual(w,(0,F(1,3),F(2,3)))

    def test_two_donors_and_zero_distance(self):
        # With no mass left on the first profile, (7/2)y = 1-y.
        distance,w = c.distance([F(4),F(7,2),F(-1)])
        self.assertEqual(distance,F(4,9))
        self.assertEqual(w,(0,F(2,9),F(7,9)))
        x,points = c.region({"zero":(0,0,0),"edge":(-1,1,0)})
        self.assertTrue(points)
        self.assertEqual(x["equal"],1)
        self.assertEqual(x["infimum"],0)
        self.assertEqual(x["binding"],"edge")

    def test_first_saturated_project(self):
        summary,_ = c.region({"A":(-1,2,2),"B":(-2,2,1),"C":(0,1,0)})
        self.assertEqual(summary["infimum"],F(1,12))
        self.assertEqual(summary["binding"],"B")


if __name__=="__main__":
    unittest.main()
