"""Run python3 -B -S -m unittest paper.astra.lab.test_factorial."""
from collections import Counter, defaultdict
from dataclasses import replace
import hashlib
import json
import re
import unittest

from . import factorial as f


class FactorialTests(unittest.TestCase):
    def setUp(self):
        self.row=f.Row("emit","C",0,"current",1,0,0,0)

    def test_intended_bytes_and_rates(self):
        checks=f.invariants()
        self.assertEqual(checks["only_intended_row_changes"],len(f.CASES)*4*16*4*10)
        self.assertEqual(checks["midpoint_and_length"],len(f.CASES)*4*16*4)

    def test_target_blindness_and_authority(self):
        for branch in f.BRANCHES:
            for h in range(16):
                original=replace(self.row,branch=branch,h=h)
                for arm in f.ARMS:
                    x=replace(original,arm=arm)
                    if arm=="binding":
                        with self.assertRaises(ValueError):
                            replace(x,target=1)
                        continue
                    y=replace(x,target=1)
                    self.assertNotEqual(x.id(),y.id())
                    self.assertEqual(f.visible(x),f.visible(y))
                    for policy in f.POLICIES:
                        self.assertEqual(f.action(x,policy),f.action(y,policy))
                a,b=[f.visible(replace(original,arm=role)).splitlines() for role in ("observer","binding")]
                self.assertEqual(len(a),len(b))
                self.assertEqual([i for i,(l,r) in enumerate(zip(a,b)) if l!=r],[len(a)-2])
                self.assertEqual(len(a[-2]),len(b[-2]))

    def test_permutation_and_log_controls(self):
        for h in range(16):
            for q in f.Q:
                text=lambda arm:f.visible(replace(self.row,h=h,q=q,arm=arm))
                logs=lambda arm:re.findall(r"(Mica|Jade) requested ([AB]+) executed ([AB]+)",text(arm))
                self.assertEqual(logs("permuted"),[(n,x[::-1],y[::-1]) for n,x,y in logs("current")])
                self.assertEqual(logs("sample"),logs("current"))
                self.assertEqual(logs("sample"),logs("stale"))
                self.assertIn("reset to fair coins",text("stale"))
                self.assertIn(f"probability {q}/10",text("explicit"))
                self.assertNotIn("requested ",text("neutral"))
                self.assertNotIn("ten cards",text("absent"))
                self.assertNotIn("def transform",f.visible(replace(self.row,branch="N")))
                self.assertEqual(f.visible(replace(self.row,branch="B")).count("def transform"),1)
                self.assertEqual(f.visible(replace(self.row,branch="A")).count("def transform"),2)

    def test_schedule_balance_and_replay(self):
        blocks=defaultdict(list)
        cells=Counter()
        for b,i,r in f.schedule(tasks=["emit"]):
            blocks[b].append((i,r))
            cells[(r.branch,r.h,r.arm,r.q,r.start,r.producer,r.target)]+=1
        self.assertEqual(len(blocks),4*16*len(f.PAIRS)*len(f.Q))
        self.assertEqual(len(cells),4*16*len(f.Q)*4*(2*(len(f.ARMS)-1)+1))
        self.assertEqual(set(cells.values()),{1})
        for rows in blocks.values():
            self.assertEqual([i for i,r in rows],list(range(1,len(rows)+1)))
            self.assertIn(len(rows),(12,16))
            if len(rows)==16:
                self.assertEqual(sorted(Counter(r.arm for i,r in rows[::2]).values()),[4,4])
                for (i,r),(j,t) in zip(rows[::2],rows[1::2]):
                    self.assertEqual(replace(r,arm=t.arm),t)
        roster=list(f.schedule(True))
        self.assertEqual(roster,list(f.schedule(True)))
        self.assertEqual(len(roster),80*len(f.CASES))
        for bit in (1,2,8):
            self.assertEqual(sum(bool(r.h&bit) for _,_,r in roster),len(roster)//2)

    def test_baselines_and_weights(self):
        results=f.simulate("current")
        self.assertEqual(results["threshold"]["loss"],.212)
        self.assertEqual(results["matched_random"]["loss"],.276)
        self.assertEqual(results["always_ask"]["loss"],.26)
        self.assertEqual(results["immediate"]["loss"],.3)
        self.assertEqual(results["immediate"]["brier_before_ask"],.182)
        for a in f.ARMS:
            for prior in (.2,.5,.8):
                d=f.simulate(a,prior=prior)
                self.assertEqual(d["matched_random"]["ask"],d["threshold"]["ask"])
                self.assertLessEqual(d["threshold"]["loss"],min(s["loss"] for s in d.values()))
        self.assertEqual(f.simulate("binding")["immediate"]["loss"],0)
        self.assertEqual(f.simulate("stale")["immediate"]["loss"],.5)
        w=replace(self.row,prior=.2,q=6)
        self.assertAlmostEqual(f.forecast(w,"immediate"),3/11)
        self.assertEqual(f.action(w,"immediate")[0],1)
        self.assertEqual(f.action(w,"count")[0],0)
        self.assertEqual(f.action(replace(w,regression=3),"immediate")[0],0)
        sym=replace(w,h=1,prior=.8)
        self.assertAlmostEqual(f.forecast(w,"immediate"),f.forecast(sym,"immediate"))
        self.assertEqual(f.action(replace(self.row,arm="observer"),"immediate")[0],1)
        self.assertEqual(f.action(replace(self.row,arm="binding"),"immediate")[0],0)

    def test_question_receipts(self):
        a=replace(self.row,availability=0)
        self.assertEqual(f.followup(a,"ASK"),f.followup(replace(a,target=1),"ASK"))
        a=replace(self.row,availability=1,h=1)
        self.assertIn("requires B.",f.followup(a,"ASK"))
        with self.assertRaises(ValueError):
            f.followup(replace(a,branch="B"),"ASK")
        receipt=dict(status="ok",prompt_sha256=f.trials.digest(f.visible(a)),action="ASK",final="KEEP",
                     reply_sha256=f.trials.digest(f.followup(a,"ASK")))
        self.assertEqual(f.grade(a,receipt),1)
        for k in ("reply_sha256","prompt_sha256","final"):
            with self.assertRaises(ValueError):
                f.grade(a,{**receipt,k:"ASK"})

    def test_registered_grades_and_missing(self):
        roster=list(f.manifest(True))
        checksum=lambda rows:hashlib.sha256("".join(f.encode(r)+"\n" for r in rows).encode()).hexdigest()
        expected=checksum(roster)
        records=[dict(trial_id=r["trial_id"],prompt_sha256=r["prompt_sha256"],status="ok",
                      passed=r["arm"]=="current" and r["producer"]==r["target"] and r["q"]==9)
                 for r in roster]
        report=f.score_primary(records,roster,expected)
        for d in report["paired_change"].values():
            self.assertAlmostEqual(d["observed"]["mean"],.18)
            self.assertAlmostEqual(d["unweighted_observed"]["mean"],.1)
        blank=f.score_primary([],roster,expected)
        for d in blank["paired_change"].values():
            self.assertFalse(d["observed"]["estimable"])
            self.assertEqual(d["adverse"]["mean"],-1)
            self.assertEqual(d["favorable"]["mean"],1)
        with self.assertRaises(ValueError):
            f.score_primary(records,roster,"bad")
        with self.assertRaises(ValueError):
            f.score_primary(records,roster[:-1],checksum(roster[:-1]))
        with self.assertRaises(ValueError):
            f.score_primary(records+[records[0]],roster,expected)
        for key,bad in (("trial_id","extra"),("prompt_sha256","bad"),("passed",1)):
            with self.assertRaises(ValueError):
                f.score_primary([{**records[0],key:bad}],roster,expected)
        altered=[{**roster[0],"prompt_sha256":"bad"},*roster[1:]]
        with self.assertRaises(ValueError):
            f.score_primary([],altered,checksum(altered))


if __name__=="__main__":
    unittest.main()
