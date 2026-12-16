"""Table arithmetic at the endpoints of a deliberately artificial pilot."""
from copy import deepcopy
from fractions import Fraction as F
from unittest import TestCase

from .pilot import MODEL,UNITS,VIEWS,summary


def artificial():
    # Always switch on Masked. Change the first project to KEEP on all five Raw rows.
    def result(n,p):
        x = int(5*n*p)
        return dict(working_mass=5*n,faulty_mass=5*n,rows=n,
                    kept_mass=x,repaired_mass=5*n-x,preservation=float(p),repair=float(1-p),success=.5)
    level = {v:result(n,F(1,10) if v=="raw" else 0) for v,n in VIEWS.items()}
    projects = {u:{v:result(n//10,int(v=="raw" and u=="U01"))
                   for v,n in VIEWS.items()} for u in UNITS}
    points = {u:dict(preservation=int(u=="U01"),repair=-int(u=="U01")) for u in UNITS}
    entry = dict(guarded=level,by_project=projects,raw_minus_masked=dict(preservation=.10,repair=-.10),
                 sensitivity=dict(per_project=points))
    return dict(by_profile={k:dict(interfaces={m:deepcopy(entry) for m in ("pair","one","edit")})
                            for k in MODEL})


class Results(TestCase):
    def test_rate_and_file(self):
        rows,points = summary(artificial())
        self.assertEqual(rows[3],["Qwen3","Edit","0.0","100.0","10.0","90.0","+10.0","-10.0",
                                  "50.00","50.00","50.00","0","40"])
        for p in points.values():
            self.assertEqual(p,[(100,-100),*[(0,0)]*9,(10,-10)])

    def test_mass(self):
        for field in ("working_mass","kept_mass","rows","repaired_mass"):
            a = artificial()
            a["by_profile"]["t"]["interfaces"]["edit"]["guarded"]["raw"][field] += 1
            with self.assertRaises(ValueError):
                summary(a)
        a = artificial()
        a["by_profile"]["g"]["interfaces"]["edit"]["by_project"]["U01"]["raw"]["repair"] = 1
        with self.assertRaises(ValueError):
            summary(a)

    def test_claims_and_missing(self):
        from ..claims.register import Registry
        from ..claims.replacements import edit_claims
        from ..transfer.test_transfer import synthetic,policy
        from ..transfer.score import score
        good=score(synthetic(policy))
        invalid=score(synthetic(lambda g:None,False))
        series=dict(by_profile=dict(t=good,g=invalid))

        def registry(data):
            r=Registry()
            r.data["transfer/results.json"]=data
            edit_claims(r)
            return r.items

        items=registry(series)
        self.assertIn("−",items["main_edit"]["scope"])
        self.assertIn("-20.0",items["main_edit"]["claim"])
        self.assertIn("+60.0",items["main_edit"]["claim"])
        self.assertIn("repaired 40 of 40",items["confirmed_t"]["claim"])
        self.assertIn("repaired 0 of 40",items["confirmed_g"]["claim"])
        self.assertIn("0.0 points",items["alternate_edit"]["claim"])
        self.assertEqual(len(items),8)
        invalid["interfaces"]["edit"]["strict"]["raw"]["kept_mass"]=1
        with self.assertRaisesRegex(ValueError,"fallback arithmetic"):
            registry(series)
