"""Only text, authored examples and saved data. No evaluation in this test."""
from copy import deepcopy
from unittest import TestCase
from unittest.mock import patch
import gzip
import json

from . import study as s


class ImportTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.extra = s.reference.verified()
        cls.raw = s.grade.unseal(gzip.decompress(s.RECEIPT.read_bytes()))
        cls.binding,assignments = s.primary(s.ROOT)
        cls.candidates = list(s.offers(assignments))
        cls.binary = cls.binding["t"]["binary"]

    def reconstruct(self,raw):
        return s.summarize(self.candidates,self.extra,s.grade.Bank(self.binary,entries=raw))

    def test_control(self):
        code = 'import a from "abc";\n\nexport async function transform(x) {\n  return a(x)\n}\n'
        body = code.split("\n\n")[1]
        self.assertEqual(s.prefix(code,body),code)
        self.assertIsNone(s.prefix(code,code))
        self.assertIsNone(s.prefix(code,None))
        self.assertIsNone(s.prefix(code,"\n"+body))
        self.assertIsNone(s.prefix(code,"export function transform(x) {\n}\n"))
        with self.assertRaises(ValueError):
            s.prefix(body,body)

    def test_keys(self):
        d = self.raw["entries"]
        with self.assertRaises(ValueError):
            self.reconstruct({**d,"unused":{"status":"timeout"}})
        with self.assertRaises(ValueError):
            self.reconstruct(dict(list(d.items())[1:]))
        key = next(iter(d))
        with self.assertRaises(ValueError):
            self.reconstruct({**d,key:{"status":"ok"}})
        x = deepcopy(d)
        x[key] = {"status":"exception"}
        try:
            results = self.reconstruct(x)
        except ValueError:
            return
        self.assertNotEqual(results[1],self.raw["trials"])

    def test_all_records(self):
        with patch.object(s.js_grading,"execute",side_effect=AssertionError("no candidate execution")):
            report = s.run()
        self.assertEqual(report["executions"],45)
        self.assertTrue(all(r["status"]=="ok" for r in self.raw["entries"].values()))
        self.assertEqual(len(self.candidates),560)
        self.assertEqual(len({code for _,code in self.candidates if code}),5)
        self.assertEqual(self.binding,self.raw["binding"])
        self.assertEqual(self.reconstruct(self.raw["entries"]),(report,self.raw["trials"]))
        for item,src in self.candidates:
            self.assertEqual(src is not None,item["joint"] is None)
            if src is None:
                continue
            self.assertEqual(item["profile"],"t")
            self.assertEqual(item["status"],8*["exception"])
            trial = self.raw["trials"][item["trial_id"]]
            self.assertEqual(trial["source"],s.digest(src))
            self.assertEqual(trial["status"],9*["ok"])
            self.assertEqual(trial["mode"],trial["extended"])
            if item["uid"]=="C23":
                self.assertEqual(trial["matches"],[3,3])
                self.assertIsNone(trial["mode"])
            else:
                self.assertIn(trial["literal"],[0,1])

    def test_three_behaviors(self):
        code = next(f for r,f in self.candidates if r["uid"]=="C23" and f)
        x,targets = s.suite("C23",self.extra)[0]
        self.assertEqual(x,{"hue":["red","tan"]})
        key = s.grade.key_for(s.js_grading.runner_digest(),self.binary,"C23",code,x)
        result = self.raw["entries"][key]["output"]
        self.assertEqual(result,"hue%5B%5D=red&hue%5B%5D=tan")
        self.assertEqual(targets,["hue=red&hue=tan","hue%5B0%5D=red&hue%5B1%5D=tan"])

    def test_balance(self):
        d = json.loads(s.REPORT.read_bytes())["profiles"]
        for p in ("t","g"):
            q = d[p]
            for subset in ("views","tasks"):
                for side in ("joint","restored","fallback"):
                    sums = [sum(a) for a in zip(*(r[side] for r in q[subset].values()))]
                    self.assertEqual(q["all"][side],sums)
            self.assertEqual(q["all"]["n"],280)
        self.assertEqual(d["g"]["all"]["wrapped"],0)
        self.assertEqual(d["t"]["all"]["wrapped"],66)
        for uid,row in d["t"]["tasks"].items():
            diff = sum(row["fallback"])-sum(row["restored"])
            self.assertEqual(diff,100 if uid=="C23" else 0)
        self.assertEqual([sum(d["t"]["all"][x]) for x in ("joint","restored","fallback")],
                         [1092,1322,1422])
        self.assertEqual(d["t"]["views"]["confirmed"]["restored"],[150,140])
