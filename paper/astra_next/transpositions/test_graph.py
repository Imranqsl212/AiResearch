from itertools import product, combinations
from unittest import TestCase

from ..panel import plan
from ..record import digest
from .graph import pairs,matched,context_rows,ceiling
from .study import compare,score


class Swaps(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = context_rows("q","both")
        cls.edges = {k:pairs(v) for k,v in cls.groups.items()}

    def test_all_changed_bytes(self):
        prompts = {}
        for r in plan("g"):
            m = r["meta"]
            if (m["kind"],m["arm"])==("both","raw"):
                prompts[digest(r["prompt"])] = r["prompt"].encode()
        for k,sets in self.edges.items():
            d = self.groups[k]
            for u,v in sets["swap"]:
                a,b = prompts[d[u][-1]],prompts[d[v][-1]]
                self.assertEqual(sorted((j,l) for j,l in zip(a,b,strict=True) if j!=l),
                                 [(65,66),(66,65)])
            self.assertTrue(set(sets["disjoint"])<=set(sets["adjacent"]))
            self.assertTrue(set(sets["run"])<=set(sets["adjacent"]))

    def test_matching_exhaustive(self):
        possible = list(product(range(3),range(3,6)))
        for mask in range(512):
            edges = [e for i,e in enumerate(possible) if mask>>i & 1]
            best = max(k for k in range(4) if any(
                len({v for u in sub for v in u})==2*k for sub in combinations(edges,k)))
            self.assertEqual(len(matched(edges)),best)

    def test_unavailable_shared_endpoints(self):
        edges = [(1,4),(1,5),(1,6),(2,6)]
        for labels in product((None,False,True),repeat=5):
            obs = dict(zip((1,2,4,5,6),labels))
            result = compare(edges,obs)
            missing = [k for k,v in obs.items() if v is None]
            values = []
            for assignment in product((False,True),repeat=len(missing)):
                d = {**obs,**dict(zip(missing,assignment))}
                values.append(sum(d[v]-d[u] for u,v in edges))
            self.assertEqual((min(values),max(values)),(result["lower"],result["upper"]))

    def test_direction(self):
        ro = [dict(r["meta"],prompt=digest(r["prompt"]),follows=r["meta"]["matches"]==6)
              for r in plan("q")]
        totals = score(self.edges,ro,"both","q")
        for t in totals.values():
            self.assertEqual(t["all"]["n"],t["all"]["gain"])
        self.assertEqual(totals["disjoint"]["all"]["unique_endpoints"],304)
        self.assertEqual(totals["swap"]["all"]["net"],800)
        self.assertEqual(totals["swap"]["by_action"]["edit"]["net"],400)
        for r in ro:
            r["follows"] = not r["follows"]
        self.assertEqual(score(self.edges,ro,"both","q")["swap"]["all"]["net"],-800)

    def test_one_column(self):
        for k,d in self.groups.items():
            self.assertEqual(ceiling(d,self.edges[k]["swap"])["fixed"][:3],[0,10,10])
