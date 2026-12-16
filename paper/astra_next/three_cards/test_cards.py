"""Tests use the public schedule and planted replies. No study outcomes needed."""
from collections import Counter
from copy import deepcopy
from itertools import product
from unittest import TestCase

from ..record import digest,dump,obj_hash,wire
from . import design as d,run,score


def end(answer):
    return dict(finish="stop",response=dump({"answer":answer}),input_tokens=460)


def prepare(rows,rule):
    return [(r,end(rule(score.read(r,end("A"))))) for r in rows]


class ThreeCards(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = d.plans()
        cls.items = cls.plans["t"]
        cls.first = prepare(cls.items,lambda t:t.text[0])

    def test_blocks(self):
        self.assertEqual(len(d.schedule()),32)
        self.assertEqual(Counter(w for w,s,h in d.schedule()[::2]),{"cards_t":8,"cards_g":8})
        self.assertEqual(len(set(x for b in d.blocks() for x in b)),128)
        for b in d.blocks():
            self.assertEqual({(z[0],z[2]^z[3]) for z in b},set(product(d.TASKS,(0,1))))
        previous = set(r["prompt"] for r in d.reference.plan("g"))
        now = {r["prompt"] for r in self.items}
        self.assertFalse(previous & now)
        self.assertEqual(len(now),1536)
        self.assertEqual(now,{r["prompt"] for r in self.plans["g"]})

    def test_no_hidden_keys(self):
        for k,items in self.plans.items():
            for r in items:
                w = wire(r,d.PROFILES[k][0])
                self.assertEqual(w["messages"],[{"role":"user","content":r["prompt"]}])
                self.assertEqual(set(w),{"messages","model","options","stream","keep_alive","format"})
                self.assertEqual(r["request_sha256"],obj_hash(w))
                self.assertFalse(any(x in r["prompt"] for x in ("permutation","partners","producer","trial_id")))

    def test_reject_rehashed_drift(self):
        for change in ("letter","deck","partners","order","duplicate","prior"):
            items = self.items.copy()
            row = items[0] = deepcopy(items[0])
            prev = set()
            if change=="prior":
                prev.add(row["prompt_sha256"])
            if change=="letter":
                row["prompt"] = row["prompt"].replace("Installed mode:","Installed program:")
            if change=="deck":
                a = row["prompt"].index(" requested: ")+len(" requested: ")
                text = row["prompt"]
                row["prompt"] = text[:a]+score.other(text[a])+text[a+1:]
            if change=="partners":
                row["meta"]["partners"].reverse()
            if change=="order":
                row["meta"]["permutation"] = row["meta"]["permutation"][::-1]
            row["prompt_sha256"] = digest(row["prompt"])
            row["trial_id"] = obj_hash(["cards_t",row["meta"]])[:24]
            row["request_sha256"] = obj_hash(wire(row,d.PROFILES["t"][0]))
            if change=="duplicate":
                items[1] = dict(row,position=2)
            with self.subTest(change=change),self.assertRaises(ValueError):
                d.inspect("t",items,prev)

    def test_literal(self):
        report = score.summarize(self.first)
        c = report["counts"]
        self.assertEqual(c["perfect_copy"],[256]+[0]*39)
        self.assertEqual(c["perfect_invert"],[0]*40)
        self.assertEqual((c["policy"],c["perfect_policy"],c["constant"]),(768,0,0))
        self.assertEqual((c["both_displays"],c["display"]["changed"],c["display"]["split"]),(128,0,768))
        self.assertEqual((report["constant_errors"],report["rank_errors"]),(512,512))
        for key,v in c["edges"].items():
            self.assertEqual(v["both"],v["n"])
            self.assertEqual(v["changed"],v["n"] if key in ("DO_first","CD_first") else 0)

    def test_rival_signatures(self):
        for name,fn in (("execution",lambda t:t.text[10]),("inverse",lambda t:score.other(t.text[0])),
                        ("rank",lambda t:"A" if t.perm.startswith("O") else "B"),
                        ("constant",lambda t:"A"),("ideal",lambda t:t.required),
                        ("bad",lambda t:"?")):
            with self.subTest(rule=name):
                rows = prepare(self.items,fn)
                out = score.summarize(rows)
                c = out["counts"]
                self.assertEqual(c["perfect_copy"][0],0)
                self.assertEqual(c["perfect_copy"][10],256 if name=="execution" else 0)
                self.assertEqual(c["perfect_invert"][0],256 if name=="inverse" else 0)
                self.assertEqual(c["perfect_policy"],256 if name=="ideal" else (128 if name=="constant" else 0))
                self.assertEqual(c["display"]["both"],768 if name=="ideal" else 0)
                if name=="rank":
                    self.assertEqual(out["rank_errors"],0)
                if name=="bad":
                    self.assertEqual(c["display"]["invalid"],768)
                    self.assertEqual(c["constant"],0)
                    self.assertTrue(all(x["both"]==0 and x["invalid"]==x["n"] for x in c["edges"].values()))

    def test_partial_bounds(self):
        data = [(r,None) for r,_ in self.first]
        self.assertEqual(score.bounds(data),dict(lower=0,upper=256,invalid=0,missing=1536,groups=256))
        data[0] = self.first[0]
        self.assertEqual(score.bounds(data)["upper"],256)
        wrong = list(data)
        wrong[0] = (data[0][0],dict(data[0][1],finish="length"))
        self.assertEqual(score.bounds(wrong)["upper"],255)
        still_possible = self.first.copy()
        still_possible[0] = data[0][0],None
        result = score.bounds(still_possible)
        self.assertEqual((result["lower"],result["upper"]),(255,256))
        with self.assertRaises(ValueError):
            score.bounds(data+[data[0]])

    def test_ordering(self):
        start = "2026-12-16T14:00:00.000000+00:00"
        prefix = {k:[(r,None) for r in items] for k,items in self.plans.items()}
        self.assertEqual(run.chronology(prefix,start),0)
        self.assertEqual(run.next_block(0),("cards_t",0,96))
        self.assertEqual(run.next_block(96),("cards_g",0,96))
        self.assertIsNone(run.next_block(3072))
        for k,at in (("g",start),("t",d.START_BEFORE),("t",start)):
            before = prefix[k][0]
            prefix[k][0] = before[0],dict(started_utc=at,finished_utc=at)
            if k=="t" and at==start:
                self.assertEqual(run.chronology(prefix,start),1)
            else:
                with self.assertRaises(ValueError):
                    run.chronology(prefix,start)
            prefix[k][0] = before
