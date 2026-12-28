"""Offline check via archived fixture ledgers, outside the reviewer packet."""
from collections import defaultdict
import csv
from fractions import Fraction as Q
from hashlib import file_digest
from itertools import product, permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import xq6eu_holdout as h
sys.path.pop(0)


def verified(stem):
    path=h.ARTICLE/"results"/(stem+".csv")
    key="paper/xq6eu_tse/results/"+path.name
    with path.open("rb") as data:
        pin=file_digest(data,"sha256").hexdigest()
    if pin+"  "+key not in (h.ARTICLE/"SHA256SUMS").read_text().splitlines():
        raise ValueError("table digest")
    with path.open(newline="",encoding="utf8") as f:
        return list(csv.DictReader(f))


def ledger():
    # This path uses S9's result rows instead of its per-snapshot facts.
    groups=defaultdict(list)
    for k in (5,9):
        root="S5/Statistics/external/" if k==5 else "results/"
        with h.checked_archive(k) as z:
            ids={r["repo"]:i for i,r in enumerate(h.rows(z,root+"inventory.csv"),1)}
            for r in h.rows(z,root+("A_scores.csv" if k==5 else "A_fixtures.csv")):
                split=r.get("split","payload")
                if split in ("payload","noncopied"):
                    key=r.get("frame","S5"),ids[r["repo"]],"payload" if split=="payload" else "unshared"
                    groups[key].append(r)
    out=defaultdict(list)
    for key,records in groups.items():
        if len({x["payload"] for x in records})<2:
            continue
        for r in records:
            remaining=[v for v in records if v["payload"]!=r["payload"]]
            c,l=[sum(int(x[v]) for x in remaining) for v in "CL"]
            if (c,l)!=(int(r["train_C_errors"]),int(r["train_L_errors"])):
                raise ValueError("training count")
            if r["choice"]!=("L" if l<c else "C"):
                raise ValueError("archive choice")
            out[key].append((int(r["C"]),int(r["L"]),c-l,r["payload"]))
    for r in verified("file_pairs"):
        for mode,arm in (("matched","P"),("file","F")):
            name=mode if r["scope"]=="full" else mode+"_unshared"
            margin=int(r[arm+"_favor_L"])-int(r[arm+"_favor_C"])
            out["E",int(r["slot"]),name].append((int(r["compact"]),int(r["legacy"]),margin,None))
    return out


