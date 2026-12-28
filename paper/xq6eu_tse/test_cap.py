"""Offline controls for the separate post-study cap check."""
from collections import Counter
import copy
from fractions import Fraction as F
import itertools
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))

import cap
from records import Source, decode
from upstream import PACKETS
from design import clients, Task


class TestRanges(unittest.TestCase):
    def test_veto_tracks_truth_and_prior_argument_separately(self):
        task = Task("P01","stated",0,0,0,9)
        sites = [dict(mode="omitted",match="only0"),dict(mode="explicit1",match="only1")]
        c = SimpleNamespace(checks=("ok","ok"), tests=[(0,1)]*2+[(0,0)]*6)
        count,b = cap.policy_block(c, sites, [(task,1),(task,0)])
        self.assertEqual(count,1)
        self.assertEqual([b[k] for k in ("shared","local0","local1","loss")],
                         [F(1,4),0,F(1,2),F(1,8)])
        self.assertEqual([b[k] for k in ("catch","refuse_true","random_catch","accepted","remaining")],
                         [F(9,20),F(1,20),F(1,4),F(1,2),F(1,20)])
        c.checks = ("a","b")
        _,b = cap.policy_block(c,sites,[(task,1)])
        self.assertEqual([b[k] for k in ("check","fp","refuse_true","accepted","remaining")],
                         [F(1,10),0,F(1,10),0,0])
        for invalid in (None,True,2):
            with self.assertRaises(ValueError):
                cap.policy_block(c,sites,[(task,invalid)])

    def test_same_target_outcome_does_not_establish_compatibility(self):
        task = Task("P01","hidden",0,0,2)
        c = SimpleNamespace(checks=(0,0),tests=[(1,1)]*8)
        _,b = cap.policy_block(c,[dict(mode="omitted",match="neither")],[(task,0)])
        self.assertEqual([b[k] for k in ("loss","fp","shared","local0","local1","refuse_true")],
                         [0,0,1,1,1,1])

    def test_posterior_scope_ratios_and_negative_control(self):
        rows = cap.old_csv("cap_policy")
        self.assertEqual([int(r["decisions"]) for r in rows],[96,192,384])
        gaps = [F(r["catch"])-F(r["random_catch"]) for r in rows]
        self.assertEqual(gaps,[0,F(1,4800),-F(1,2400)])
        q = rows[-1]
        self.assertEqual(F(q["refuse_true"])/F(q["catch"]),F(79,36))
        self.assertGreater(F(q["false_after"]),F(q["false_before"]))
        self.assertLess(F(q["remaining"]),F(q["fp"]))

    def test_only_different_returns_open_a_question(self):
        def pair(p,kind,match):
            return dict(project=p,result=kind,input_sha256=p,measured=1,imported=match)
        data=[pair("P01","distinct_returns",1),pair("P02","distinct_returns",0),
              pair("P03","one_exception",1),pair("P04","same_return",1),
              pair("P05","distinct_exceptions",1)]
        self.assertEqual(cap.return_sets(data,False),({"P01","P02","P04"},{"P01","P02"}))
        self.assertEqual(cap.return_sets(data,True),({"P01","P04"},{"P01"}))
        for bad in (data+data[:1],[data[0]|dict(measured=0)],[pair("P02","missing",1)]):
            with self.assertRaises(ValueError):
                cap.return_sets(bad,True)

    def test_probe_table_matches_both_detector_masses(self):
        rows=cap.old_csv("cap_probes")
        self.assertEqual([x["projects"] for x in rows],["P11 P19 P27 P29","P11 P19 P29"])
        self.assertEqual([F(x["removed"])/F(x["original"]) for x in rows],
                         [F(73,371),F(167,1113)])

    def test_explicit_keyword_is_not_replaced(self):
        for mode,expected in (("explicit0",[0,0]), ("explicit1",[1,1]), ("omitted",[0,1])):
            self.assertEqual(cap.caller_misses([dict(mode=mode,match="only0")]),expected)
        self.assertEqual(cap.caller_misses([dict(mode="omitted",match="only0"),
                                           dict(mode="explicit1",match="only1")]),[0,1])
        self.assertEqual(cap.caller_misses([dict(mode="omitted",match="both"),
                                           dict(mode="explicit1",match="neither")]),[1,1])
        for bad in ([],[dict(mode="wrong",match="only1")],[dict(mode="omitted",match="unknown")]):
            with self.assertRaises(ValueError):
                cap.caller_misses(bad)

    def test_all_small_populations(self):
        for n in range(1,10):
            for d in range(n+1):
                universe=[1]*d+[0]*(n-d)
                for m in range(1,n+1):
                    lo,hi,mass=cap.range_counts(n,d,m)
                    exact=Counter(map(sum,itertools.combinations(universe,m)))
                    self.assertEqual((lo,hi,mass),(min(exact),max(exact),dict(exact)))

    def test_undefined(self):
        for n,d,k in ((0,0,0),(4,5,2),(4,1,5),(1,-1,1),(4,3,0)):
            with self.assertRaises(ValueError):
                cap.range_counts(n,d,k)

    def test_joint_extrema(self):
        # A has outcomes [0,1,1,...,1], B only [0,1]. Only A is capped.
        a=dict(project="A",combined=33,combined_diff=32,original=32,original_diff=31)
        b=dict(project="B",combined=2,combined_diff=1,original=2,original_diff=1)
        rows=[dict(group="measured",project=p,pairs=m,switches=q)
              for p,m,q in (("A",8,2),("B",16,12)) for _ in range(3)]
        _,items=cap.ranges([a,b],rows)
        for k in (31,32):
            pooled=F(k+1,34)
            balanced=(F(k,32)+F(1,2))/2
            calls=F(2*k+12,8*32+2*16)
            equal_calls=(F(k,128)+F(3,8))/2
            key="high" if k==32 else "low"
            self.assertEqual([F(item[key]) for item in items],[pooled,balanced,calls,equal_calls])


