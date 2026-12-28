"""Small exact cases, publication margins and a second S8 reader for code omission."""
from base64 import b64encode
from collections import Counter
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path
import sys
import unittest
import zlib

sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_xq6eu_brackets as shadow
import xq6eu_brackets as b
sys.path.pop(0)


def row(index,files,size=1):
    return b.Trial("p",str(index),"P00","stated",files,(index,index,index),
                   (size,9*size),size,size%2==1,30)


def direct(terms):
    """Explicit hypothetical decisions, with a charge only for temporary reversals."""
    best={}
    for choice in product((0,1),repeat=len(terms)):
        total=sum(v[j] for v,j in zip(terms,choice,strict=True))
        cost=sum(j and not v[2] for v,j in zip(terms,choice,strict=True))
        best[total]=min(best.get(total,len(terms)),cost)
    return best


class Synthetic(unittest.TestCase):
    def test_all_eight_patterns_and_nonletters(self):
        self.assertEqual(Counter(b.pattern(f) for f in product((0,1),repeat=3)),
                         Counter(dict.fromkeys(b.CLASSES,2)))
        for bad in ((0,0),(0,1,None),(0,False,1),(2,0,1),("A",1,1)):
            with self.assertRaises(ValueError):
                b.pattern(bad)

    def test_one_vs_two_clock_changes(self):
        same=row(1,(0,0,0))
        a=row(2,(1,1,0))
        b1=row(3,(1,0,0))
        self.assertEqual(b.boundaries([same])["minimum"],0)
        self.assertEqual(b.boundaries([a])["minimum"],1)
        self.assertEqual(b.boundaries([same,row(4,(1,0,1))])["minimum"],2)
        # These two one-step histories need not admit a single common cut.
        self.assertEqual(b.boundaries([a,row(1,b1.files)])["minimum"],2)
        self.assertEqual(b.boundaries([a,b1])["minimum"],1)
        with self.assertRaises(ValueError):
            b.boundaries([replace(a,positions=(2,2,0))])

    def test_repeated_choice_not_an_observed_counterfactual(self):
        entries=[row(1,(1,0,1),5),row(2,(0,0,1),7),row(3,(0,0,0),8)]
        self.assertEqual(b.bounds(entries,"calls")["restricted"],[5,12])
        self.assertEqual(b.bounds(entries,"calls")["unrestricted"],[0,20])
        self.assertEqual(b.bounds(entries,"switches")["restricted"],[1,2])
        self.assertEqual(b.bounds(entries,"masked_calls")["unrestricted"],[0,12])
        with self.assertRaises(ValueError):
            b.bounds(entries,"contrast")

    def test_every_small_panel_support_and_endpoints(self):
        items=list(product((0,1),repeat=3))
        for group in product(items,repeat=3):
            rows=[row(i+1,t,s) for i,(t,s) in enumerate(zip(group,(1,3,8),strict=True))]
            for metric in ("loss","switches","calls","masked_calls"):
                terms,scale=b.terms(rows,metric)
                result=b.bounds(rows,metric)
                explicit=direct(terms)
                self.assertEqual(explicit,b.min_cost(terms))
                self.assertEqual(explicit[0],result["exact_zero"])
                l,u=b.optimized(terms)
                for k,(x,y) in enumerate(zip(l,u,strict=True)):
                    allowed=[s for s,c in explicit.items() if c<=k]
                    self.assertEqual((x,y),(min(allowed),max(allowed)))
                shadow.verify_range([(Q(x)/scale,Q(y)/scale,free) for x,y,free in terms],result)

    def test_crossing_and_hitting_zero_differ(self):
        # In units of 8, two differences of +1. At the third item file 1
        # can add +3 or -3 depending on which file the evidence favors.
        items=[row(1,(1,0,1)),row(2,(1,0,1)),row(3,(0,0,0),3)]
        r=b.bounds(items,"loss")
        self.assertEqual((r["span_zero"],r["exact_zero"]),(2,2))
        # Only the -3 direction can take the total below zero in one step.
        items[-1]=replace(items[-1],loss=(27,3))
        options,_=b.terms(items,"loss")
        self.assertEqual({v//8 for v,c in direct(options).items() if c<=1},{-1,1,2})
        r=b.bounds(items,"loss")
        self.assertEqual((r["span_zero"],r["exact_zero"]),(1,2))

    def test_changing_menus_or_code_is_detectable(self):
        source="def f(x):\n    return x\n"
        msg="prompt\nCommon code with an explicit argument:\n"+source+"rest\nA: a"
        self.assertEqual(b.strip_code(msg,source),"prompt\nrest\nA: a")
        self.assertNotEqual(b.strip_code(msg,source),"prompt\nrest\nB: a")
        with self.assertRaises(ValueError):
            b.strip_code(msg,source+"pass")
        with self.assertRaises(ValueError):
            b.strip_code(msg+"\n"+msg,source)

    def test_opaque_notebook_bytes_and_wrong_variant(self):
        def sample(bundle):
            v=dict(inputs=["fabricated"],mode="repeat" if bundle else "main")
            outer=(dict(variants=[dict(mode="table"),v,dict(mode="value")]) if bundle else v)
            payload=b.wire(outer)
            part=b64encode(zlib.compress(payload)).decode()
            cell=dict(source=["    '"+part+"'\n"],outputs=[])
            raw=b.wire(dict(cells=[cell,cell,cell]))
            local=dict(count=1,study=b.sha(b.wire(v)),notebook=b.sha(raw),mode=v["mode"])
            if bundle:
                local.update(bundle=b.sha(payload))
            return raw,local
        for bundle in (False,True):
            raw,local=sample(bundle)
            self.assertEqual(b.upload(raw,local),["fabricated"])
            for change in (dict(count=2),dict(study="0"*64),dict(notebook="0"*64)):
                with self.assertRaises(ValueError):
                    b.upload(raw,dict(local,**change))


class Archive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows,check=b.load()
        if check is not None:
            raise AssertionError("unexpected private source")
        cls.report=b.summarize(cls.rows)
        cls.panel=cls.report["repeated"]["panel"]

    def test_plan_identity(self):
        path=b.HERE/"XQ6EU_BRACKETS.md"
        prior=path.read_bytes().split(b"\n## Observed trajectories",1)[0].rstrip()+b"\n"
        self.assertEqual(b.sha(prior),b.PLAN)

    def test_rendered_tables_match_every_numeric_cell(self):
        self.assertEqual(shadow.check_note(self.report),96)
        change=deepcopy(self.report)
        change["repeated"]["panel"]["arms"]["stated"]["returns"]["better"]+=1
        with self.assertRaisesRegex(ValueError,"printed table"):
            shadow.check_note(change)

    def test_second_path_and_all_three_periods(self):
        result=json.loads(json.dumps(self.report,default=str))
        self.assertEqual(shadow.verify(result),6228)
        self.assertEqual(len(self.rows),6228)
        self.assertEqual(sum(len(r.files)==3 for r in self.rows),1212)
        self.assertTrue(all(r.tokens_removed>0 for r in self.rows))
        self.assertEqual(self.panel["hidden_minus_stated"],[Q(25,144),Q(5,12),0])

    def test_controls_excluded_from_behavior_totals(self):
        t=self.panel["inference"]
        self.assertEqual(t["patterns"],dict(same=745,middle_only=172,early_only=3,late_only=4))
        self.assertEqual(t["calls_total"],7392)
        self.assertEqual(t["returns"],dict(n=172,calls=902,both=133,both_calls=644,
                                           better=72,worse=75,equal=25))
        self.assertEqual(sum(self.panel["arms"][a]["returns"]["n"] for a in b.DIRECT),33)
        self.assertEqual(t["calls"]["restricted"],[902,930])
        self.assertEqual(t["masked_calls"]["restricted"],[644,664])
        self.assertEqual(t["switches"]["restricted"],[172,179])
        self.assertEqual(t["switches"]["unrestricted"],[0,924])

    def test_accounting_each_physical_profile(self):
        for name,n in (("olmo",31),("rnj",113),("gemma",28)):
            t=self.report["repeated"][name]
            self.assertEqual(t["inference"]["returns"]["n"],n)
            self.assertEqual(t["boundaries"]["minimum"],2)
        self.assertEqual(self.panel["arms"]["stated"]["difference_pp"]["restricted"],[Q(5,24),Q(65,144)])
        self.assertEqual(self.panel["change_in_contrast_pp"]["restricted"],[-Q(65,144),-Q(5,24)])
        x=self.panel["arms"]["posterior"]["difference_pp"]
        self.assertEqual((x["span_zero"],x["exact_zero"]),(1,2))

    def test_reject_wrong_margins_and_claims(self):
        rows=[r for r in self.rows if len(r.files)==3]
        with self.assertRaises(ValueError):
            b.reconcile(self.rows,rows[:-1])
        for mutate in (
            lambda d:d["full_pair_only"]["stated"]["comparison"].update(changed=0),
            lambda d:d["repeated"]["gemma"]["arms"]["copy"]["patterns"].update(same=0),
            lambda d:d["repeated"]["gemma"]["inference"]["switches"].update(exact_zero=0),
            lambda d:d["repeated"]["gemma"]["boundaries"].update(cuts=[1,2])):
            copy=deepcopy(self.report)
            mutate(copy)
            with self.assertRaises(ValueError):
                shadow.verify(copy)


if __name__=="__main__":
    unittest.main()
