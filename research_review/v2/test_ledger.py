"""SYNTHETIC DATA. Validated scenarios and deliberate evidence gaps."""
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import synthetic as x
import ledger as l
import independent
sys.path.pop(0)


class Offline(unittest.TestCase):
    def setUp(self):
        self.inputs=x.catalog(2)
        self.rows=x.fixture("positive")

    def test_sign_and_size(self):
        for case,expected in (("positive","1"),("negative","-1"),("mixed","0"),
                              ("zero_churn","0"),("one","1"),("ties","0"),
                              ("invalid","0"),("label","0"),("position","0")):
            with self.subTest(case=case):
                result=x.simulate(case)
                self.assertEqual(result["gain"],[expected]*2)
                self.assertEqual(result["calls"],8*result["repositories"])
                self.assertEqual(result["test_slots"],result["calls"])
                self.assertEqual(result["domain"],"SYNTHETIC DATA")
        self.assertEqual(x.simulate("invalid")["matched"]["invalid_involved"],8)
        self.assertIsNone(x.simulate("empty")["gain"])

    def test_churn(self):
        r=x.simulate("zero_churn")
        self.assertEqual((r["matched"]["switch_help"],r["matched"]["switch_harm"]),(4,4))
        self.assertEqual(r["matched"]["switch"],8)
        self.assertEqual(x.simulate("same_behavior")["coverage"]["equal_same_verdict"],8)
        self.assertEqual(x.simulate("ties")["coverage"]["changed_same_verdict"],8)
        self.assertEqual(x.simulate("blind")["older"]["help"],8)

    def test_physical_map(self):
        for case,order,relabel in (("position",4,0),("label",0,4)):
            observed=l.project(*self.inputs,x.fixture(case))["primary"]["counts"]
            for arm in (x.W,x.S):
                self.assertEqual(observed[arm+"/order"]["switch"],order)
                self.assertEqual(observed[arm+"/relabel"]["switch"],relabel)
        self.assertEqual(x.p.category('"A"',"01"),"previous")
        self.assertEqual(x.p.category('"A"',"10"),"merged")
        for invalid in ('A','"B" "A"','"C"','["A"]','{}','null'):
            self.assertEqual(x.p.category(invalid,"00"),"invalid")

    def test_incomplete(self):
        self.assertEqual(x.simulate("missing")["gain"],["-1","1"])
        self.assertEqual(x.simulate("flaky")["gain"],["0","1"])
        for name in ("short","interrupted"):
            low,high=map(Fraction,x.simulate(name)["gain"])
            self.assertLess(low,high)
            self.assertLessEqual(low,0)
            rows=x.fixture(name)
            rows[6]=self.rows[6]
            with self.assertRaises(ValueError):
                l.project(*self.inputs,rows)
        self.assertEqual(x.simulate("resume")["matched"],x.simulate("positive")["matched"])

    def test_bad_record(self):
        for rows in (self.rows[1:],self.rows+[self.rows[-1]],[self.rows[1]]+self.rows[1:]):
            with self.assertRaises(ValueError):
                l.project(*self.inputs,rows)
        for idx,edit in [(0,{"request":"a"*64}),(0,{"foo":False}),(1,{"state":"error"}),
                         (-1,{"file":"merged"}),(-2,{"extra":1})]:
            rows=deepcopy(self.rows)
            rows[idx].update(edit)
            with self.assertRaises(ValueError):
                l.project(*self.inputs,rows)
        rows=deepcopy(self.rows)
        rows[16]["proof"]["implementation_sha256"]="b"*64
        outcome=l.project(*self.inputs,rows)
        self.assertEqual(outcome["diagnostics"]["blockers"]["primary"]["unverified"],1)

    def test_raw_bytes_and_independent_binder(self):
        study=l.binding(x.TAG,"positive",*self.inputs)
        data,tip=l.pack(x.TAG,study,"positive",self.rows)
        kwargs=dict(domain=x.TAG,study=study,scenario="positive",
                    seal=x.frame.digest([x.TAG,study,"positive",len(self.rows),tip]))
        self.assertEqual(l.check(data,**kwargs),self.rows)
        for blob in (data[:-2],data+data,data.replace(b"completed",b"unsent",1),
                     data.replace(b'{"commitment":',b'{"index":0,"commitment":',1)):
            with self.assertRaises(ValueError):
                l.check(blob,**kwargs)
        for update in (dict(domain=l.STUDY,scenario=None),dict(seal="1"*64),
                       dict(study="b"*64),dict(scenario="negative")):
            with self.assertRaises(ValueError):
                l.check(data,**(kwargs|update))

    def test_trace_and_technical_failure(self):
        for cause in x.o.UNKNOWN:
            rows=deepcopy(self.rows)
            rows[17].update(status=cause,proof=None)
            result=l.project(*self.inputs,rows)
            self.assertEqual(result["diagnostics"]["blockers"]["primary"][cause],1)
        for i in (17,18):
            self.rows[i]["status"]="exception"
            self.rows[i]["proof"]["origin"]="target_exception"
        self.assertEqual(l.project(*self.inputs,self.rows)["panel"]["gain"],(Fraction(1,2),)*2)

    def test_independent_reconstruction(self):
        for case in x.SCENARIOS:
            rows=x.fixture(case)
            args=x.catalog(0 if case=="empty" else 1 if case=="one" else 2)
            by_task,mean=independent.compare(*args[:2],rows)
            ref=l.project(*args,rows)
            self.assertEqual(mean,ref["panel"]["gain"] if args[0] else None)
            self.assertEqual(by_task,{k:v["gain"] for k,v in ref["tasks"].items()})

    def test_all_unknown_bound_and_no_double_count(self):
        for row in self.rows:
            if row["kind"]=="answer":
                row.update(state="unsent",content=None)
            else:
                row.update(status="uncertain",proof=None)
        result=l.project(*self.inputs,self.rows)
        self.assertEqual(result["panel"]["gain"],(-1,1))
        self.assertEqual(result["diagnostics"]["switches"]["unknown_decision"],8)


if __name__=="__main__":
    unittest.main()
