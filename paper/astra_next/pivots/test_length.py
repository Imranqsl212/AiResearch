"""Frozen questions, hand-built strings and synthetic responses only."""
import copy
from itertools import product
import json
import unittest

from . import length as L,paired,menu
from ..pivot_audit import test_pivot as fixture


class TestLength(unittest.TestCase):
    def test_segments(self):
        s="I'm 12345\nk = 50.  \n\n"
        self.assertEqual(L.pieces("g",s),["I","'m"," ","123","45","\n","k"," ="," ","50",".","  \n\n"])
        self.assertEqual(L.pieces("t",s)[3:8],list("12345"))
        self.assertEqual(L.escaped(" 2\t\n"),"\u01202\u0109\u010a")
        for x in ("café","<|marker|>","a\x7f"):
            with self.assertRaises(ValueError):
                L.pieces("g",x)

    def test_any_side_information(self):
        cube={(a,b,c):((b^c)*a,{"hint":b,"id":a*4+b*2+c,"flat":0})
              for a,b,c in product((0,1),repeat=3)}
        self.assertEqual(L.upper(cube,("flat",))["read_2"],6)
        self.assertEqual(L.upper(cube,("id",))["read_0"],8)
        hint=L.upper(cube,("hint",))
        self.assertEqual((hint["read_0"],hint["read_1"],hint["read_2"]),(6,6,8))
        self.assertEqual((hint["omit_parameter"],hint["omit_output"],hint["omit_history"]),(6,8,6))

    def test_frozen(self):
        effect=L.compute()
        for p in "gt":
            bounds=effect[p]["bounds"]
            for key,expected in {"none":720,"byte":912,"plain":816,"byte+plain":912}.items():
                v=bounds[key]["total"]
                self.assertEqual(v["read_2"],expected)
                self.assertEqual(v["read_1"],720)
                self.assertEqual(v["read_0"],720)
                self.assertEqual(v["all_equal"]*6+v["perfect_cubes"]*8,expected)

    def test_batch_reader(self):
        data=menu.compare()
        self.assertEqual(data["priors"]["distinct"],480)
        self.assertEqual(data["pivot"]["mixed"],120)
        def feature(pct):
            return (("A","B",pct,1,4,"D",1,1),300)
        half=feature(50)
        self.assertEqual(menu.infer([half,feature(20)])[0],"B")
        self.assertEqual(menu.infer([half,feature(80)])[0],"A")
        with self.assertRaises(ValueError):
            menu.infer([half])
        with self.assertRaises(ValueError):
            menu.infer([half,feature(20),feature(80)])

    def test_synthetic_readers(self):
        samples={k:fixture.fixture(k,v) for k,v in fixture.d.load().items()}
        for key,(_,pairs) in samples.items():
            for i,(_,end) in enumerate(pairs):
                if i%17==0:
                    end["finish"]="length"
                elif i%31==0:
                    end["response"]='{"answer":"A","answer":"B"}'
                elif i%3==0:
                    end["response"]='{"answer":"B"}'
        effect=json.loads((L.HERE/L.DETAIL).read_bytes())
        report=paired.reconcile(samples,effect=effect)
        for p in "gt":
            row=report["pivot_"+p]
            subs=row["equal_length_subsets"]
            self.assertEqual(subs["byte"],subs["byte+plain"])
            self.assertEqual(subs["byte"]["projects"],["U03","U06"])
            self.assertEqual(subs["plain"]["rows"],576)
            wrong=copy.deepcopy(row)
            wrong["edges"]["all/producer/flip"]["invalid"]=1+wrong["edges"]["all/producer/flip"].get("invalid",0)
            with self.assertRaisesRegex(ValueError,"edge"):
                paired.matched_new(paired.aggregate(samples["pivot_"+p][1]),wrong)


if __name__=="__main__":
    unittest.main()
