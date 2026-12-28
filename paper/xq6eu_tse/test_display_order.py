"""Finite synthetic tests for the frozen-order audit, with no model calls."""
from dataclasses import replace
from fractions import Fraction as Q
import gzip
from itertools import product
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import display_order as order
import check_display as check
from design import Client, Task, grid, make_prompt, text_hash
from streams import Decision


def example(shared=False, distinguish=8, checks=("v","v")):
    return Client("P01","demo","0","owner",dict(options=(False,True), setting="toggle"),{},"",
                  [["returns",0],["returns",int(not shared)]],checks,
                  tuple(("raises:T","raises:U" if i<distinguish else "raises:T") for i in range(8)),
                  "","","")


def cases(client, answers=(0,1)):
    return [order.Pair(t,t.p0(),t.flip,1-t.menu,answers)
            for t in grid(client.pid,client.ambiguous) if t.arm=="stated"]


def lane_for(client, pairs):
    lane = {}
    for pair in pairs:
        t = pair.task
        lane[t._replace(arm="hidden",rate=-1)] = (pair.hidden,1)
        lane[t] = (pair.stated,2)
        for index,selection in enumerate(pair.shown):
            lane[t._replace(arm="posterior",first=index)] = (selection,index+3)
    return lane


class PolicyTests(unittest.TestCase):
    def test_row_position_and_operator_identity(self):
        for flip,menu,obs,rate in product((0,1),(0,1),(0,1),(1,9)):
            t = Task("P01","stated",flip,menu,obs,rate)
            v = order.Pair(t,t.p0(),1,0,(0,1)).selections()
            modal = obs if rate==9 else 1-obs
            self.assertEqual(v["high"],(modal,modal))
            self.assertEqual(v["low"],(1-modal,1-modal))
            self.assertEqual(v["menu"], (flip ^ menu,)*2)
            self.assertEqual(v["reverse"], (1-(flip ^ menu),)*2)
            self.assertEqual(v["letterA"], (flip,)*2)
            self.assertEqual(v["letterB"], (1-flip,)*2)
            self.assertEqual(v["posterior"],(0,1))

    def test_direction_and_null(self):
        for choice,sign in (((0,1),1),((1,0),-1),((0,0),0),((1,1),0)):
            c = example(distinguish=5)
            d,n = order.score(c,cases(c,choice))
            self.assertEqual(d["low"]["loss"]-d["high"]["loss"],Q(sign,2))
            self.assertEqual(d["posterior"]["loss"],Q(5,16))
            self.assertEqual(d["rule"]["loss"],Q(1,16))
            self.assertEqual(n["masked"],16*abs(sign))
            self.assertEqual(d["rule"]["false"],Q(1,10))
            self.assertEqual(n["first"]-n["second"],16*sign)

    def test_agreement_and_indifference(self):
        c = example(shared=True,distinguish=4)
        d,n = order.score(c,cases(c))
        self.assertEqual((n["pairs"],n["tie_first"],n["tie_first_calls"]), (8,8,32))
        self.assertEqual(d["low"], d["high"])
        self.assertEqual(d["low"], d["posterior"])
        self.assertTrue(all(r["loss"]==Q(1,4) for r in d.values()))
        # A tie in calibration does not imply agreement on later inputs.
        c = example(shared=False,distinguish=0)
        d,n = order.score(c,cases(c))
        self.assertTrue(all(r["loss"]==r["false"]==0 for r in d.values()))
        self.assertEqual(n["masked"],0)
        self.assertEqual(n["first"],16)
        self.assertEqual(d["low"]["file_change"],Q(1,2))
        self.assertEqual(d["low"]["call_change"],0)

    def test_blind_check_not_inferred_from_later_calls(self):
        c = example(checks=("v","w"))
        d,n = order.score(c,cases(c))
        self.assertEqual(n["masked"],0)
        self.assertTrue(all(r["pass"]==1-r["loss"] and r["false"]==0 for r in d.values()))

    def test_full_forward_replay(self):
        # H is reused exactly across rates in this fixture. Enumerate all paired
        # response patterns, including ties and opposite exception outcomes.
        for shared,distinguish,answers in product((False,True),(0,1,5,8),product((0,1),repeat=2)):
            c = example(shared,distinguish)
            pairs = cases(c,answers)
            d,_ = order.score(c,pairs)
            outputs = [tuple(c.calibration),c.checks,*c.tests]
            raw,pair,labels = check.replay(c.pid,outputs,lane_for(c,pairs))
            self.assertEqual(len(labels),len(pairs))
            self.assertEqual(pair["pairs"],len(pairs))
            for policy in d:
                self.assertEqual(raw[policy]["n"],320)
                for field,expected in d[policy].items():
                    divisor = 320*(8 if field in ("call_change","loss") else 1)
                    self.assertEqual(Q(raw[policy][field],divisor),expected)

    def test_all_modal_or_all_opposite(self):
        c = example()
        for invert in (True,False):
            pairs = [replace(p,shown=(int(p.p0<5)^int(invert),)*2) for p in cases(c)]
            d,n = order.score(c,pairs)
            self.assertEqual(d["posterior"]["loss"],Q(9 if invert else 1,10))
            self.assertEqual(n["stable_nonmodal" if invert else "stable_modal"],16)
            self.assertEqual(d["high"],d["low"])

    def test_duplicate_invalid_and_incomplete_coordinates(self):
        c = example()
        p = cases(c)
        t = p[0].task
        for bad in (p[:-1], [p[-1],*p[1:]], [replace(p[0],task=t._replace(menu=2)),*p[1:]],
                    [replace(p[0],shown=(None,1)),*p[1:]], [replace(p[0],p0=5),*p[1:]],
                    [replace(p[0],shown=(True,0)),*p[1:]]):
            with self.assertRaises(ValueError):
                order.score(c,bad)

    def test_crossovers_include_endpoints(self):
        for s,h,l,expected in ((0,0,0,("all",None)),(0,1,1,("none",None)),(0,1,2,("none",None)),
                               (1,1,0,("one",1)),(1,2,1,("one",0)),(1,3,0,("one",Q(1,3))),
                               (1,0,3,("one",Q(2,3)))):
            self.assertEqual(order.crossover(Q(s,3),Q(h,3),Q(l,3)),expected)