class Historical(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with h.checked_archive(5) as z:
            rows=list(h.releases(z))
        with h.checked_archive(9) as z:
            rows.extend(h.snapshots(z))
        cls.projects=rows
        cls.summaries=list(h.summaries(rows))

    def test_project_records(self):
        ref=ledger()
        seen=set()
        for r in self.projects:
            key=r["frame"],r["slot"],r["mode"]
            self.assertNotIn((key,r["tie"]),seen)
            seen.add((key,r["tie"]))
            cells=ref[key]
            n=len(cells)
            chosen=[m>0 or (m==0 and r["tie"]=="L") for c,l,m,g in cells]
            c,l=(sum(v[i] for v in cells) for i in (0,1))
            cost=sum(v[int(choice)] for v,choice in zip(cells,chosen,strict=True))
            self.assertEqual((n,c,l,cost,sum(chosen),c-cost,cost-max(c,l)),
                             tuple(r[k] for k in ("n","C","L","selected","count_L","gain","gap")))
            # Directly average all pairwise assignments of a choice to a target.
            paired=sum((int(y)-int(z))*(a-b) for (a,b,m,g),y in zip(cells,chosen,strict=True)
                       for z in chosen)
            self.assertEqual(Q(paired,n*n),r["within"])
            if key[2] in ("payload","unshared"):
                self.assertLessEqual(paired,0)
                if cost<c:
                    self.assertTrue(all(chosen))
        self.assertEqual(len(seen),748)
        self.assertEqual(seen,set(product(ref,("C","L"))))

    def test_summary_components_and_published_effects(self):
        self.assertEqual(len(self.summaries),60)
        fixtures=verified("fixtures")
        labels={"S5":"S5 released packages","R":"S9 frame R","T":"S9 frame T","E":"S9 frame E",
                "E_early":"S9 first_E","E_late":"S9 later_E"}
        for r in self.summaries:
            frame=r["frame"]
            rows=[p for p in self.projects if p["tie"]==r["tie"] and p["mode"]==r["mode"] and
                  (p["frame"]==frame or (p["frame"]=="E" and
                   frame==("E_early" if p["slot"]<=373 else "E_late")))]
            weights=[1 if r["weights"]=="project" else p["n"] for p in rows]
            def mean(f):
                return sum(w*f(p) for w,p in zip(weights,rows,strict=True))/sum(weights)
            mix=mean(lambda p:Q(p["count_L"],p["n"]))
            diff=mean(lambda p:Q(p["C"]-p["L"],p["n"]))
            blend=mean(lambda p:Q(p["count_L"]*(p["C"]-p["L"]),p["n"]**2))
            observed=mean(lambda p:Q(p["C"]-p["selected"],p["n"]))
            self.assertEqual((mix*diff,blend-mix*diff,observed-blend,observed),
                             tuple(r[k] for k in ("common","between","within","gain")))
            if (r["mode"],r["tie"],r["weights"])==("payload","C","project"):
                row,=[x for x in fixtures if x["series"]==labels[frame]]
                self.assertAlmostEqual(float(100*observed),float(row["mean_reduction_pp"]),7)
                self.assertEqual((len(rows),sum(p["n"] for p in rows),r["wins"]),
                                 tuple(int(row[k]) for k in ("projects","unique","wins")))
                if frame=="E":
                    self.assertEqual([r[k] for k in ("only_C","only_L","mixed","mixed_wins",
                                      "mixed_equal_worse","mixed_above_worse")],[42,22,10,0,6,4])

    def test_exhaustive_small_partitions(self):
        for width in (2,3):
            for cells in product(tuple(product((0,1),repeat=width)),repeat=3):
                totals=list(map(sum,zip(*cells,strict=True)))
                for order in permutations(range(width)):
                    result=h.equality_proof(cells,order)
                    labels=[]
                    for i in range(3):
                        labels.append(min(order,key=lambda a:sum(r[a] for j,r in enumerate(cells) if i!=j)))
                    loss=sum(row[k] for row,k in zip(cells,labels,strict=True))
                    self.assertEqual(result["actual"],loss)
                    self.assertEqual(list(result["selected"]),labels)
                    self.assertGreaterEqual(loss,max(totals[k] for k in labels))
                    if len(set(labels))==width:
                        self.assertGreaterEqual(loss,max(totals))

    def test_unselected_policy_and_evaluation_weights(self):
        # Three policies, the third never used and arbitrarily expensive.
        out=h.equality_proof(((1,0,2),(0,1,2)),(0,1,2))
        # Each selected policy costs 1 on the two groups together. Each
        # omitted group costs 1 under its fitted choice, giving 2 overall.
        self.assertEqual(out["selected"],(0,1))
        self.assertEqual((out["actual"],out["worst_used"]),(2,1))
        rows=((2,0),(1,0),(0,1))
        moves=h.equality_proof(rows,(0,1))["selected"]
        self.assertEqual(moves,(0,1,1))
        self.assertEqual(sum(w*r[j] for r,j,w in zip(rows,moves,(1,2,1),strict=True)),3)
        self.assertEqual(sum(w*r[0] for r,w in zip(rows,(1,2,1),strict=True)),4)

    def test_file_exclusion_does_not_have_the_partition_property(self):
        cases={str(i):h.Target(g,c,1-c,frozenset([f]))
               for i,(f,g,c) in enumerate([("X","a",1),("X","b",0),("Y","a",0),("Y","b",1)])}
        out=h.folds(cases,path_pairs=True)
        self.assertEqual([h.score("toy",1,k,"C",cases,out[k])["selected"]
                          for k in ("payload","file")],[2,0])

    def test_bad_inputs(self):
        for values,order in [([(1,2)],(0,1)), ([(1,2),(0,)],(0,1)), ([(1,0),(0,1)],(0,0)),
                             ([(1,False),(0,1)],(0,1))]:
            with self.assertRaises(ValueError):
                h.equality_proof(values,order)


if __name__=="__main__":
    unittest.main()
