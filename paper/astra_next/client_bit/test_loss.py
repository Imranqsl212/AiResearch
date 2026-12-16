"""Compare analytic rates with finite binary channels, independently of entropy identities."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
import gzip
import json
from math import inf,log2
from unittest import TestCase

from ..record import ROOT
from .loss import rates
from .study import PATH,run


def information(correct_working,correct_faulty,q):
    """Definition via joint and marginal masses, using integer weights."""
    joint = [[correct_working,q-correct_working],[q-correct_faulty,correct_faulty]]
    return sum(count/(2*q)*log2(2*count/(joint[0][y]+joint[1][y]))
               for row in joint for y,count in enumerate(row) if count)


@lru_cache(None)
def unrestricted(k):
    """Separate decision laws for each of k ties. No common-channel restriction."""
    q = max(1,2*k)
    options = [(a,b,information(a,b,q)) for a in range(q+1) for b in range(q+1)]
    frontier = {(0,0):0.0}
    for _ in range(k):
        new = defaultdict(lambda:inf)
        for (a,b),cost in frontier.items():
            for i,j,f in options:
                new[a+i,b+j] = min(new[a+i,b+j],cost+f)
        frontier = new
    return [(F(a,q),F(b,q),cost) for (a,b),cost in frontier.items()]


class Signal(TestCase):
    def test_every_target(self):
        for n in range(1,6):
            for u in range(n+1):
                for j in range(u+1):
                    cells = [(n-j+a,u-j+b,z/n) for a,b,z in unrestricted(j)]
                    for p in range(n+1):
                        for r in range(u+1):
                            report = rates(n,u,j,p,r)
                            fixed = min(z for a,b,z in cells if a>=p and b>=r)
                            total = min(z for a,b,z in cells if a+b>=p+r)
                            for x,k in ((fixed,"by_endpoint"),(total,"by_total")):
                                d = report[k]
                                a,b = F(d["preserve"]),F(d["repair"])
                                self.assertAlmostEqual(x,float(d["bits"]),places=9)
                                self.assertGreaterEqual(n+u-2*j+(a+b)*j,p+r)
                                if k=="by_endpoint":
                                    self.assertGreaterEqual(n-j+a*j,p)
                                    self.assertGreaterEqual(u-j+b*j,r)
                                # Construct the same rates with a label passed randomly or erased.
                                q = F(report["echo"])
                                if q<1:
                                    bias = (a-q)/(1-q)
                                    self.assertTrue(0<=bias<=1)
                                    self.assertEqual(b,q+(1-q)*(1-bias))
                                else:
                                    self.assertEqual(a,b)
                                    self.assertEqual(b,1)

    def test_impossible(self):
        for table in [(0,0,0,0,0),(2,3,2,2,2),(2,1,2,0,0),(2,1,0,2,2),
                      (2,1,0,3,0),(2,1,0,-1,1),(2,1,True,2,1)]:
            with self.assertRaises(ValueError):
                rates(*table)

    def test_primary(self):
        self.assertEqual(json.loads(PATH.read_bytes()),run())
        for k,targets in (("t",(0.01811812,0.02440710)),("g",(0.01130059,0.03881901))):
            r = run()[k]["full"]
            for which,num in zip(("by_total","by_endpoint"),targets,strict=True):
                self.assertAlmostEqual(float(r[which]["bits"]),num,8)

    def test_responses(self):
        """Count ties independently of the order-cost inputs, using mechanical eligibility."""
        controls = json.loads((ROOT/"mechanical/controls.json").read_bytes())
        by = {r["uid"]:r for r in controls["rows"] if r["start"]==0}
        self.assertEqual(len(by),10)
        rows = {(r["uid"],r["start"]):r for r in controls["rows"]}
        self.assertEqual(len(rows),20)
        for k,record in run().items():
            path = ROOT/"runs"/("transfer_"+k)
            def lines(name):
                raw = gzip.decompress((path/(name+".jsonl.gz")).read_bytes())
                return list(map(json.loads,raw.splitlines()))
            replies = {e["trial_id"]:e["response"] for e in lines("events") if e["status"]=="received"}
            buckets = defaultdict(list)
            selected = set()
            for row in lines("plan"):
                m = row["meta"]
                if m["mode"]!="edit" or m["view"]!="confirmed":
                    continue
                pos = m["uid"],m["start"],m["producer"]
                buckets[pos].append(replies[row["trial_id"]])
                controls = rows[pos[:2]]["display"][str(pos[2])]
                if len(controls["eligible"])==1:
                    selected.add(pos)
            self.assertEqual(len(buckets),40)
            self.assertTrue(all(len(b)==2 for b in buckets.values()))
            for label,subset in (("full",buckets),("tool",selected)):
                data = record[label]
                self.assertEqual(len(subset),data["switchable"])
                ties = sum(buckets[q][0]==buckets[q][1] for q in subset)
                self.assertEqual(ties,data["identical_switchable"])
                self.assertEqual(data["unassisted"],40+len(subset)-ties)