class TestAdditional(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src=cls.enterClassContext(Source())
        cls.panel=clients(cls.src)
        cls.old=[decode(x) for x in PACKETS.read_bytes().splitlines()]
        cls.data=[decode(x) for x in cap.RECEIPT.read_bytes().splitlines()]

    def check(self,receipts):
        return cap.verify_batches(self.src,self.panel,self.old,receipts)

    def test_order_and_no_reuse(self):
        cases=self.check(self.data)
        self.assertEqual(Counter(r["project"] for r in cases),dict(P10=14,P17=46,P29=1))
        earlier={(r["pid"],h) for r in self.old for h in r["excluded"]+r["choices"]}
        ids={(r["project"],r["input_sha256"]) for r in cases}
        self.assertEqual(len(ids),61)
        self.assertTrue(ids.isdisjoint(earlier))

    def test_missing_repeat(self):
        for dropped in range(len(self.data)):
            rows=copy.deepcopy(self.data)
            rows[dropped]["runs"].pop()
            with self.assertRaisesRegex(ValueError,"incomplete batch"):
                self.check(rows)

    def test_missing_or_duplicate_chunk(self):
        for bad in (self.data[:3],self.data[:2]+self.data[1:3],list(reversed(self.data))):
            with self.assertRaises(ValueError):
                self.check(bad)

    def test_changed_identity(self):
        for path in ("sdist","wheels","clients","seals"):
            rows=copy.deepcopy(self.data)
            rows[0][path]="changed"
            with self.assertRaisesRegex(ValueError,"identity"):
                self.check(rows)

    def test_reordered_or_mismatched_site(self):
        for path in ("excluded","files","sites"):
            rows=copy.deepcopy(self.data)
            rows[2]["scan"][path]="different"
            with self.assertRaisesRegex(ValueError,"census"):
                self.check(rows)

    def test_resource_gate(self):
        for field,value in (("pressure",2),("free_mib",6640),("cpu",66),("swap_delta",1)):
            rows=copy.deepcopy(self.data)
            rows[1]["gates"][2][field]=value
            with self.assertRaisesRegex(ValueError,"pre-launch"):
                self.check(rows)

    def test_execution_disagreement(self):
        for reverse in (False,True):
            rows=copy.deepcopy(self.data)
            # A fresh exception in a reference, in just one or in both orders.
            rows[-1]["runs"][0]["rows"][0][1][1]=["raises","Unexpected"]
            if reverse:
                rows[-1]["runs"][1]["rows"][0][1][1]=["raises","Unexpected"]
            with self.assertRaisesRegex(ValueError,"repeat or explicit"):
                self.check(rows)

    def test_original_unknowns(self):
        sites,combined=cap.resolve_sites(self.old,self.panel,self.data)
        saved=cap.old_csv("assertion_sites")
        self.assertEqual(len([x for x in saved if x["match"]=="unknown"]),14)
        self.assertEqual(len(sites),14)
        self.assertEqual(len(combined),65)
        with self.assertRaisesRegex(ValueError,"unmatched site"):
            cap.resolve_sites(self.old,self.panel,self.data[1:])


if __name__=="__main__":
    unittest.main()
