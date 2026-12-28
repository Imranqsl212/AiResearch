"""SYNTHETIC DATA. Validated scenarios and deliberate evidence gaps."""
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
import json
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
        self.assertEqual(x.simulate("same_behavior")["observed"]["equal_same_verdict"],8)
        self.assertEqual(x.simulate("ties")["observed"]["changed_same_verdict"],8)
        blind=x.simulate("blind")
        self.assertEqual((blind["older"]["help"],blind["older"]["harm"]),(6,2))
        self.assertEqual(blind["coverage"]["help"],dict(numerator=6,denominator=8,rate="3/4"))
        self.assertEqual(blind["gain"],["1/2"]*2)
        self.assertIsNone(x.simulate("invalid")["coverage"]["help"]["rate"])

    def test_fictional_sources_and_digests(self):
        for case,expected in (("positive",(0,1)),("ties",(0,1)),("same_behavior",(0,0))):
            raw=x.s.validate(x.source(0,case))
            check=raw.merged_tests[x.TEST]
            assertion={"positive":b"== 1","ties":b"<= 1","same_behavior":b"== 0"}[case]
            self.assertIn(b"assert step(0) "+assertion,check)
            self.assertIn(b"return value + 0",raw.before)
            self.assertIn(b"value * 2 + 0" if case=="same_behavior" else b"value + 1",raw.after)
            events=x.fixture(case)
            first=events[16:24]
            for idx,event in enumerate(first):
                value=expected[int(event["file"]=="merged")]
                self.assertEqual(event["proof"]["observation_sha256"],
                                 x.frame.digest({"return":["int",value],"post_args":[["int",0]]}))
                fail=idx in (0,3) and case=="positive"
                self.assertEqual(event["status"],"assertion" if fail else "pass")
            # Independent construction of one canonical payload. No transport.
            payload=json.loads((x.HERE/"design.json").read_bytes())["request"]
            del payload["additional_messages"],payload["user_messages"]
            payload["messages"]=[{"role":"user","content":x.p.displays(raw)[1][x.W,"00"]}]
            encoded=json.dumps(payload,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()
            uid=first[0]["uid"].split(".")[0]+".withheld.00"
            self.assertEqual(next(r["request"] for r in events if r["uid"]==uid),
                             sha256(encoded).hexdigest())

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
        self.assertEqual(l.replay(data,*self.inputs,**kwargs),l.project(*self.inputs,self.rows))
        for blob in (data[:-2],data+data,data.replace(b"completed",b"unsent",1),
                     data.replace(b'{"commitment":',b'{"index":0,"commitment":',1)):
            with self.assertRaises(ValueError):
                l.check(blob,**kwargs)
        for update in (dict(domain=l.STUDY,scenario=None),dict(seal="1"*64),
                       dict(study="b"*64),dict(scenario="negative")):
            with self.assertRaises(ValueError):
                l.check(data,**(kwargs|update))
        for field in ("membership","component","test","digest","order"):
            locks,cases,bind,tests=deepcopy(self.inputs)
            code=next(iter(locks))
            if field=="component":
                locks[code]=(locks[code][0],"other")
            elif field=="membership":
                locks[code]=(x.s.FRAME[2],locks[code][1])
            elif field=="test":
                cases[code]["primary"]["call_line"]+=1
            elif field=="digest":
                bind[next(iter(bind))]="e"*64
            else:
                tests.reverse()
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,"changed analysis inputs"):
                l.replay(data,locks,cases,bind,tests,**kwargs)
        seal=x.frame.digest([x.TAG,"oops","empty",0,l.ZERO])
        with self.assertRaises(ValueError):
            l.check(b"",domain=x.TAG,study="oops",scenario="empty",seal=seal)
        with self.assertRaises(ValueError):
            l.replay(b"",*self.inputs,**(kwargs|dict(
                seal=x.frame.digest([x.TAG,study,"positive",0,l.ZERO]))))

    def test_contradictory_paired_pins_even_with_matching_proofs(self):
        for field in ("reversed","implementation","module","symbol","reused"):
            locks,cases,bind,tests=deepcopy(self.inputs)
            code=next(iter(locks))
            old=cases[code]["secondary"]
            if field=="reused":
                old.update(cases[code]["primary"])
            elif field=="reversed":
                old["previous_sha256"],old["merged_sha256"]=old["merged_sha256"],old["previous_sha256"]
            else:
                old[field]="different"
            rows=deepcopy(self.rows)
            for row in rows:
                if row["uid"].startswith(code+".unchanged."):
                    row["proof"].update({k:old[k] for k in x.o.PINNED})
                    row["proof"]["implementation_sha256"]=old[row["file"]+"_sha256"]
            with self.subTest(field=field):
                with self.assertRaises(ValueError):
                    l.project(locks,cases,bind,tests,rows)
                with self.assertRaises(ValueError):
                    independent.reconstruct(locks,cases,rows,bind=bind)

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

    def check_reconstruction(self,args,rows):
        locks,cases,bind,tests=args
        other=independent.reconstruct(locks,cases,rows,bind=bind)
        ref=l.project(*args,rows)
        self.assertEqual(other["panel"],ref["panel"]["gain"] if locks else None)
        self.assertEqual(other["tasks"],{k:v["gain"] for k,v in ref["tasks"].items()})
        self.assertEqual(list(other["choices"]),list(bind))
        for uid,choice in other["choices"].items():
            key,arm,bits=uid.split(".")
            self.assertEqual(choice,ref["primary"]["tasks"][key]["choices"][arm][int(bits,2)])
        old=ref["diagnostics"]["unchanged"]["tasks"]
        for code,task in ref["primary"]["tasks"].items():
            self.assertEqual(other["outcomes"][code],task["outcomes"])
            self.assertEqual(other["secondary"][code],old[code]["outcomes"] if code in old else None)
        return other

    def test_independent_reconstruction(self):
        for case in x.SCENARIOS:
            rows=x.fixture(case)
            args=x.catalog(0 if case=="empty" else 1 if case=="one" else 2,case)
            with self.subTest(scenario=case):
                other=self.check_reconstruction(args,rows)
                self.assertEqual(independent.compare(*args[:2],rows),(other["tasks"],other["panel"]))

    def test_complete_frame_at_both_caps(self):
        args=x.catalog(30,"mixed")
        rows=x.fixture("mixed",full_size=True)
        self.assertEqual((len(args[0]),len(args[2]),len(args[3]),len(rows)),(30,240,240,480))
        name="mixed_full_frame"
        study=l.binding(x.TAG,name,*args)
        data,h=l.pack(x.TAG,study,name,rows)
        seal=l.frame.digest([x.TAG,study,name,len(rows),h])
        out=l.replay(data,*args,domain=x.TAG,study=study,scenario=name,seal=seal)
        check=self.check_reconstruction(args,rows)
        self.assertEqual(out["panel"]["gain"],check["panel"])
        self.assertEqual(check["panel"],(0,0))
        self.assertEqual(sum(v==(1,1) for v in check["tasks"].values()),15)
        self.assertEqual(sum(v==(-1,-1) for v in check["tasks"].values()),15)

    def test_independent_negative_controls(self):
        locks,cases,bind,tests=self.inputs
        bad=[self.rows[:-1], self.rows+[dict(self.rows[-1],uid="extra")]]
        for i,j in ((0,1),(16,19),(20,21)):
            rows=self.rows.copy()
            rows[i],rows[j]=rows[j],rows[i]
            bad.append(rows)
        for i,change in ((0,dict(request="a"*64)),(16,dict(status="bad",proof=None)),
                         (23,dict(status="missing")),(24,dict(file="merged"))):
            rows=deepcopy(self.rows)
            rows[i].update(change)
            bad.append(rows)
        for i,rows in enumerate(bad):
            with self.subTest(i=i):
                with self.assertRaises(ValueError):
                    independent.reconstruct(locks,cases,rows,bind=bind)
                with self.assertRaises(ValueError):
                    l.project(*self.inputs,rows)

    def test_independent_secondary_absence_and_failure(self):
        locks,cases,bind,tests=self.inputs
        first,second=locks
        cases[first]["secondary"]=None
        tests=[uid for uid in tests if not uid.startswith(first+".unchanged.")]
        rows=[r for r in self.rows if not r["uid"].startswith(first+".unchanged.")]
        rows[-1].update(status="harness",proof=None)
        rows[16]["proof"]["call_line"]+=1
        for index in (17,18):
            rows[index]["status"]="exception"
            rows[index]["proof"]["origin"]="target_exception"
        out=self.check_reconstruction((locks,cases,bind,tests),rows)
        self.assertEqual(out["secondary"],{first:None,second:(None,0)})
        self.assertEqual(out["outcomes"][first],(None,1))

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
