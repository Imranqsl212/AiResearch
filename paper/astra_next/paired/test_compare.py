"""Exercise matched and guarded accounting without opening any observed responses."""
from itertools import product
from unittest import TestCase

from ..consistency_edit.trace import goal
from ..transfer.score import score
from ..version_space.replay import edit
from ..extra_checks.study import profile_patch
from .compare import ARMS, IDS, MODES, CATEGORIES, classify, compare, join, verify


def grid():
    data = []
    for uid,s,p,(v,q,c),mode in product(IDS, (0,1), (0,1), ARMS, MODES):
        r = dict(uid=uid,start=s,producer=p,mode=mode,labels=["A","B"],
                 n=q,confirmation=c,view=v,valid=True,trial_id=str(len(data)))
        weights = goal(r)
        best = s if weights[s]>=5 else 1-s
        kind = "choice" if mode!="edit" else "keep" if best==s else "change"
        data.append(dict(r,kind=kind,goal_tenths=weights,guarded_joint=best,
                         primary=best, independent=best, complete=best,joint=best))
    return data


def mixed():
    data = grid()
    for i,r in enumerate(data):
        s = r["start"]
        if r["mode"]=="edit":
            k = CATEGORIES[i%7]
            y = {"invalid":None,"rejected":None,"keep":s,"same":s,
                 "rewrite":s,"switch":1-s,"neither":None}[k]
            valid = k not in ("invalid","rejected")
            r.update(valid=valid,joint=y,guarded_joint=y if valid else s,
                     kind="change" if k in ("rewrite","switch","neither") else k)
        elif i%11==0:
            r.update(valid=False,kind="invalid",joint=None,guarded_joint=s)
    return data


class Matched(TestCase):
    def test_optimal_and_ties(self):
        report = compare(grid(),[],[])
        m = report["all"]["views"]
        self.assertEqual(m["raw"]["matched"],{"SS":{"keep":120},"DD":{"switch":80}})
        self.assertEqual(m["raw"]["by_need"]["tie"],{"SS":{"keep":40}})
        self.assertEqual(m["confirmed"]["matched"],{"SS":{"keep":40},"DD":{"switch":40}})
        self.assertEqual(m["masked"]["matched"],{"SS":{"keep":40}})
        for key,n in (("all",10),("defaults",8),("releases",2),("omit_visible_doctests",8)):
            for view,p,r in (("raw",80,60),("posterior",80,60),("count",80,60),
                             ("masked",20,0),("confirmed",40,40)):
                for mode in MODES:
                    out = report[key]["views"][view]["interfaces"][mode]
                    self.assertEqual([out["preserved"],out["repaired"]],[p*n,r*n])

    def test_masked_reuse(self):
        change = compare(grid(),[],[])["all"]["transitions"]["raw"]
        self.assertEqual(change["masked_calls"],40)
        self.assertEqual(change["denominator"],1000)
        self.assertEqual(change["by_transition"]["keep_switch"],
                         dict(rows=80,working=200,faulty=600,preserved=-200,repaired=600))

    def test_fallback_has_no_switch_credit(self):
        data = grid()
        for r in data:
            r.update(kind="invalid",valid=False,joint=None,guarded_joint=r["start"])
        raw = compare(data,[],[])["all"]["views"]["raw"]
        self.assertEqual(raw["matched"],{"??":{"invalid":200}})
        x = raw["interfaces"]["edit"]
        self.assertEqual([x[k] for k in ("valid","preserved","repaired","fallback")],[0,1000,0,1000])

    def test_cannot_upgrade_or_lose_a_keep(self):
        for k,y in (("rejected",0),("same",1),("keep",None),("change",True),("invalid",None)):
            with self.assertRaises(ValueError):
                classify(dict(start=0,kind=k,joint=y,mode="edit",guarded_joint=0,valid=True))
        self.assertEqual(classify(dict(start=0,kind="change",joint=None,mode="edit",
                                       guarded_joint=None, valid=True)),"neither")

    def test_invalid_pairing(self):
        for update in (dict(n=True),dict(n=4),dict(confirmation=0),dict(goal_tenths=[5,5]),
                       dict(mode="one"),dict(guarded_joint=True),dict(labels=["B","A"]),
                       dict(trial_id="1")):
            data = grid()
            data[0].update(update)
            with self.assertRaises(ValueError):
                join(data)
        with self.assertRaises(ValueError):
            join(data[:-1])

    def test_secondary_union(self):
        data = grid()
        rows = [r for r in data if r["mode"]=="edit" and r["kind"]=="change"
                and r["uid"]=="U01" and r["view"]=="raw"]
        def fail(r,small):
            return dict(trial=r["trial_id"],side=r["joint"],uid="U01",failures=[dict(subset=small)])
        old = [fail(rows[0],True),fail(rows[1],False)]
        new = [dict(trial=r["trial_id"],target=r["joint"],uid="U01",passed=[False,True],in_68=i==0)
               for i,r in enumerate(rows[1:3])]
        result = compare(data,old,new)["all"]["views"]["raw"]["edit_grades"]
        self.assertEqual([result[k]["neither"] for k in
                          ("joint","plus13","plus68","plus3","plus71")],[0,1,2,2,3])
        for bad in (dict(in_68=False),dict(passed=[True,True]),dict(target=True),dict(uid="U02")):
            with self.assertRaises(ValueError):
                compare(data,old,[dict(new[0],**bad)])

    def test_independent_totals(self):
        data = mixed()
        metrics = compare(data,[],[])
        extra = []
        for r in data:
            if r["mode"]=="edit":
                extra.append(dict(r,**dict.fromkeys(("tight","all_extra","plus3","plus68","plus71"),
                                                     r["joint"])))
        first = profile_patch(extra,{})
        second = dict(scores=edit(extra,first))
        base = score(data)
        verify(metrics,base,first,second)
        base["interfaces"]["one"]["strict"]["count"]["kept_mass"] += 1
        with self.assertRaises(ValueError):
            verify(metrics,base,first,second)
