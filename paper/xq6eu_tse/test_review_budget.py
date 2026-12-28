"""Synthetic probability, ranking, acceptance and archive checks. No new measurements."""
from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_budget as independent
import review_budget as budget
from test_display_order import cases, example


def binary(client, nbad, nswap):
    groups = cases(client)
    if nbad+nswap > len(groups):
        raise ValueError("too many pairs")
    rows = []
    for i,g in enumerate(groups):
        best = int(g.p0 < 5)
        a = best ^ (i < nbad)
        b = a ^ (nbad <= i < nbad+nswap)
        rows.append(replace(g,shown=(a,b)))
    return rows


def synthetic_lane(client,pairs):
    outputs = [client.calibration,client.checks,*client.tests]
    ledger = {}
    for i,pair in enumerate(pairs):
        t = pair.task
        for which,a in enumerate(pair.shown):
            coord = t.pid,"posterior",t.flip,t.menu,t.obs,t.rate,which,-1
            ledger[coord] = a,2*i+which+1
    return client.pid,outputs,ledger


class Referral(unittest.TestCase):
    def test_full_and_empty_capacity(self):
        c = example()
        r = budget.stratum(c,cases(c))
        for policy in budget.ORDERS:
            keep,drop = r["0",policy],r["1",policy]
            self.assertEqual(keep["referred"],0)
            self.assertEqual(keep["accepted"],1)
            self.assertEqual(drop["accepted"],0)
            self.assertEqual(drop["silent"],0)
            self.assertEqual(drop["mismatch"],0)
            self.assertEqual(keep["second"],drop["second"])
            self.assertIsNone(budget.ratio(drop["silent"],drop["accepted"]))

    def test_noninformative_ties(self):
        c = example(shared=True,distinguish=3)
        rows = budget.stratum(c,cases(c))
        for cap in budget.CAPS:
            for rule in budget.ORDERS:
                v = rows[cap,rule]
                self.assertEqual(v["silent"],v["accepted"]/2)
                self.assertEqual(v["mismatch"],v["accepted"]*F(3,16))
        self.assertEqual(rows["threshold","below_half"]["referred"],0)

    def test_existing_check_identifies_request(self):
        c = example(checks=("raises:T","returns:x"))
        rows = budget.stratum(c,cases(c))
        self.assertGreater(rows["matched","disagree"]["referred"],0)
        for v in rows.values():
            self.assertEqual((v["mismatch"],v["silent"]),(0,0))

    def test_distinguishing_calls_required(self):
        c = example(distinguish=0)
        for v in budget.stratum(c,binary(c,6,7)).values():
            self.assertEqual((v["mismatch"],v["silent"]),(0,0))

    def test_disagreement_does_not_imply_target_error(self):
        c = example()
        r = budget.stratum(c,cases(c))
        self.assertEqual(r["0","uniform"]["mismatch"],F(1,2))
        self.assertEqual(r["matched","disagree"]["referred"],1)
        self.assertEqual(r["1/2","probability"]["mismatch"],F(1,20))
        self.assertEqual(r["1/2","disagree"]["mismatch"],F(1,4))
        self.assertEqual(r["replace","modal"]["mismatch"],F(1,10))

    def test_stable_incorrect_choices_can_pass(self):
        c = example(distinguish=1)
        r = budget.stratum(c,binary(c,16,0))
        v = r["matched","disagree"]
        self.assertEqual(v["referred"],0)
        self.assertEqual(v["mismatch"],F(9,80))
        self.assertEqual(v["silent"],F(9,10))
        self.assertEqual(r["threshold","below_half"]["accepted"],0)

    def test_all_sufficient_pair_counts(self):
        c = example(distinguish=5)
        for nbad in range(17):
            for nswap in range(17-nbad):
                pairs = binary(c,nbad,nswap)
                rows = budget.stratum(c,pairs)
                a,b = (rows["matched",r] for r in ("disagree","probability"))
                gap = F(4,5)*min(F(nbad,16),F(nswap,32))
                self.assertEqual(a["silent"]-b["silent"],gap)
                self.assertEqual(a["mismatch"]-b["mismatch"],gap*F(5,8))
                self.assertEqual(a["accepted"],b["accepted"])

    def test_tiny_batches_against_all_subsets(self):
        for n in range(1,7):
            for high in range(n+1):
                obs = [budget.Group(1 if i < high else 9,i%2==1) for i in range(n)]
                counts = Counter(obs)
                for amount in range(n+1):
                    p = budget.allocate(counts,"probability",F(amount))
                    result = sum((1-p[g])*(10-g.chosen) for g in obs)
                    exact = min(sum(10-g.chosen for g in subset)
                                for subset in combinations(obs,n-amount))
                    self.assertEqual(result,exact)

    def test_tie_breaks_ignore_status_in_one_answer_policy(self):
        a,b = budget.Group(1,False),budget.Group(1,True)
        for rule in ("uniform","probability"):
            alloc = budget.allocate({a:F(1,4),b:F(1,2)},rule,F(3,8))
            self.assertEqual(alloc,{a:F(1,2),b:F(1,2)})

    def test_no_pass(self):
        rows = budget.evaluate([budget.Outcome(budget.Group(1,True),False,5,F(1))])
        self.assertTrue(all(all(x==0 for x in v.values()) for v in rows.values()))

    def test_bad_capacity_or_ranking(self):
        d = {budget.Group(1,False):F(1,2)}
        for cap in (F(-1),F(3,4)):
            with self.assertRaises(ValueError):
                budget.allocate(d,"probability",cap)
        with self.assertRaises(ValueError):
            budget.allocate(d,"unknown",F(1,4))

    def test_missing_repeated_or_invalid_pair(self):
        c = example()
        a = cases(c)
        for rows in (a[:-1],a[:-1]+[a[0]],a[:-1]+[replace(a[-1],shown=(None,0))],
                     a[:-1]+[replace(a[-1],shown=(True,0))],a[:-1]+[replace(a[-1],p0=5)]):
            with self.assertRaises(ValueError):
                budget.stratum(c,rows)

    def test_finite_worlds_equal_closed_form(self):
        for shared,passed,dist in product((False,True),(False,True),(0,1,8)):
            c = example(shared,dist,("v","v" if passed else "u"))
            pairs = binary(c,3,4)
            paths = independent.population(*synthetic_lane(c,pairs))
            computed = budget.stratum(c,pairs)
            self.assertEqual(set(computed),set(independent.SETTINGS))
            for cap,rule in independent.SETTINGS:
                self.assertEqual(tuple(computed[cap,rule][k] for k in independent.VARS),
                                 independent.solve(*paths,cap,rule))

    def test_repeated_and_missing_position_caught_independently(self):
        c = example()
        pid,out,lane = synthetic_lane(c,cases(c))
        first,second = list(lane)[:2]
        lane[first] = lane[second]
        with self.assertRaisesRegex(ValueError,"repeated"):
            independent.population(pid,out,lane)
        del lane[first]
        with self.assertRaisesRegex(ValueError,"missing"):
            independent.population(pid,out,lane)

    def test_schema_and_duplicate_detection(self):
        with TemporaryDirectory() as temp:
            base = Path(temp)
            for s in ("id,value\np,4\np,4\n","id,value,x\np,4,a\n","id,value\np\n"):
                (base/"demo.csv").write_text(s)
                with self.assertRaises(ValueError):
                    independent.rows("demo",["value"],("id",),base)


if __name__ == "__main__":
    unittest.main()
