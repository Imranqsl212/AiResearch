"""Test the viewer only with constructed replies and known reference checks."""
from copy import deepcopy
import json
import unittest
from . import build as b


class Viewer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sample=b.assemble(True)

    def test_all_queries(self):
        data=self.sample
        self.assertTrue(data["example"])
        self.assertEqual(data["n"],4320)
        self.assertEqual(len(data["tests"]),40)
        self.assertEqual(len(data["clues"]),720)
        for p in ("t","g"):
            summary=data["experiments"][p]["totals"]
            self.assertEqual(len(summary),30)
            for mode in ["pair","one","edit"]:
                self.assertEqual(sum(summary[mode+"-strict-"+k]["rows"] for k in
                                     ("raw","masked","posterior","count","confirmed")),720)
                for view,units in (("raw",1000),("masked",200),("confirmed",400)):
                    a,c=[summary[mode+"-"+k+"-"+view] for k in ("guarded","strict")]
                    self.assertEqual((a["working_mass"],c["faulty_mass"]),(units,units))
                    self.assertGreater(a["kept_mass"],c["kept_mass"])
                    self.assertEqual(a["repaired_mass"],c["repaired_mass"])

    def test_text(self):
        content=["</script><img>","&\u2028","x\r\ny",chr(0),"\u2029<"]
        text=b.safe(content)
        self.assertEqual(json.loads(text),content)
        self.assertFalse(set("<>&\u2028\u2029").intersection(text))
        html=b.render(self.sample)
        self.assertEqual(html.count(b"</script>"),2)
        self.assertNotIn(b"<p>Untrusted response</p>",html)

    def test_two_hundred(self):
        summary=self.sample["experiments"]["t"]["totals"]
        comparison={}
        for key,block in summary.items():
            mode,rule,view=key.split("-")
            comparison.setdefault(mode,{}).setdefault(rule,{})[view]=deepcopy(block)
        b.agreement(summary,comparison)
        comparison["edit"]["guarded"]["raw"]["rows"]-=1
        with self.assertRaisesRegex(ValueError,"viewer total"):
            b.agreement(summary,comparison)

    def test_case(self):
        data=self.sample
        for key,v in data["tests"].items():
            uid=key[:3]
            checks=data["projects"][uid]["calls"]
            returned=v["output"]
            self.assertEqual(len(returned),37 if uid in ("U01","U02") else 63)
            for side in (0,1):
                bad=[i for i,(r,c) in enumerate(zip(returned,checks,strict=True))
                     if r!=["ok",c["expects"][side]]]
                self.assertEqual(v["errors"][side],bad)
        for p in data["experiments"].values():
            for g in p["groups"].values():
                h=data["heads"][g["context"]]
                for mode,answer in g["replies"].items():
                    prompt=h["pair" if mode=="pair" else "one"]+data["clues"][g["context"]+"-"+str(g["arm"])]+data["tails"][mode]
                    self.assertEqual(b.digest(prompt),answer["prompt"])
                    self.assertEqual(b.digest(data["answers"][answer["response"]]),answer["response"])
