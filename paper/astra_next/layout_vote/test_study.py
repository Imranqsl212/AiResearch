"""Synthetic decisions only, including complete reversal and a cancellation under voting."""
from copy import deepcopy
import unittest

from ..crossed import plan
from ..crossed.test_crossed import oracle, simulate
from . import study


def sample(items,fn):
    return [dict(r,output_tokens=2,microseconds=200) for r in simulate(items,fn)]


class TestVote(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = plan.plan("t")

    def problems(self,fn):
        r = sample(self.items,fn)
        return [p for p in study.collect(r)["raw"] if p.rates_conflict]

    def test_optimal(self):
        s = study.summary(sample(self.items,oracle))
        for arm in plan.ARMS:
            d = s[arm]
            self.assertEqual(d["all"]["expected_tenths"],128*9)
            self.assertEqual(d["twins"]["both_right"],32)
            self.assertEqual(d["twins"]["collisions"],[0,0,0])
            self.assertEqual(d["twins"]["each_layout"],[0]*8)
            self.assertEqual(d["conflict"]["cost"]["microseconds"],512*200)
            self.assertEqual(d["conflict"]["cost"]["output_tokens"],512*2)
            self.assertEqual(d["conflict"]["at_least"][8]["right"],64)
            self.assertEqual([t["min"] for t in d["agreement"]["curve"]],[64]*8)
        self.assertEqual(s["short"]["expected_tenths"],160)
        self.assertNotIn("right",s["neutral"])
        self.assertEqual(s["controls"]["keep_keep"],32)

    def test_reverse(self):
        p = self.problems(lambda m:oracle(m)^1)
        self.assertEqual(study.point(p)["wrong_unanimous"],64)
        report = study.twins(p)
        self.assertEqual(report["both_wrong"],32)
        self.assertEqual(report["ceilings"],[64,64,64])

    def test_letter_or_mode(self):
        for fn,keeps in ((lambda m:m["swap"],True),(lambda m:m["start"],False),
                         (lambda m:None,True)):
            p = self.problems(fn)
            y = study.census(p,True)
            self.assertEqual((y["right"],y["keep"],y["tie"]),(32,64,int(keeps)*64))
            self.assertEqual(y["fair_ties_twice"],64)
            self.assertEqual(study.twins(p)["collisions"],[32,32,32])
        self.assertEqual(y["none"],64)
        self.assertEqual(y["invalid"],512)

    def test_order_can_destroy_information_in_a_vote(self):
        p = self.problems(lambda m:oracle(m)^m["order"])
        r = study.twins(p)
        self.assertEqual(r["collisions"],[32,32,0])
        self.assertEqual(study.point(p)["tie"],64)
        self.assertEqual(study.all_subsets(p)[0]["min"],0)
        self.assertEqual(study.all_subsets(p)[0]["max"],64)

    def test_vote_can_gain(self):
        p = self.problems(lambda m:oracle(m)^int(m["order"]==m["swap"]==m["reverse"]==0))
        r = study.census(p,True)
        self.assertEqual(r["right"],64)
        self.assertEqual(r["curve"][0]["sum"],448)
        self.assertEqual(r["vs_one"],dict(gained=64,lost=0,pairs=512))
        self.assertEqual(r["at_least"][6]["n"],64)
        self.assertEqual(r["at_least"][7]["n"],0)

    def test_counts_can_be_more_informative_than_winner(self):
        def reply(m):
            return m["start"]^int(m["current"] and not (m["reverse"] or m["order"]))
        t = study.twins(self.problems(reply))
        self.assertEqual(t["collisions"],[32,0,0])
        self.assertEqual(t["ceilings"],[32,64,64])

    def test_invalids_and_ties(self):
        self.assertEqual(study.decide(1,(1,None,0)),(1,(1,1,1)))
        self.assertEqual(study.decide(0,(None,)*8),(0,(0,0,8)))
        self.assertEqual(study.decide(0,(None,)*7+(1,)),(1,(0,1,7)))
        def reply(m):
            return None if m["swap"] and m["order"] else oracle(m)^m["reverse"]
        d = study.census(self.problems(reply),True)
        self.assertEqual((d["invalid"],d["tie"],d["right"]),(128,64,32))
        self.assertEqual(d["at_least"][1]["n"],0)
        self.assertEqual(len(d["curve"]),8)

    def test_roster(self):
        rows = sample(self.items,oracle)
        with self.assertRaises(ValueError):
            study.collect(rows[1:])
        with self.assertRaises(ValueError):
            study.collect(rows+[deepcopy(rows[0])])
        rows[0]["labels"] = rows[0]["labels"][::-1]
        with self.assertRaises(ValueError):
            study.collect(rows)


if __name__=="__main__":
    unittest.main()
