"""Counterfactual in-memory cases for the schedule gate. No archive writes."""
from contextlib import redirect_stdout
from dataclasses import replace
from fractions import Fraction as F
import io
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from design import clients, PROFILES
from records import HERE, PIDS, Source, decode
from recount import main_coverage, primary_report, tables
from streams import Decision, read_all


class PrimaryGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with Source() as src:
            cls.panel=clients(src)
            all_lanes,_,_=read_all(src,cls.panel)
        cls.base={key:rows for key,rows in all_lanes.items() if key[0]=="main"}
        cls.reference=primary_report(cls.panel,cls.base)

    @staticmethod
    def hypothetical(row,state):
        if state=="unlaunched":
            return Decision(row.job,row.index,row.task,row.prompt)
        if state=="unknown":
            return replace(row,state=state,ended="",choice=None,raw=None,tokens=0,prompt_tokens=0,finish="")
        if state=="interrupted":
            return replace(row,state=state,choice=None,raw=None,tokens=0,prompt_tokens=0,finish="")
        if state=="invalid":
            return replace(row,state=state,choice=None,raw='"C"')
        raise ValueError(state)

    def alter(self,profile,state,predicate):
        bank=dict(self.base)
        lane={}
        for t,row in bank["main",profile].items():
            lane[t]=self.hypothetical(row,state) if predicate(t) else row
        bank["main",profile]=lane
        return bank

    def one(self,pid,arm,status):
        t=next(t for t in self.base["main","rnj"] if t.pid==pid and t.arm==arm)
        return self.alter("rnj",status,lambda item:item==t),t

    def fallback(self,bank,reason):
        buf=io.StringIO()
        with redirect_stdout(buf), self.assertRaisesRegex(ValueError,reason):
            tables(None,self.panel,bank,[])
        return decode(buf.getvalue())

    def assert_incomplete(self,report):
        self.assertFalse(report["complete"])
        self.assertEqual(report["decision"],"incomplete")
        self.assertIsNone(report["primary"])

    def test_original_estimate(self):
        summary=decode((HERE/"results/summary.json").read_bytes())
        self.assertTrue(self.reference["complete"])
        self.assertEqual(self.reference["limits"],summary["bounds"])
        self.assertEqual(self.reference["observed_invalid_term_pp"],0)
        self.assertEqual(len(self.reference["controls"]),18)
        for k,v in self.reference["primary"].items():
            self.assertEqual(summary["primary"][k],v)

    def test_zero_launch_lane(self):
        blank=self.alter("rnj","unlaunched",lambda _:True)
        out=self.fallback(blank,"incomplete primary")
        self.assert_incomplete(out)
        self.assertEqual(out["limits"][0]["low_pp"],-33.9375)
        self.assertEqual(out["limits"][0]["high_pp"],32.7291666667)
        self.assertEqual(out["limits"][0]["complete_blocks"],60)
        self.assertEqual(out["limits"][0]["complete_projects"],0)
        rnj,=[r for r in out["coverage"] if r["profile"]=="rnj"]
        self.assertEqual((rnj["unlaunched"],rnj["first"],rnj["last"]),(2076,"",""))
        self.assertTrue(all(r["at_threshold"] is None and r["pct"] is None
                            for r in out["controls"] if r["profile"]=="rnj"))

    def test_no_terminals(self):
        bank={}
        for name in PROFILES:
            lane=self.alter(name,"unlaunched",lambda _:True)["main",name]
            bank["main",name]=lane
        out=self.fallback(bank,"incomplete primary")
        self.assert_incomplete(out)
        for b in out["limits"]:
            self.assertEqual((b["low_pp"],b["high_pp"],b["complete_blocks"]),(-100,100,0))
            self.assertIsNone(b["block_mean_pp"])

    def test_missing_nonprimary_arms(self):
        for name,status in (("posterior","unknown"),("copy","interrupted"),("named","unknown")):
            bank,_=self.one("P01",name,status)
            r=primary_report(self.panel,bank)
            self.assert_incomplete(r)
            self.assertEqual(r["limits"],self.reference["limits"])
            self.assertEqual(sum(c[status] for c in r["coverage"]),1)
            self.assertEqual(sum(c["missing"] for c in r["controls"]),
                             {"copy":1,"named":2,"posterior":0}[name])

    def test_unscorable(self):
        all_missing=primary_report(self.panel,self.base,unscorable=PIDS)
        self.assert_incomplete(all_missing)
        b=all_missing["limits"][0]
        self.assertEqual((b["low_pp"],b["high_pp"]),(-100,100))
        r=primary_report(self.panel,self.base,unscorable=("P01","P15","P23"))
        self.assert_incomplete(r)
        b=r["limits"][0]
        self.assertEqual((b["complete_projects"],b["complete_blocks"]),(27,81))
        self.assertAlmostEqual(b["high_pp"]-b["low_pp"],20)
        with self.assertRaisesRegex(ValueError,"unknown unscorable"):
            primary_report(self.panel,self.base,unscorable=["P31"])

    def test_unknown_and_malformed_at_fixed_weights(self):
        for pid,arm,n in (("P01","hidden",8),("P05","hidden",4),
                          ("P01","stated",16),("P05","stated",8)):
            with self.subTest(pid=pid,arm=arm):
                bank,t=self.one(pid,arm,"unknown")
                out=primary_report(self.panel,bank)
                self.assert_incomplete(out)
                lower=out["limits"][0]
                self.assertEqual(lower["complete_blocks"],89)
                self.assertEqual(lower["complete_projects"],29)
                width=100/(90*n)
                self.assertAlmostEqual(lower["high_pp"]-lower["low_pp"],width,places=8)
                bad,_=self.one(pid,arm,"invalid")
                result=self.fallback(bad,"reported primary loss")
                self.assertTrue(result["complete"])
                self.assertEqual(result["invalid_in_scorable_arms"][arm],1)
                sign=1 if arm=="hidden" else -1
                self.assertAlmostEqual(result["observed_invalid_term_pp"],sign*width,places=8)
                self.assertEqual(result["limits"][1]["low_pp"],lower["low_pp"])
                self.assertEqual(result["limits"][1]["high_pp"],lower["high_pp"])
                # Independent reconstruction from a posterior in tenths.
                choice=self.base["main","rnj"][t].choice
                prior=F(1,2) if pid=="P05" or arm=="hidden" else F(t.rate if choice!=t.obs else 10-t.rate,10)
                old_loss=prior*F(sum(self.panel[pid].mask),8)
                predicted=F(-3,400)+sign*(1-old_loss)/(90*n)
                self.assertEqual(F(result["primary"]["exact_delta"]),predicted)

    def test_invalid_control(self):
        bank,_=self.one("P03","named","invalid")
        r=primary_report(self.panel,bank)
        self.assertEqual(self.reference["primary"],r["primary"])
        self.assertEqual(sum(x["invalid"] for x in r["controls"]),2)
        self.assertEqual(r["observed_invalid_term_pp"],0)

    def test_unaccounted_or_inconsistent_rows(self):
        name=("main","rnj")
        bank,t=self.one("P03","hidden","unknown")
        r=bank[name][t]
        for fixture in (replace(r,raw='"A"'),replace(r,state="invalid"),
                        replace(r,index=r.index+1),replace(r,prompt="0"*64)):
            bank[name][t]=fixture
            with self.assertRaises(ValueError):
                main_coverage(self.panel,bank)
        del bank[name][t]
        with self.assertRaisesRegex(ValueError,"explicit state"):
            main_coverage(self.panel,bank)
        del bank[name]
        with self.assertRaisesRegex(ValueError,"lane inventory"):
            main_coverage(self.panel,bank)


if __name__=="__main__":
    unittest.main()
