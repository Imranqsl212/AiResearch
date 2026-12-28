"""SYNTHETIC DATA. Finite exhaustive checks with the unfiled A reducer."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from pathlib import Path
import sys
import unittest

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/"author_review/github/no_experts")]
import stopping_width as w
import contrast
del sys.path[:2]


class Width(unittest.TestCase):
    def test_all_observable_decision_multisets_and_shared_verdicts(self):
        # Three known categories and one unknown. Each arm is exchangeable for
        # its mean. These are all multisets, including invalid completions.
        arms=list(combinations_with_replacement(("previous","merged","invalid",None),4))
        found=defaultdict(set)
        count=0
        for a,b in product(arms,repeat=2):
            choices={"withheld":a,"shown":b}
            for verdicts in product((0,1,None),repeat=2):
                lo,hi=contrast.bounds(verdicts,choices)[contrast.PRIMARY]
                found[4-a.count(None),4-b.count(None),2-verdicts.count(None)].add(4*(hi-lo))
                count+=1
        self.assertEqual((count,len(found)),(11025,75))
        for key,widths in found.items():
            self.assertEqual(max(widths),w.units(*key),key)

    def test_all_adjacent_prefix_allocations_up_to_three_repositories(self):
        # At most one repository has an unpaired terminal at the cut.
        for n in (1,2,3):
            allocations=[a for a in product(range(9),repeat=n) if sum(v%2 for v in a)<=1]
            for secondary in product((False,True),repeat=n):
                order=[]
                for i,extra in enumerate(secondary):
                    order.extend((i,j) for j in (0,1,1,0))
                    if extra:
                        order.extend([(i,None)]*4)
                for t in range(len(order)+1):
                    slots=Counter(order[:t])
                    states=[sum(slots[i,j]==2 for j in (0,1)) for i in range(n)]
                    self.assertEqual(w.groups(secondary,t),tuple(states.count(k) for k in range(3)))
                    possible=defaultdict(set)
                    for counts in allocations:
                        width=sum(w.units(k//2,k-k//2,v) for k,v in zip(counts,states,strict=True))
                        possible[sum(counts)].add(F(25*width,n))
                    self.assertEqual(len(possible),8*n+1)
                    for q,widths in possible.items():
                        self.assertEqual(w.envelope(secondary,q,t),(min(widths),max(widths)))
                        self.assertIn(w.fixed(secondary,q,t),widths)

    def test_full_panel_frontier(self):
        full=(True,)*30
        starts=[]
        best=241
        for t in range(241):
            for q in range(241):
                low,high=w.envelope(full,q,t)
                self.assertTrue(0<=low<=high<=200)
                if high<=5 and q<best:
                    best=q
                    starts.append((q,t))
        self.assertEqual(starts,[(238,235),(234,236)])
        self.assertEqual(w.envelope(full,234,235),(F(35,6),F(25,3)))
        self.assertEqual(w.envelope(full,240,180),(F(140,3),)*2)
        self.assertEqual(w.envelope((False,)*30,240,119),(F(10,3),)*2)
        self.assertEqual(w.envelope((False,)*30,240,120),(F(0),)*2)

    def test_no_data_is_not_a_zero(self):
        self.assertIsNone(w.fixed((),0,0))
        self.assertEqual(w.fixed((True,),0,0),200)
        self.assertEqual(w.fixed((True,),8,2),200)
        self.assertEqual(w.fixed((True,),8,3),100)
        self.assertEqual(w.fixed((True,),8,4),0)
        self.assertEqual(w.fixed((True,),7,4),25)
        for v in (((),1,0),((False,),0,5),((True,),9,1),((True,),True,0),
                  ((True,),0,-1),((False,)*31,0,0),((0,),0,0)):
            with self.assertRaises(ValueError):
                w.envelope(*v)

    def test_capacity_is_conditional(self):
        cap,m,a=w.limits()
        row=w.cost(cap,m,a,free=0)
        self.assertEqual(row["coexisting_scenario"],27374613439)
        self.assertEqual(row["margin_before_extras"],-27374613439)
        self.assertNotIn("available_now",w.report()["storage_bytes"])
        self.assertEqual(w.prior_average(14400,900,60,240),F(13440,239))
        self.assertIsNone(w.prior_average(950,900,60,240))
        with self.assertRaises(ValueError):
            w.cost(cap,m,a,free=False)

    def test_examples_and_machine_readable_report(self):
        report=w.report()
        self.assertEqual(report["domain"],"SYNTHETIC DATA")
        self.assertEqual([x["fixture_max_pp"] for x in report["examples"]],
                         [F(140,3),F(175,3),F(25,2),F(25,3),F(35,6),5,F(10,3),5,0,0])
        printed=[line.split("|")[1:-1] for line in (HERE/"STOPPING_WIDTH.md").read_text().splitlines()
                 if line.startswith("| 2") and line.count("|")==8]
        for row,example in zip(printed,report["examples"],strict=True):
            counts=[str(example[k]) for k in ("answers","tests","both","one","neither")]
            lo,hi,point=[f"{float(example[k]):.2f}" for k in
                         ("smallest_max_pp","largest_max_pp","fixture_max_pp")]
            self.assertEqual([cell.strip() for cell in row],counts+[point,lo if lo==hi else lo+" to "+hi])


if __name__=="__main__":
    unittest.main()
