"""Reconcile retrospective counts with the tables, exact laws and direct costs."""
from fractions import Fraction as F
import json
from pathlib import Path
from unittest import TestCase

from . import edit, history

HERE = Path(__file__).parent


class FinalCounts(TestCase):
    def test_history(self):
        h = history.compute()
        self.assertEqual(h,json.loads((HERE/"history.json").read_text()))
        rows = (HERE.parent/"article/blind.md").read_text().splitlines()
        rows = [s.split("|")[1:-1] for s in rows if "| Same request and display |" in s]
        self.assertEqual(len(rows),4)
        for name,_,n,c1,c9,o1,o9,interval in rows:
            z = h["same_request_and_display"][name.strip().replace(" ","_")]
            self.assertEqual(int(n),z["sets"])
            self.assertEqual([int(x) for x in (c1,c9,o1,o9)],
                             [z["followed"][a] for a in ("C1","C9","O1","O9")])
            a,b = z["api_and_pattern"]["interval95_pp"]
            self.assertEqual(interval.strip(),f'{z["estimate_pp"]:+.1f} [{a:+.1f}, {b:+.1f}]')
            for law,count in (("api_only",6912),("api_and_pattern",4)):
                freq = z[law]["numerator_frequencies"]
                self.assertEqual(sum(freq.values()),count)
                total = sum(map(int,(c9,o1)))-sum(map(int,(c1,o9)))
                self.assertEqual(sum(int(k)*v for k,v in freq.items()),total*count)
        for key,groups,limit in (("drop_requested_and_executed",16,4),("drop_executed",180,52)):
            self.assertEqual(h[key],dict(residual_prompts=groups,control_numerator=0,
                                         min_numerator=-limit,max_numerator=limit))

    @classmethod
    def setUpClass(cls):
        cls.data = edit.compute()

    def test_edit(self):
        self.assertEqual(self.data,json.loads((HERE/"edit.json").read_text()))
        for k,changed,ceiling,score in (("t",[20,2],44,50),("g",[9,0],40,45)):
            y = self.data[k]["python"]
            self.assertEqual([y[a]["one_changed"] for a in "AB"],changed)
            self.assertEqual(y["all"]["tool_total"],score)
            self.assertEqual(y["all"]["ceiling"],ceiling)
            self.assertEqual(y["strict_changed"],[])
            self.assertEqual({u for u,_,_ in y["guarded_changed"]},{"U05"} if k=="t" else set())
            self.assertEqual(y["release"]["tool_total"],8)
            self.assertEqual(y["release"]["surplus"],0)
            for split in (("A","B"),("release","default"),[f"U{i:02}" for i in range(1,11)]):
                for field,value in y["all"].items():
                    self.assertEqual(sum(y[g][field] for g in split),value)
            js = self.data[k]["javascript"]
            self.assertEqual([js[letter+"_one"]["gain"] for letter in "AB"],
                             [1,23] if k=="t" else [-1,10])

    def test_project_gains(self):
        gains = {p:[z["python"][f"U{i:02}"]["surplus"] for i in range(1,11)]
                 for p,z in self.data.items()}
        self.assertEqual(gains["t"],[0,0,0,2,2,2,1,0,0,-1])
        self.assertEqual(gains["g"],[0,0,2,0,0,0,0,1,2,0])
        self.assertFalse(any(x>0 and y>0 for x,y in zip(gains["t"],gains["g"])))
        article = (HERE.parent/"article/blind.md").read_text()
        self.assertIn("U04–U07 for Qwen3 and U03, U08 and U09 for Granite",article)
        self.assertIn("Qwen3 loses on U10",article)
        self.assertIn("[−11.1, +44.4] for Luna low and [+72.2, +127.8] for Luna high",article)

    def test_ask(self):
        for k in "tg":
            tickets = edit.read("ticket_audit/results.json")["profiles"][k]["tickets"]
            # Integrate disjoint successes of directed and independent switch orders.
            costs = []
            for t in tickets:
                if t["start"]==t["goal"]:
                    continue
                for r in map(lambda i:F(i,10),(1,4,5,6,9)):
                    correct = t["guarded"]==t["goal"]
                    damage = t["guarded"]!=t["start"]
                    directed = 80*r*correct
                    coin = 80*r*(r*correct-(1-r)*damage)
                    costs.append(directed-coin-20)
            m = self.data[k]["always_ask"]["mean"]
            self.assertEqual(F(str(m["delivered_net"])),sum(costs)/len(costs))
            self.assertEqual(m["perfect_net"],9.12)
            self.assertEqual(m["immediate_cost"],30)

    def test_menu(self):
        for k in "tg":
            x = self.data[k]["tiles"]
            self.assertEqual([x["always_a_correct"],x["always_a_violates"],x["first_feasible_correct"]],
                             [8,8,16])
            for key,n in x["both_correct"].items():
                self.assertEqual(n,int(k=="t" and key=="neutral_formats"))
        g = self.data["g"]["tiles"]
        self.assertEqual((g["neutral_a"],g["scope_a"],g["changed"],g["changed_to_a"]),(21,30,9,9))
