"""Constructed menu choices, design integrity and scheduling tests only."""
from collections import Counter,defaultdict
from copy import deepcopy
from datetime import datetime,timedelta,timezone
from itertools import product
import unittest

from . import design as d,leakage,run,score


def pairs(rows,method):
    result=[]
    for r in rows:
        m=r["meta"]
        value=method(r)
        final="" if value is None else d.dump({"answer":m["labels"][value]})
        result.append((r,dict(response=final,finish="stop")))
    return result


def perfect(r):
    return d.first.predict(r["meta"]).optimal[0]


def timed():
    first=datetime(2026,12,16,5,0,tzinfo=timezone.utc)
    lookup=dict(g=[],t=[])
    clock=first
    for i,w in d.schedule():
        for _ in range(d.N):
            end=clock+timedelta(seconds=1)
            lookup[w[-1]].append((dict(meta=dict(block=i)),
                                  dict(started_utc=clock.isoformat(),finished_utc=end.isoformat())))
            clock=end
    return lookup,first.isoformat()


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items=d.rows("g")
        cls.optimal=pairs(cls.items,perfect)

    def test_old_rule(self):
        a=leakage.old()
        self.assertEqual(a["ceiling"],460)
        self.assertEqual(a["total"]["perfect"],110)
        r=self.items[0]
        t=r["prompt"]
        outside=d.VALUE.sub("not a display",d.HISTORY.sub("no history",t))
        self.assertEqual(leakage.visible(t),leakage.visible(outside))
        with self.assertRaises(ValueError):
            leakage.visible(t+"\n"+t)

    def test_first_stage(self):
        other=d.rows("t")
        self.assertEqual(len(other),960)
        self.assertEqual({r["prompt"] for r in other},{r["prompt"] for r in self.items})
        self.assertTrue(all(r["options"]["num_ctx"]==4096 and r["options"]["num_predict"]==32
                            for r in self.items))
        self.assertNotEqual([r["prompt"] for r in other],[r["prompt"] for r in self.items])
        for r in self.items:
            self.assertEqual(d.rule(r["meta"])[0],perfect(r))
        exposure=defaultdict(Counter)
        for r in self.items:
            exposure[leakage.visible(r["prompt"])][r["meta"]["labels"][perfect(r)]]+=1
        self.assertEqual(sum(max(a.values()) for a in exposure.values()),720)

    def test_wrong_bytes(self):
        block={k:d.assignment("g",1,0,*k) for k in product(d.BITS,repeat=4)}
        d.check_group(block)
        for pos in range(4):
            bad=deepcopy(block)
            key=tuple(int(i==pos) for i in range(4))
            bad[key]["prompt"]="extra "+bad[key]["prompt"]
            with self.assertRaises(ValueError):
                d.check_group(bad)

    def test_perfect(self):
        s=score.aggregate(self.optimal)["pooled"]
        self.assertEqual((s["model_correct"],s["model_perfect_16"],s["perfect_8"]),(960,60,120))
        self.assertEqual((s["same_physical"],s["changed_physical"],s["above_six"]),(480,0,120))
        self.assertEqual((s["exceptions"],s["fit_2"],s["fields_correct"]),(240,0,720))
        for f in score.FACTORS:
            for name in ("pivotal","stable"):
                self.assertEqual(s[f+"_"+name+"_both"],240)
        self.assertEqual(s["keep_correct"],480)
        self.assertEqual(s["producer_correct"],480)
        self.assertEqual(s["A_correct"],480)

    def test_control(self):
        for fn in (lambda r:r["meta"]["favored"],
                   lambda r:r["meta"]["producer"]^int(r["meta"]["matches"]<5),
                   lambda r:r["meta"]["labels"].index(leakage.shortcut(leakage.visible(r["prompt"])))):
            result=score.aggregate(pairs(self.items,fn))["pooled"]
            self.assertEqual((result["model_correct"],result["above_six"],result["perfect_8"]),(720,0,0))
            self.assertEqual((result["exceptions"],result["fit_2"]),(0,120))

    def test_invalid(self):
        result=score.aggregate(pairs(self.items,lambda r:None))["pooled"]
        self.assertEqual((result["invalid"],result["model_correct"],result["entirely_valid"]),(960,0,0))
        self.assertEqual((result["rename_invalid"],result["fit_2"]),(480,0))
        self.assertEqual(result["parameter_stable_invalid"],240)
        flipped=score.aggregate(pairs(self.items,lambda r:1-perfect(r)))["pooled"]
        self.assertEqual((flipped["history_stable_reversed"],flipped["exceptions"]),(240,240))
        with self.assertRaises(ValueError):
            score.aggregate(self.optimal[:-1]+self.optimal[:1])

    def test_partial(self):
        partial=self.optimal[:96]+[(r,None) for r in self.items[96:]]
        self.assertEqual(score.bounds(partial),dict(blocks=60,minimum=6,maximum=60,missing=864))
        partial[0]=(partial[0][0],dict(response="invalid",finish="stop"))
        self.assertEqual(score.bounds(partial),dict(blocks=60,minimum=5,maximum=59,missing=864))
        with self.assertRaises(ValueError):
            score.aggregate(partial)

    def test_tree(self):
        # Direct enumeration of all 3 choices of first query and all 9 pairs of
        # independent second queries. Constant branches are included as repeats.
        for pattern in range(256):
            data={k:(pattern>>i)&1 for i,k in enumerate(sorted(score.GRID))}
            best=9
            for root,x,y in product(range(3),repeat=3):
                leaves=defaultdict(Counter)
                for k,v in data.items():
                    leaves[k[root],k[y if k[root] else x]][v]+=1
                best=min(best,sum(min(c[0],c[1]) for c in leaves.values()))
            self.assertEqual(score.tree(data),best)

    def test_schedule(self):
        profiles,last=timed()
        self.assertEqual(run.chronology(profiles,last),1920)
        a=d.schedule()[0][1][-1]
        profiles[a][0][1]["started_utc"]=d.START_BEFORE
        with self.assertRaises(ValueError):
            run.chronology(profiles,last)
        profiles,last=timed()
        profiles[a][10]=(profiles[a][10][0],None)
        with self.assertRaises(ValueError):
            run.chronology(profiles,last)
        profiles,last=timed()
        b=d.schedule()[-1][1][-1]
        profiles[b][-1][1]["started_utc"]=d.STOP
        with self.assertRaises(ValueError):
            run.chronology(profiles,last)
        profiles,last=timed()
        self.assertEqual(run.chronology({k:[(r,None) for r,e in s] for k,s in profiles.items()},last),0)
