from collections import Counter
import copy
from fractions import Fraction
import unittest

from .design import (PROFILES, assignment, decode, sample, schedule, select, size, source, supports,
                     upper)
from .run import chronology
from .score import evaluate


class TestChallenge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pool = supports()
        # A deliberately extreme draw. With-replacement rosters must admit it.
        cls.draw = sample(cls.pool,lambda:0)
        cls.data = {}
        cls.past = {}
        for k in PROFILES:
            _,old,_ = source(k)
            cls.past[k] = old
            _,plan,_ = assignment(k,cls.draw)
            cls.data[k] = [(row,dict(old[row["meta"]["row"]][1])) for row in plan]
        for j,k,lo,hi in schedule(cls.draw):
            for row,e in cls.data[k][lo:hi]:
                stamp = "2026-12-15T17:01:01+00:00"
                e["started_utc"]=stamp
                e["finished_utc"]=stamp

    def test_sampling(self):
        for n in (6,21,30):
            rejects = 256%n
            kept = []
            for b in range(256):
                try:
                    kept.append(select(list(range(n)),iter([b]).__next__))
                except StopIteration:
                    pass
            self.assertEqual(len(kept),256-rejects)
            self.assertEqual(set(Counter(kept).values()),{256//n})
        seq = iter([252,254,251,255,251]+[1]*75+[240,241,239]+[2]*53)
        d = sample(self.pool,seq.__next__)
        self.assertEqual(d["order"],"ttgg")
        for k in PROFILES:
            self.assertEqual(d["rows"][k][0],self.pool[k][-1])
        self.assertEqual(d,decode(self.pool,d))

    def test_denominator(self):
        for k in PROFILES:
            records = self.data[k]
            self.assertEqual(len({r["trial_id"] for r,e in records}),size(k))
            result = evaluate(k,records,self.past[k])
            self.assertEqual(result["same_action"],size(k))
            self.assertEqual(result["distinct"],1)
            self.assertTrue(result["rejects_restricted_class"])
            with self.assertRaises(ValueError):
                evaluate(k,records[:-1],self.past[k])
        self.assertLess(upper("g")+upper("t"), Fraction(1,20))

    def test_mismatch(self):
        for k in PROFILES:
            records = copy.deepcopy(self.data[k])
            records[0][1]["finish"]="length"
            result = evaluate(k,records,self.past[k])
            self.assertFalse(result["rejects_restricted_class"])
            self.assertEqual(result["valid"],size(k)-1)
            idx = records[0][0]["meta"]["row"]
            label = self.past[k][idx][2]
            response = next(e["response"] for r,e,f in self.past[k].values() if f != label)
            records[0][1].update(response=response,finish="stop")
            result = evaluate(k,records,self.past[k])
            self.assertEqual(result["valid"],size(k))
            self.assertFalse(result["rejects_restricted_class"])

    def test_order(self):
        chronology(self.draw,self.data,True)
        data = copy.deepcopy(self.data)
        data["g"].pop()
        chronology(self.draw,data,False)
        with self.assertRaises(ValueError):
            chronology(self.draw,data,True)
        data = copy.deepcopy(self.data)
        data["t"].pop()
        with self.assertRaises(ValueError):
            chronology(self.draw,data)
        data = copy.deepcopy(self.data)
        for recs in data.values():
            for _,event in recs:
                event["started_utc"]=event["finished_utc"]="2026-12-16T04:20:00+00:00"
        with self.assertRaises(ValueError):
            chronology(self.draw,data)

    def test_draw_drift(self):
        for diff in ({"order":"tggt"},{"bytes_hex":"00"},{"bytes_hex":self.draw["bytes_hex"]+"00"}):
            with self.assertRaises(ValueError):
                decode(self.pool,{**self.draw,**diff})
        d = copy.deepcopy(self.draw)
        d["rows"]["t"][-1]=0
        with self.assertRaises(ValueError):
            decode(self.pool,d)