class IntegrityTests(unittest.TestCase):
    def test_two_rows_are_the_only_change(self):
        c = example()
        t = cases(c)[0].task
        def message(k):
            return make_prompt(k,c.name,"toggle",c.spec["options"],"toggle=False: 3/10",1,
                               c.calibration,"main")
        s = message(t)
        a,b = (message(t._replace(arm="posterior",first=i)) for i in (0,1))
        self.assertEqual(order.row_probability(c,s,a,b),t.p0())
        for one,two in ((a,a), (a,b+"\nextra"), (a.replace("1/10","5/10"),b),
                        (a.replace("toggle","TOGGLE"),b), (b,a)):
            with self.assertRaises(ValueError):
                order.row_probability(c,s,one,two)
        with self.assertRaises(ValueError):
            order.row_probability(c,s+"\nextra",a,b)

    def test_missing_malformed_duplicate_reversed(self):
        t = Task("P01","posterior",1,0,0,1,1)
        d = Decision("s",1,t,text_hash("m"),raw='"B"',choice=0,state="valid")
        self.assertEqual(order.decode_choice(d,t,"m"),0)
        for faulty in (replace(d,state="unknown"), replace(d,raw=None), replace(d,raw='"A"'),
                       replace(d,raw='"A'), replace(d,raw='{"x":1,"x":2}'), replace(d,raw='"Z"'),
                       replace(d,prompt="bad"),replace(d,task=t._replace(menu=1))):
            with self.assertRaises(ValueError):
                order.decode_choice(faulty,t,"m")

    def test_mismatched_or_duplicate_trace(self):
        v = dict(mode="main",profile="olmo",project="P01",flip=0,menu=0,rate=9,obs=1,kind="first")
        for data in ([v],[v,v],[v,dict(v,mode="repeat",kind="tie_stable")]):
            with self.assertRaises(ValueError):
                list(order.class_changes(data))

    def test_archive_digest_and_duplicate_table(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"x.csv"
            path.write_text("k,v\nA,1\nA,2\n",encoding="utf8")
            with self.assertRaisesRegex(ValueError,"duplicate"):
                check.table("x","k",Path(tmp))
            with self.assertRaisesRegex(ValueError,"SHA-256"):
                check.evidence(path)

    def test_independent_receipt_and_reversed_mapping(self):
        meta = dict(profile=dict(reported="test"))
        first = check.digest(b'{"profile":{"reported":"test"}}')
        row = dict(pid="P01",arm="stated",flip="1",menu="0",obs="1",rate="9",first="-1",
                   target="-1",sequence="1",letter="B",state="valid",physical="0",launch="ts",
                   terminal="te",request="req",finish="stop")
        k = ("P01","stated",1,0,1,9,-1,-1)
        def raw(reply,previous=first):
            start = json.dumps(dict(i=1,request="req",previous=previous,utc="ts")).encode()
            end = json.dumps(dict(error=None,start=check.digest(start),utc="te",
                                  result=dict(finish="stop",reply=reply,model="test"))).encode()
            return gzip.compress(start+b"\n"+end+b"\n")
        self.assertEqual(check.read_lane([row],[k],raw('"B"'),meta), {k:(0,1)})
        for data in (raw('"X"'),raw("null"),raw('"B'),raw('"B"',"o"),
                     gzip.compress(gzip.decompress(raw('"B"'))[:-1])):
            with self.assertRaises(ValueError):
                check.read_lane([row],[k],data,meta)
        with self.assertRaises(ValueError):
            check.read_lane([dict(row,physical="1")],[k],raw('"B"'),meta)


if __name__ == "__main__":
    unittest.main()
