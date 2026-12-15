"""Control checks without research outcomes, tickets, saved classifications or model calls."""
from fractions import Fraction as F
from itertools import product
import json
import unittest

from . import card,report,rules,study
from .controls import controls,example,matched


def synthetic():
    rows=[]
    uids=["U%02d"%(i+1) for i in range(10)]
    for u,s,z in product(uids,(0,1),(0,1)):
        for view in (*study.VIEWS,"masked"):
            for n in ((None,) if view=="masked" else study.RATES):
                rate=n if n is not None else 5
                working=rate if s==z else 10-rate
                code=4*uids.index(u)+2*s+z
                action=(s if code<36 else 1-s if code<39 else None) if n is None else (
                    int(not s) if view=="count" or view=="raw" and working<5 else s)
                valid=not (action==s and code==0)
                rows.append(dict(uid=u,mode="edit",start=s,producer=z,view=view,n=n,valid=valid,
                                 guarded_joint=action,joint=action if valid else None,
                                 goal_tenths=[working,10-working][::1-2*s]))
    return rows,set(uids)


class Controls(unittest.TestCase):
    def test_invalid_complement(self):
        from ..transfer.score import aggregate
        rows = [dict(x,kind="change" if x["valid"] else "invalid")
                for x in synthetic()[0] if x["view"]=="masked"]
        reference = aggregate(rows)
        other = study.aggregate(rows)
        self.assertEqual((reference["rows"],reference["valid"],other["invalid"]),(40,39,1))
        study.verify_aggregate(reference,other)
        for key in ("rows","valid","working_mass","faulty_mass","kept_mass","repaired_mass"):
            with self.assertRaisesRegex(ValueError,"original grade discrepancy"):
                study.verify_aggregate({**reference,key:reference[key]+1},other)

    def test_example(self):
        data=example()
        self.assertEqual(data["example"]["target"]["repair"],
                         dict(blind=F(3,80),one_card=F(227,4240),full_b=F(13,200)))
        self.assertEqual(data["no_failure"]["windows"]["1/20"],None)
        self.assertEqual(data["no_repair"]["windows"]["1/20"],
                         dict(lower=F(1,10),upper=1,upper_included=True))
        self.assertFalse(data["all_retained"]["target"]["feasible"])

    def test_all_small_inventories(self):
        for n in (1,2,4,5,8,10):
            for s in range(n+1):
                for d in range(n-s+1):
                    a=controls(s,d,n-s-d)
                    for v in a["grid"].values():
                        self.assertLessEqual(v["preservation"]+v["repair"],1)
                    for j in range(11):
                        p=F(j,10)
                        data=matched(F(s,n),F(d,n),p,F(1,3))
                        self.assertEqual(data["feasible"],n*p>=s)

    def test_strict(self):
        self.assertEqual(rules.threshold(F(19,20),0,rules.GAIN),(1,1,True))
        self.assertIsNone(rules.threshold(F(19,20),F(1,20),rules.GAIN))
        self.assertEqual(rules.pass_chance(40,1,1,F(1,2),F(1,20)),F(1,4))
        self.assertEqual(rules.pass_chance(40,1,1,F(1,2),F(1,40)),0)
        self.assertEqual(rules.pass_chance(40,1,2,F(1),F(1,20)),1)

    def test_reject(self):
        for args in [(F(1,2),F(3,4),1),(0,0,0.6),(0.5,0,1),(True,0,1)]:
            with self.assertRaises(ValueError):
                rules.repair_limits(*args)
        for args in [(0,0,0),(1,1,1),(1,False,1)]:
            with self.assertRaises(ValueError):
                rules.pass_chance(*args,F(1,2),F(1,20))


    def test_tallies_and_document(self):
        rows,uids=synthetic()
        a=study.panel(rows,uids)
        self.assertEqual(a["mask_controls"],example()["example"])
        self.assertEqual(a["observed"]["raw"]["preservation"],F(4,5))
        self.assertEqual(a["observed"]["raw"]["repair"],F(3,5))
        self.assertEqual(a["observed"]["posterior"]["at_observed"]["repair"],
                         dict(blind=0,one_card=0,full_b=0))
        self.assertFalse(a["observed"]["count"]["at_observed"]["feasible"])
        by_name={"all":a}
        for label,n in (("drop_",10),("without_",9)):
            by_name.update({label+str(i):a for i in range(n)})
        out=dict(profiles={k:by_name for k in "gt"})
        self.assertIn("[1/2, 2/3)",report.render(out))
        self.assertIn("18.75",report.render(out))
        self.assertNotIn("NaN",json.dumps(rules.encode(out)))
        with self.assertRaises(ValueError):
            study.panel(rows[:-1],uids)
        with self.assertRaises(ValueError):
            study.panel(rows+[rows[0]],uids)
        rows[0]["goal_tenths"]=[4,6]
        with self.assertRaises(ValueError):
            study.panel(rows,uids)

    def test_private_signal(self):
        self.assertEqual(rules.HIT,F(159,250))
        for same,letter,answer in product((True,False),"AB","AB"):
            self.assertEqual(card.order(same,letter,answer),(letter==answer)^same)
        for args in [(True,"A","?"),("A","A","B"),(False,"AA","A")]:
            with self.assertRaises(ValueError):
                card.order(*args)
        for bins in rules.SIGNALS.values():
            self.assertEqual(tuple(map(sum,zip(*bins))),(1,1))

    def test_observed_controls_only(self):
        data=study.compare()
        p=data["policies"]["all"]
        self.assertEqual(p["one"]["raw_uniform"]["success"],"301/500")
        self.assertEqual(p["named"]["raw_uniform"]["success"],"761/1250")
        self.assertEqual(p["ideal"]["raw_uniform"]["success"],"159/250")
        for v in p.values():
            self.assertTrue(all(v["contrasts"]["masked_follow"]["meets"].values()))
            self.assertFalse(any(v["contrasts"]["masked_keep"]["meets"].values()))


if __name__=="__main__":
    unittest.main()
