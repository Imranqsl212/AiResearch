"""Proof-by-enumeration and failure cases for the retrospective reader audit."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_observers as proof
import observers as obs

EQUAL = ("x","x")


def brute_partitions(edges):
    vertices = sorted({v for edge in edges for v in edge})
    choices = set()
    for assignment in product(range(len(vertices)),repeat=len(vertices)):
        f = dict(zip(vertices,assignment))
        keep = sum(2**i*(f[x]!=f[y]) for i,(x,y) in enumerate(reversed(edges)))
        choices.add(keep)
    return choices


def independent(problem):
    totals = defaultdict(list)
    for weights in product(*(u.options for u in problem)):
        drop = sum(x.typed.bit_count()-w[0] for x,w in zip(problem,weights))
        score = sum(x.slope*w[0] for x,w in zip(problem,weights))
        totals[drop].append(score)
    return {k:(min(v),max(v)) for k,v in totals.items()}


def same_edges(*edges):
    return edges+(EQUAL,)*(8-len(edges))


class PartitionTests(unittest.TestCase):
    def test_equal_cannot_split_even_with_input(self):
        support = obs.support((EQUAL,)*8)
        self.assertEqual(support.input,support.output)
        self.assertEqual(support.input,(0,))
        self.assertEqual(support.options("input",0),((0,0),))
        with self.assertRaises(ValueError):
            support.options("input",1)
        with self.assertRaises(ValueError):
            obs.bits([0]*7)
        with self.assertRaises(ValueError):
            obs.bits([0]*7+[2])
        with self.assertRaises(ValueError):
            obs.output_possible([EQUAL],2)

    def test_same_values_and_reverse_direction(self):
        s = obs.support(same_edges(("u","v"),("v","u")))
        self.assertEqual(s.output,(0,192))
        self.assertEqual(s.input,(0,64,128,192))
        self.assertEqual(s.typed,192)
        self.assertEqual(s.options("output",1),((2,192),))

    def test_triangle_forces_a_gap(self):
        e = same_edges(("x","y"),("x","z"),("y","z"))
        s = obs.support(e)
        self.assertEqual(s.output,(0,96,160,192,224))
        self.assertEqual({x.bit_count() for x in s.output},{0,2,3})
        self.assertEqual(s.input,tuple(range(0,256,32)))
        self.assertFalse(obs.output_possible(e,128))

    def test_exception_and_identical_result(self):
        c = obs.support(same_edges(("raises:ValueError","raises:TypeError"),
                                   ("raises:ValueError","raises:ValueError"),
                                   ("raises:TypeError","value:TypeError")))
        self.assertEqual(c.typed,160)
        self.assertEqual(c.input,(0,32,128,160))
        self.assertEqual(c.output,c.input)

    def test_closure_cuts_and_all_vertex_maps(self):
        # Exhaust all length-three undirected edge lists on three vertices.
        for edges in product((("x","x"),("x","v"),("x","z"),("v","z")),repeat=3):
            cases = same_edges(*edges)
            expected = brute_partitions(cases)
            self.assertEqual(set(obs.support(cases).output),expected)
            self.assertEqual(proof.partitions(cases),expected)

    def test_distinguishability_of_fixed_evidence_checked(self):
        # A reader cannot discriminate two equal records by their file identity.
        s = {"P":obs.support(same_edges(("x","y"),("y","x")))}
        c = type("Example",(),{"mask":(1,1,0,0,0,0,0,0)})
        doc = [dict(project="P",role="withheld",input_index=i+2,wire_diff=v,
                    native_diff=int(i==0),ignore_key_order_diff=0) for i,v in enumerate(c.mask)]
        with patch.object(obs,"DOCS",("P",)),patch.object(obs,"rows",return_value=doc):
            with self.assertRaisesRegex(ValueError,"incompatible"):
                obs.read_contracts({"P":c},s)


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        self.records = {
            "X":obs.support(same_edges(("x","y"),("y","z"),("x","z"))),
            "Y":obs.support(same_edges(("i","k"),("k","i"))),
            "Z":obs.support(same_edges(("t","s"),("t","w")))}

    def test_exact_costs_and_witnesses_against_exhaustion(self):
        for slopes,reader,condition,floor in product(
                ({"X":(2,-1),"Y":(1,-4),"Z":(2,3)},{"X":(0,0),"Y":(-1,1),"Z":(1,-1)}),
                ("output","input"),("common","by_request"),range(2)):
            problem = list(obs.items(slopes,self.records,reader,condition,floor))
            curve = obs.optimize(problem)
            self.assertEqual({k:r[:2] for k,r in curve.items()},independent(problem))
            for i,(lo,hi,m1,m2) in curve.items():
                obs.audit_code(problem,m1,i,lo)
                obs.audit_code(problem,m2,i,hi)

    def test_tied_aggregate_can_mask_opposite_effects(self):
        slopes = {"X":(4,-4)}
        for condition,sign in (("common",0),("by_request",1)):
            q = list(obs.items(slopes,self.records,"output",condition,0))
            summary,witness = obs.summarize(q,obs.optimize(q),{},1)
            self.assertEqual(summary["typed"],0)
            self.assertEqual(summary["minimum"],-sign*F(12,8*obs.SCALE))
            self.assertEqual(summary["maximum"],sign*F(12,8*obs.SCALE))
            self.assertEqual(len(witness),2)
            self.assertIsNone(summary["strict_reversal"])

    def test_gaps_cannot_be_interpolated(self):
        q = list(obs.items({"X":(-2,0),"Y":(1,0)},self.records,"output","common",0))
        frontier = obs.optimize(q)
        self.assertEqual(list(frontier),[0,1,2,3,5])
        summary,w = obs.summarize(q,frontier,{},2)
        self.assertEqual(summary["reach_or_pass_zero"],3)
        self.assertEqual(summary["strict_reversal"],3)
        self.assertGreater(w[-1]["contrast"],0)

    def test_tipping_and_reversal_are_distinct(self):
        for direction in (-1,1):
            vals = {"X":(direction,0),"Z":(-direction,0)}
            q = list(obs.items(vals,self.records,"input","common",0))
            summary,_ = obs.summarize(q,obs.optimize(q),{},2)
            self.assertEqual(summary["reach_or_pass_zero"],1)
            self.assertEqual(summary["strict_reversal"],2)
            q = list(obs.items(vals,self.records,"input","common",1))
            summary,_ = obs.summarize(q,obs.optimize(q),{},2)
            self.assertEqual(summary["strict_reversal"],2)

    def test_preserving_a_minimum_guarantees_positive_example(self):
        q = list(obs.items({"X":(2,3),"Y":(0,0)}, self.records,"output","common",1))
        summary,_ = obs.summarize(q,obs.optimize(q),{},2)
        self.assertGreater(summary["minimum"],0)
        self.assertIsNone(summary["reach_or_pass_zero"])
        self.assertIsNone(summary["strict_reversal"])

    def test_sorted_check_only_when_counts_are_contiguous(self):
        for t in product((-2,-1,0,1,2),repeat=3):
            x = {k:(v,0) for k,v in zip("XYZ",t)}
            q = list(obs.items(x,self.records,"input","common",0))
            actual = obs.optimize(q)
            lo,hi = proof.sorted_extrema(t,[3,2,2],0)
            self.assertEqual(list(zip(lo,hi)),[r[:2] for r in actual.values()])

    def test_witness_integrity(self):
        problem = list(obs.items({"X":(3,1)},self.records,"output","common",0))
        obs.audit_code(problem,224,0,12)
        for bad in ((224,0,11),(224,1,12),(128,2,4),(256,0,0)):
            with self.assertRaises(ValueError):
                obs.audit_code(problem,*bad)

    def test_joint_mass_units_and_contract_specific_actions(self):
        self.assertEqual(obs.integer(F(3,64)),45)
        with self.assertRaises(ValueError):
            obs.integer(F(1,7))
        self.assertEqual(obs.value((3,7),(3,255)),62)
        self.assertEqual(obs.value((3,7),(255,3)),38)
        self.assertEqual(obs.value((3,7),(3,3)),20)


if __name__=="__main__":
    unittest.main()
