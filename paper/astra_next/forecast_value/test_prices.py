"""Checks on public rosters and constructed probabilities only."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
import unittest

from . import study as s


def row(b,raw,count,m=False,n=True):
    return dict(uid="test",b=b,raw=raw,count=count,raw_direct=m,count_direct=n)


class Prices(unittest.TestCase):
    def test_protocol(self):
        self.assertEqual(s.digest((s.HERE/"PROTOCOL.md").read_bytes()),s.SPEC)
        for k in ("g","t"):
            a=s.questions(k)
            self.assertEqual(len(a),200)
            keys=[i for r in a for v in s.TYPES for i in r[v]]
            self.assertEqual(len(set(keys)),800)

    def test_pair_must_be_exact(self):
        f=s.frozen(s.RUNS/"forecast_g")[1]
        d=s.frozen(s.RUNS/"transfer_g")[1]
        altered=deepcopy(f)
        altered[0]["prompt"]=" "+altered[0]["prompt"]
        with self.assertRaises(ValueError):
            s.join(altered,d)
        with self.assertRaises(ValueError):
            s.join(f[1:]+f[1:2],d)
        changed=deepcopy(f)
        changed[0]["meta"]["labels"]=changed[0]["meta"]["labels"][::-1]
        with self.assertRaises(ValueError):
            s.join(changed,d)

    def test_example(self):
        result=s.assess([row(4,1,5)])["common"]
        for v,loss in (("raw","33/100"),("count","1/4")):
            self.assertEqual(result["curves"][v]["Brier"],loss)
        change=result["raw_minus_count"]
        self.assertEqual(change["lengths"],dict(raw="1/10",count="3/10",tie="3/5"))
        self.assertEqual(change["equal_price"],"0")
        self.assertEqual(change["twice_area"],"2/25")
        self.assertFalse(change["Count_never_worse"])
        self.assertFalse(change["Raw_never_worse"])
        self.assertEqual(change["segments"][4]["right_limit"],"-1/10")
        self.assertEqual(result["menu"]["count"]["status"],{"tied_switch":1})

    def test_price_reversal_inside_interval(self):
        data=s.assess([row(1,0,10),row(4,0,10),row(9,5,5)])["fallback"]
        price=data["raw_minus_count"]
        self.assertEqual(price["segments"][2]["interior_zero"],"1/4")
        self.assertEqual(price["lengths"],dict(count="1/4",raw="3/4",tie="0"))
        self.assertEqual(price["at_one"],"0")
        self.assertEqual(data["curves"]["switch"]["at_one"],"8/15")
        self.assertEqual(data["curves"]["keep"]["at_one"],"0")

    def test_exact_integral(self):
        for k,f in product(range(11),repeat=2):
            block=s.curve([row(k,f,0)],"raw")
            self.assertEqual(F(block["Brier"]),F(k*(10-f)**2+(10-k)*f*f,1000))
            mirror=s.curve([row(10-k,10-f,10)],"raw")
            self.assertEqual(block["area"],mirror["area"])
            for j,pt in enumerate(block["segments"]):
                self.assertEqual(pt["switches"],int(f>j))
                self.assertEqual(pt["faulty"],pt["repairs"]+pt["miss"])
                self.assertEqual(pt["working"],pt["preserved"]+pt["regress"])
                for field,bound in (("left",j),("right_limit",j+1)):
                    value=(10-k)*bound if f>j else k*(10-bound)
                    self.assertEqual(F(pt[field]),F(value,100))

    def test_optimal_curve(self):
        values=[row(b,10-b,b) for b in range(11)]
        result=s.assess(values)["common"]
        self.assertTrue(result["raw_minus_count"]["Count_never_worse"])
        self.assertEqual(result["curves"]["count"],result["curves"]["oracle"])
        self.assertEqual(result["curves"]["oracle"]["excess_hundredths"],0)
        self.assertEqual(result["curves"]["half"]["Brier"],"1/4")

    def test_missing(self):
        rows=[row(9,None,6,True,None),row(4,9,None,False,None)]
        d=s.assess(rows)
        self.assertIsNone(d["common"])
        self.assertEqual(d["missing"],dict(count=1,raw=1))
        a=d["fallback"]
        self.assertEqual(a["curves"]["raw"]["segments"][0]["switches"],1)
        self.assertEqual(a["menu"]["count"]["status"],dict(missing_both=1,missing_direct=1))
        self.assertEqual(a["menu"]["raw"]["guarded_disagreement"],2)
        d=s.assess(rows+[row(5,5,5)])
        self.assertEqual(d["common_n"],1)
        self.assertEqual(d["common"]["menu"]["raw"]["status"],dict(tied_keep=1))
        self.assertEqual(d["common"]["raw_minus_count"]["lengths"]["tie"],"1")


    def test_second_reader(self):
        from .paired import match, second
        for a,b in product((None,0,3,5,9,10),repeat=2):
            vals=[row(6,a,b,None,True),row(1,b,a,False,None),row(5,None,2),row(4,6,4)]
            ref=[{v:(r["b"],r[v],r[v+"_direct"]) for v in s.TYPES} for r in vals]
            match(s.assess(vals),second.report(ref))
        bad=s.assess(vals)
        bad["fallback"]["curves"]["half"]["segments"][7]["left"]="6"
        with self.assertRaises(ValueError):
            match(bad,second.report(ref))
