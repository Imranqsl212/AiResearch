"""SYNTHETIC DATA. Replay saved observations and verify adverse joins."""
from copy import deepcopy
from dataclasses import replace
from itertools import product
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import joined as j
sys.path.pop(0)


class Joined(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = j.prepare()
        cls.saved = j.receipts()
        cls.rows,cls.truth = j.execution_rows(cls.plan,cls.saved)
        cls.d = j.audit()

    def test_full_projection_and_stable_seals(self):
        self.assertEqual((self.d["tasks"],self.d["conditions"],self.d["executions"]),(12,96,48))
        self.assertEqual(self.d["domain"],"SYNTHETIC DATA")
        self.assertEqual((self.d["groups"],self.d["groups_with_equal_views"]),(12,11))
        self.assertEqual(self.d["equal_view_groups"],[["duplicate","plain"]])
        self.assertEqual(len(self.rows),48)
        self.assertEqual(self.d["patterns"]["meter-A"]["seal"],
                         "353bd26f9f2b5ade76a0a63aef670bbf66c92871faad32f26d63775cb7cb7d64")
        self.assertEqual(self.d["patterns"]["meter-adopt"]["seal"],
                         "e121ab065747a372a221adf6661638fc4c8aa0f1adf1d234151b402fa4dfb834")

    def test_all_scores_from_expected_events(self):
        pairs = self.d["verdicts"]
        self.assertEqual(len(pairs),12)
        expected = {"pass":0,"assertion":1,"exception":1,"resource":None,"uncertain":None}
        for name,pair in pairs.items():
            self.assertEqual(pair,tuple(expected[x] for x in j.cases.CASES[name].expected))
        self.assertEqual(self.d["patterns"]["meter-A"]["gain"],["0","0"])
        adopt = self.d["patterns"]["meter-adopt"]
        self.assertEqual(adopt["gain"],["0","1/3"])
        totals = dict(changed_same_verdict=0,changed_different_verdict=0,
                      equal_same_verdict=0,equal_different_verdict=0,unresolved=0)
        for name,record in self.saved.items():
            a,b = [r["observation"] for r in record["runs"][:2]]
            p,m = pairs[name]
            key = "unresolved" if None in (p,m) else (
                ("changed" if a!=b else "equal")+("_same_verdict" if p==m else "_different_verdict"))
            totals[key] += 4
        self.assertEqual(totals,adopt["observed"])

    def test_compare_visible_bytes_with_hidden_verdicts(self):
        aliases = ("plain","duplicate")
        one,two = [j.cases.CASES[n] for n in aliases]
        self.assertEqual(one.files()["previous"],two.files()["previous"])
        self.assertNotEqual(one.files()["merged"],two.files()["merged"])
        self.assertNotEqual(one.test,two.test)
        by_name = {s.uid.split(".")[1]+"."+s.uid[-2:]:{}
                   for s in self.plan.slots}
        for s in self.plan.slots:
            code,key = s.uid.split(".",1)
            if self.plan.names[code] in aliases:
                by_name[key][self.plan.names[code]] = s.body
        self.assertEqual(len(by_name),8)
        for key,data in by_name.items():
            self.assertEqual(data["plain"],data["duplicate"])
            obj = json.loads(data["plain"])["messages"]
            self.assertEqual(len(obj),1)
            prompt = json.loads(obj[0]["content"].removeprefix(j.protocol.PROMPT))
            self.assertEqual(prompt["issue"] is None, key.startswith("withheld"))
            for candidate in prompt["candidates"]:
                # Identify the actual file directly from the rendered code.
                k = int("x + 1" in candidate["source"])
                self.assertEqual(k,j.action(SimpleNamespace(uid="ignored."+key),candidate["label"]))
                self.assertEqual(sum(self.d["verdicts"][n][k] for n in aliases),1)

    def test_enumerate_consistent_letters(self):
        # Separately find the best file for each unique body by trying its
        # two labels. Enumerate all 16 joint policies on the repeated bodies.
        for arm in ("shown","withheld"):
            repeated = {}
            singles = []
            groups = {}
            for slot in self.plan.slots:
                code,mode,_ = slot.uid.split(".")
                if mode!=arm:
                    continue
                text = json.loads(slot.body)["messages"][0]["content"]
                files = json.loads(text.removeprefix(j.protocol.PROMPT))["candidates"]
                index = {r["label"]:int("x + 1" in r["source"]) for r in files}
                groups.setdefault(slot.body,[]).append((code,index))
            for key,group in groups.items():
                if len(group)>1:
                    repeated[key]=group
                else:
                    singles.append(group[0][0])
            self.assertEqual((len(singles),len(repeated)),(40,4))
            self.assertEqual(len(list(j.completions(self.truth))),16)
            for state in j.completions(self.truth):
                best_unique = sum(min(state[code]) for code in singles)
                attain = set()
                for labels in product("AB",repeat=4):
                    failures = sum(state[code][idx[x]] for x,group in zip(labels,repeated.values(),strict=True)
                                   for code,idx in group)
                    attain.add(best_unique+failures)
                self.assertEqual(attain,{8})
                self.assertEqual(j.floor([s for s in self.plan.slots if "."+arm+"." in s.uid],state),(4,8))

    def test_punctuation_does_not_change_underlying_tests(self):
        before = self.d["failures"]
        after = self.d["punctuation_only"]
        self.assertEqual(before["shown"],before["withheld"])
        self.assertEqual(after["withheld"],before["withheld"])
        self.assertEqual(after["shown"],dict(positions=48,distinct=48,repeated=0,completions=16,
                                             separate=(4,4),shared=(4,4),excess=(0,0)))

    def test_disallow_stale_plan(self):
        bad = deepcopy(self.plan)
        code = next(iter(bad.names))
        bad.tests[code]["primary"]["assert_line"] += 1
        body = self.plan.slots[0]
        changed = replace(self.plan,slots=(replace(body,body=body.body+b" "),*self.plan.slots[1:]))
        crossed = replace(self.plan,checks=self.plan.checks[::-1])
        for other in (bad,changed,crossed):
            with self.assertRaises(ValueError):
                j.answers(other,"meter-A")
        with self.assertRaises(ValueError):
            j.answers(self.plan,"ARCHIVAL STUDY")

    def test_require_full_receipt(self):
        for fault in ("missing","uid","domain","status"):
            saved = deepcopy(self.saved)
            runs = saved["plain"]["runs"]
            if fault=="missing":
                runs.pop()
            elif fault=="uid":
                runs[0]["chosen"] = "wrong"
            elif fault=="domain":
                runs[0]["domain"] = "ARCHIVAL STUDY"
            else:
                runs[0]["status"] = "pass"
            with self.assertRaises(ValueError):
                j.execution_rows(self.plan,saved)

    def test_misjoining_identical_requests_preserves_aggregate(self):
        # Exchanging the two tests in a sum can leave it unchanged. Challenge
        # the fully identified records, even if the scalar would be unchanged.
        a,b = [next(c for c,n in self.plan.names.items() if n==key) for key in ("plain","duplicate")]
        moved = deepcopy(self.truth)
        moved[a],moved[b] = moved[b],moved[a]
        def result(t):
            return sum(t[k][0]-t[k][1] for k in (a,b))
        self.assertEqual(result(moved),result(self.truth))
        self.assertNotEqual(moved,self.truth)
        with self.assertRaises(ValueError):
            j.replay(self.plan,"meter-adopt",self.rows,moved)
        rows = deepcopy(self.rows)
        left,right = [next(r for r in rows if r["uid"]==c+".primary.0") for c in (a,b)]
        left["proof"],right["proof"] = right["proof"],left["proof"]
        with self.assertRaises(ValueError):
            j.replay(self.plan,"meter-adopt",rows,self.truth)


if __name__=="__main__":
    unittest.main()
