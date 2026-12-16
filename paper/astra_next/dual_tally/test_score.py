"""Test the dual-tally diagnostic without opening any received answer."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from fractions import Fraction as F
from itertools import product
from unittest import TestCase

from . import design as d
from .bounds import bounds, signature
from .run import chronology, next_block
from .score import aggregate, components, measure, summarize


def wave(rows,fn):
    result = []
    for r in rows:
        m = r["meta"]
        digit = m["n"] if m["stat"]=="agreements" else 10-m["n"]
        truth = m["n"] if m["target"]==m["labels"][m["producer"]] else 10-m["n"]
        reply = fn(digit,truth)
        result.append((r,dict(finish="stop",response='{"answer":"'+str(reply)+'"}',
                              request_sha256=r["request_sha256"],input_tokens=1600,
                              output_tokens=10,seconds=1.26)))
    return result


class ForecastSquare(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = d.plans()

    def test_truthful(self):
        raw = wave(self.plans["t"],lambda d,p:p)
        x = summarize("t",raw)
        a = x["all"]
        self.assertEqual([a[k] for k in ("correct","printed","constant","both_sums","both_stable",
                                         "exact","copied","valid","summary_changed","question_changed")],
                         [160,0,0,160,160,640,320,640,0,320])
        self.assertEqual(F(a["pooled"]),F(a["Brier"]))
        self.assertEqual(F(a["Brier"]),F(33,200))
        self.assertEqual(a["pooled_exact"],160)
        self.assertFalse(x["majority"] or x["primary"])
        self.assertEqual(x["sensitivity"]["equal_owner"],"0")

    def test_tally(self):
        x = summarize("g",wave(self.plans["g"],lambda d,p:d))
        a = x["all"]
        self.assertEqual([a[k] for k in ("correct","printed","constant","both_sums","both_stable",
                                         "exact","copied","valid","summary_changed","question_changed")],
                         [0,160,0,0,0,320,640,640,320,0])
        self.assertEqual(a["aligned_exact"],320)
        self.assertEqual(a["opposed_exact"],0)
        self.assertEqual(a["digit"],a["target"])
        self.assertEqual(F(a["Brier"]),F(67,200))
        self.assertEqual(F(a["pooled"]),F(1,4))
        self.assertEqual(a["pooled_half"],160)
        self.assertTrue(x["majority"] and x["primary"])
        self.assertEqual(x["sensitivity"]["equal_owner"],"1")
        self.assertEqual(len(x["sensitivity"]["omit_owner"]),9)

    def test_invalid(self):
        broken = wave(self.plans["g"],lambda d,p:5)
        self.assertEqual(summarize("g",broken)["all"]["constant"],160)
        for _,e in broken:
            e["response"] = '{"answer":"5","answer":"4"}'
        a = summarize("g",broken)["all"]
        self.assertEqual([a[k] for k in ("complete","valid","constant","printed","correct")],[0]*5)
        self.assertIsNone(a["pooled"])
        self.assertIsNone(a["Brier"])
        self.assertEqual(a["penalized"],"1")
        broken[0][1]["response"] = '{"answer":"9"}'
        broken[0][1]["finish"] = "length"
        self.assertEqual(summarize("g",broken)["all"]["valid"],0)
        with self.assertRaises(ValueError):
            summarize("t",broken)
        with self.assertRaises(ValueError):
            summarize("g",broken[1:])

    def test_all_squares(self):
        # Exhaustive 11^4 responses. Check projection by independently grouping A estimates.
        for v in product(range(11),repeat=4):
            z,a = components(v,(9,1,9,1),(1,1,9,9))
            estimates = (v[0],10-v[1],v[2],10-v[3])
            self.assertEqual(a,sum(estimates))
            self.assertEqual(z["target"],(a-36)**2)
            self.assertEqual(16*sum(z[k] for k in ("offset","digit","joint")),
                             4*sum((4*x-a)**2 for x in estimates))

    def test_signatures(self):
        d1 = (1,1,9,9)
        p1 = (9,1,9,1)
        for v in product((None,-1,1,5,9),repeat=4):
            possible = set()
            for x in product(*[(1,5,9) if i is None else (i,) for i in v]):
                possible.add((int(x==d1),int(x==p1)))
            self.assertEqual(signature(v,d1,p1),possible)

    def test_interruption(self):
        pairs = wave(self.plans["t"],lambda d,p:d)
        for i,m in ((0,0),(320,80),(384,96),(640,160)):
            report = bounds(pairs[:i]+[(r,None) for r,_ in pairs[i:]])
            self.assertEqual(report["minimum"]["printed"],m)
            self.assertEqual(report["maximum"]["difference"],160)
            self.assertEqual(report["minimum"]["difference"],2*m-160)
            self.assertEqual(report["forced"],m>80)
        bad = deepcopy(pairs)
        bad[10][1]["response"]="X"
        self.assertEqual(bounds(bad)["maximum"]["printed"],159)
        with self.assertRaises(ValueError):
            bounds(bad[1:]+bad[1:2])

    def test_chronology(self):
        z = {k:wave(self.plans[k],lambda d,p:p) for k in "tg"}
        start = datetime(2026,12,16,15,tzinfo=timezone.utc)
        t = start
        for name,lo,hi in d.schedule():
            for r,e in z[name[-1]][lo:hi]:
                e["started_utc"]=t.isoformat()
                t += timedelta(seconds=2)
                e["finished_utc"]=t.isoformat()
        self.assertEqual(chronology(z,start.isoformat()),1280)
        self.assertEqual(next_block(64),d.schedule()[1])
        self.assertIsNone(next_block(1280))
        z["t"][1]=(z["t"][1][0],None)
        with self.assertRaisesRegex(ValueError,"delivery order"):
            chronology(z,start.isoformat())
        with self.assertRaisesRegex(ValueError,"delivery order"):
            chronology(z,d.START_BEFORE)
