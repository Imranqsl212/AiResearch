"""Cost and action checks against the independent client enumeration."""
from fractions import Fraction as F
import unittest
from unittest.mock import patch

from .values import fees, load
from .compose import initials
from ..supplement.questions import value


class Questions(unittest.TestCase):
    def test_independent_client_enumeration(self):
        audit = load("shadow_audit/results.json")
        supplement = [x["data"][1:] for x in value().blocks if x["kind"] == "table"]
        rows = fees()["rows"][1:]
        self.assertEqual(len(rows), 4)
        self.assertEqual([r[:2] for r in rows],
                         [[m,a] for m in ("Qwen3","Granite") for a in ("Ideal","Files")])
        for i, r in enumerate(rows):
            s = audit["profiles"]["tg"[i//2]]["standard"]
            den = audit["tenths_per_point"]*s["rows"]
            x = s["full"][("perfect","implemented")[i%2]]
            gross = [F(x["gross_"+t],den) for t in ("preserved","repaired")]
            fee = F(s["observed"]["fees"],s["rows"])
            want = [*gross,fee,F(x["net_tenths"],den)]
            self.assertEqual(sum(gross)-fee,want[-1])
            self.assertEqual(list(map(F,r[2:])),want)
            self.assertEqual(supplement[0][i][3:],r[2:])
        self.assertEqual(len(supplement[1]),10)
        for row in supplement[1]:
            a,b,c,d = map(F,row[1:])
            self.assertTrue(a>0>b and c>0>d)

    def test_detect_tampering(self):
        for key in ("orders","kept","loss","fee","saved"):
            data = load("fee_value/results.json")
            pair = data["profiles"]["g"]["standard"]["implementation"]
            pair["results"]["matched"][key] += 1
            with patch(__package__+".values.load",return_value=data):
                with self.assertRaisesRegex(ValueError, "order rate|fee identity"):
                    fees()

    def test_joint_mass(self):
        # Enumerate true state, independent guess, on-time answer and three ticket outcomes.
        for w in map(F,("0",".1",".4",".5",".6",".9","1")):
            for a in map(F,("0",".8","1")):
                for u,d in ((0,0),(1,0),(0,1),(F(1,5),F(1,3))):
                    for M,G in ((1,1),(2,7),(7,2)):
                        c = F(1,5)
                        delta = -c
                        paid = coin = 0
                        for bad,t in enumerate((w,1-w)):
                            for guess,s in enumerate((w,1-w)):
                                # Timeout always retains in this coupling.
                                paid += a*t*s*bad
                                coin += a*t*s*guess
                                cost = -M*d if bad else G*(1-u)
                                delta += a*t*s*(guess-bad)*cost
                        self.assertEqual(paid,coin)
                        self.assertEqual(delta,a*w*(1-w)*(M*d+G*(1-u))-c)

    def test_bibliography(self):
        self.assertEqual(initials("Benjamin Van Roy"),"B. Van Roy")
