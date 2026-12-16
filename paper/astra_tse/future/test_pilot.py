"""Artificial records and adversarial tests only. No model is called."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from itertools import islice
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from . import grade, ledger, reader, schedule
from .lab import read_jsonl
from .power import chance


def fixtures():
    return ledger.strict((schedule.HERE/"profiles.example.json").read_bytes())


def line(job,index=0):
    profiles = ledger.configure(fixtures())
    page = {k:v for k,v in job.items() if k!="request"}
    stamp = datetime(2000,1,1,tzinfo=timezone.utc)+timedelta(seconds=index)
    tick = stamp.isoformat().replace("+00:00","Z")
    return dict(page,status="returned",returned_model=profiles[page["profile_sha256"]]["requested_model"],
                started_utc=tick,ended_utc=tick,input_tokens=200,output_tokens=3,
                reply='"A"',reply_sha256=schedule.digest('"A"'),error=None)


class Data(unittest.TestCase):
    def setUp(self):
        self.plan=fixtures()
        self.one,self.other,self.next = islice(ledger.jobs(self.plan),3)
        self.record = line(self.one)

    def test_parse_raw_response(self):
        for text in ("A", "42", '"B" "A"', '{"decision":"B"}', '["A"]', '"Q"', None):
            self.assertIsNone(grade.decode(text,["A","B"]))
        self.assertEqual("Q",grade.decode('\n "Q"  ',["A","B","Q"]))

    def test_bad_hash_or_response(self):
        ledger.validate(self.record,self.one)
        for field,value in (("reply",'"B"'),("reply_sha256","0"),("prompt_sha256","0"),
                            ("request_sha256","0"),("trial_id",self.next["trial_id"]),
                            ("retry",True),("version","wrong"),("target","A"),
                            ("started_utc","2000-01-02T00:00:00Z"),("input_tokens",True)):
            with self.subTest(field=field),self.assertRaises(ValueError):
                ledger.validate(dict(self.record,**{field:value}),self.one)

    def test_wrong_profile(self):
        with self.assertRaises(ValueError):
            ledger.validate(self.record,self.other)
        with self.assertRaises(ValueError):
            ledger.configure(dict(self.plan,source="observed"))
        with self.assertRaises(ValueError):
            ledger.configure(dict(self.plan,profiles=[self.plan["profiles"][0]]*2))

    def test_extra_attempt(self):
        with self.assertRaises(ValueError):
            ledger.recount(self.plan,[self.record,self.record])

    def test_interrupted(self):
        known = dict(self.record,status="unknown",error="interrupted",reply=None,reply_sha256=None)
        other = dict(line(self.other,1),status="failed",error="host_limit",reply=None,reply_sha256=None)
        got = ledger.recount(self.plan,[known,other])
        self.assertTrue(got["serial_prefix"])
        self.assertFalse(got["all_attempts_recorded"])
        for group in got["profiles"].values():
            self.assertEqual(group["status"]["no_record"],2967)
            self.assertEqual(group["results"]["primary"]["pooled"]["neither"],64)
            self.assertEqual(group["results"]["by_condition"]["code"]["assigned"],672)
            self.assertIsNone(group["results"]["by_condition"]["code"]["evaluation_usable"])
        with self.assertRaises(ValueError):
            ledger.validate(dict(known,reply='"A"'),self.one)

    def test_mixed_status_and_sequence(self):
        z = dict(line(self.next,4),reply="broken",reply_sha256=schedule.digest("broken"),input_tokens=2050)
        y = dict(line(self.other,3),returned_model="drift")
        got = ledger.recount(self.plan,[z,y])
        self.assertFalse(got["serial_prefix"])
        self.assertFalse(got["eligible_for_descriptive_comparison"])
        for key in ("invalid","unmatched_model","out_of_budget"):
            self.assertEqual(1,sum(g["status"][key] for g in got["profiles"].values()))

    def test_duplicate_keys_partial_line(self):
        for text in ('{"x":0,"x":1}', '{"x":NaN}'):
            with self.assertRaises(ValueError):
                ledger.strict(text)
        with TemporaryDirectory() as d:
            p = Path(d)/"lines"
            p.write_bytes(b'{"x":0}\n{}')
            with self.assertRaises(ValueError):
                list(read_jsonl(p))

    def test_request_separation(self):
        self.assertEqual(set(self.one["request"]),{"schema","options","prompt"})
        self.assertEqual(self.one["request"],self.other["request"])
        self.assertNotEqual(self.one["attempt_id"],self.other["attempt_id"])
        self.assertNotEqual(self.one["trial_id"],self.next["trial_id"])


class Decision(unittest.TestCase):
    def test_always_same(self):
        answer = {r["trial_id"]:'"B"' for t,c,r in schedule.roster()}
        result = grade.score(answer)
        self.assertFalse(result["passes_all_four_margins"])
        self.assertEqual(64,result["primary"]["pooled"]["neither"])
        self.assertTrue(all(a=={"assigned":112,"correct":56} for a in result["margins"].values()))
        for v in ("code","table"):
            self.assertEqual(896,result["by_condition"][v]["weighted_success"]["denominator"])

    def test_text_only(self):
        out = {}
        for t,c,r in schedule.roster():
            losses = reader.solve(r["prompt"])
            out[r["trial_id"]] = json.dumps(min(losses,key=losses.get))
        result = grade.score(out)
        self.assertTrue(result["passes_all_four_margins"])
        self.assertEqual(64,result["primary"]["pooled"]["both"])
        for v in result["by_condition"].values():
            self.assertEqual(v["assigned"],v["optimal"])
        self.assertEqual(0,result["by_condition"]["ask_24_of_40"]["asked"])
        a,b = (result["by_observation"][arm] for arm in ("code","table"))
        for key in ("distinct_flips","distinct_other","shared_flips","shared_other"):
            for rule in ("fixed","informed","keep","switch"):
                self.assertEqual(a[key][rule],b[key][rule])
            if key=="distinct_flips":
                self.assertLess(a[key]["informed"]["numerator"],a[key]["fixed"]["numerator"])
                self.assertEqual(a[key]["informed"],a[key]["evaluation"])
            else:
                self.assertEqual(a[key]["informed"],a[key]["fixed"])

    def test_invisible_sides(self):
        case = next(x for x in schedule.frame() if x["package"]=="msgpack")
        j = next(i for i,p in enumerate(case["results"]) if p[0]==p[1])
        t = schedule.Trial(case["key"],"code",j,0,9,-1,0,0,0)
        self.assertEqual(5,grade.posterior(case,t))
        with self.assertRaises(ValueError):
            grade.posterior(case,replace(t,display=1))
        self.assertEqual(grade.losses(case,t),grade.losses(case,replace(t,rate=1)))
        with self.assertRaises(ValueError):
            grade.use(case,t,"Q")

    def test_equivalence_and_evaluation_separation(self):
        t,c,r = next((t,c,r) for t,c,r in schedule.roster() if t.arm=="code" and grade.decisive(c,t))
        a = schedule.prompt(c,t)
        b = schedule.prompt(c,replace(t,invert=1-t.invert))
        self.assertEqual(a.replace("==","!="),b.replace("==","!="))
        self.assertNotEqual(reader.solve(a),reader.solve(b))
        self.assertEqual(grade.losses(c,t),grade.losses(c,replace(t,arm="table")))
        panel = [dict(available=["m","m"],expected=["m","m"])]*4
        self.assertEqual(0,grade.test_loss(c,t,"A",panel))
        self.assertEqual(40,grade.test_loss(c,t,None,panel))
        self.assertEqual(a,schedule.prompt(dict(c,secret_evaluation="must not appear"),t))

    def test_mismatched_denominator(self):
        with self.assertRaises(ValueError):
            grade.compare({("x","y"):{"code":{},"table":{}}})

    def test_example_power(self):
        self.assertEqual(chance(3,100,0,20),0)
        self.assertEqual(chance(6,100,0,20),1)
        self.assertEqual(chance(6,100,0,40),0)
        self.assertEqual(chance(7,100,0,40),1)
        self.assertEqual(chance(7,100,50,40),1/128)
        for n in (0,1,5,10,50,100):
            self.assertLessEqual(chance(n,50,25,40),0.025)
            self.assertAlmostEqual(chance(n,60,10),chance(n,40,10))
