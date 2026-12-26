"""Synthetic or data-only checks for receiver conventions and precision."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))

from consumer_run import EVIDENCE, UPSTREAM, normalized
from consumers import (Source, clients, compare_example_metadata, decode, decode_line,
                       instant, key, one_receipt, recover)
from coordinate_audit import nearest, project


class ReceiverTests(unittest.TestCase):
    def test_coordinate_order_and_scale(self):
        self.assertEqual(decode_line("_ibE?",False),[(1.,0.)])
        self.assertEqual(decode_line("_ibE?",True),[(0.,1.)])
        self.assertEqual(decode_line("??_ibE_ibE??",True),[(0.,0.),(1.,1.),(1.,1.)])
        self.assertEqual(decode_line("@A",False),[(-1e-5,1e-5)])

    def test_truncated_and_bad_polyline(self):
        for x in ("?","_","!?", "_____________"):
            with self.assertRaises(ValueError):
                decode_line(x,True)

    def test_precision_and_type(self):
        self.assertEqual(normalized("P11",[[1,0]]),normalized("P11",[(1.,-0.)]))
        self.assertNotEqual(normalized("P11",[[1,0]]),normalized("P11",[(1.0000000001,0)]))
        self.assertNotEqual(normalized("P11",[[1,0]]),normalized("P11",[(0,1)]))
        with self.assertRaises(ValueError):
            normalized("P11",[[True,0]])

    def test_nested_mapping(self):
        x = {"a":2,"b":{"k":[1,2]}}
        self.assertEqual(normalized("P21",x),normalized("P21",{"b":{"k":[1,2]},"a":2}))
        for y in ({"k":[2,1]},{"k":[True,2]},{"k":[1,2.]},{"k":(1,2)}):
            self.assertNotEqual(normalized("P21",x),normalized("P21",{"a":2,"b":y}))

    def test_additive_patch(self):
        a = [["add","",[["a",1],["b",False]]]]
        b = [["add","",[[k,v]]] for k,v in a[0][2]]
        for p in (a,b):
            self.assertEqual(recover("P19",p,False),{"a":1,"b":False})
        for p in (a+a,[["remove","",[["a",1]]]], [["add","root",[["b",1]]]]):
            with self.assertRaises(ValueError):
                recover("P19",p,True)

    def test_separator(self):
        for sep,want,other in [(".","dot","underscore"),("_","underscore","dot")]:
            flat = {sep.join("abc"):True}
            self.assertEqual(recover("P21",flat,want),{"a":{"b":{"c":True}}})
            self.assertEqual(recover("P21",flat,other),flat)
        with self.assertRaises(ValueError):
            recover("P21",{"a":1,"a.b":2},"dot")

    def test_consumer_exception_class(self):
        val = {"status":"raises","name":"ValueError"}
        self.assertEqual(key(val),key(val.copy()))
        self.assertNotEqual(key(val),key(dict(val,name="TypeError")))

    def test_halfway(self):
        for sign in (-1,1):
            self.assertEqual(nearest(sign*F(1,2)),sign)
            self.assertEqual(nearest(sign*F(3,2)),2*sign)
            self.assertEqual(nearest(sign*F(49,100)),0)
            self.assertEqual(nearest(sign*F(51,100)),sign)

    def test_scalar_projection(self):
        for m in ("rational","scaled_binary"):
            points,info = project([[1,0],[-2.1,1.000004]],m)
            self.assertEqual(points,[(1.,0.),(-2.1,1.)])
            self.assertEqual((info["scalars"],info["unequal"],info["exact_lattice"]),(4,1,2))
            self.assertEqual(F(info["maximum"]),F(1.000004)-1)


class ReceiptTests(unittest.TestCase):
    def test_json_display_preserves_numbers(self):
        data = dict(examples=[(1.,0.)],processes=6,static_scans=2,producer_calls=288,
                    reader_calls=576,plan_sha256="b"*64)
        compare_example_metadata(data,dict(data,examples=[[1.,0.]]))
        for changed in ([[0.,1.]],[[1,0]],[[True,False]]):
            with self.assertRaises(ValueError):
                compare_example_metadata(data,dict(data,examples=changed))

    def test_altered_or_missing_data(self):
        old = next(x for x in map(decode,UPSTREAM.read_bytes().splitlines()) if x["pid"]=="P11")
        first = decode(EVIDENCE.read_bytes().splitlines()[0])
        with Source() as data:
            client = clients(data)["P11"]
            def check(x):
                return one_receipt(data,client,old,x,instant(old["finished"]))
            self.assertEqual(len(check(first)),18)
            for mutation in ("hash","lost","repeat","impostor","clock","order","changed"):
                doc = deepcopy(first)
                a,b = doc["runs"]
                if mutation=="hash":
                    doc["wheels"]["polyline"] = "0"*64
                elif mutation=="lost":
                    a["rows"].pop()
                    b["rows"].pop(0)
                elif mutation=="repeat":
                    a["rows"][1] = a["rows"][0]
                    b["rows"][-2] = b["rows"][-1]
                elif mutation=="impostor":
                    a["isolation"] = ""
                elif mutation=="clock":
                    a["started"] = doc["ended"]
                elif mutation=="order":
                    a["rows"].reverse()
                elif mutation=="changed":
                    for run,j in ((a,0),(b,-1)):
                        for i,t in product((0,1),repeat=2):
                            run["rows"][j]["pairs"][i][t]["read"][0]["normalized"] = "0"*64
                with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                    check(doc)


if __name__=="__main__":
    unittest.main()
