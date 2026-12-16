"""Counterexamples for confusing net and gross reversals. No receipts required."""
from itertools import permutations, product
from unittest import TestCase

from .pairing import BLOCK, agreement, calculate, design, graph, matchings, profile


class Matched(TestCase):
    def test_design(self):
        edges,match = design()
        self.assertEqual(len(edges),70)
        self.assertEqual(len(match),16829)
        self.assertEqual(set(range(70)), {i for m in match for i in m})
        for u,v in edges:
            self.assertEqual(sum(a!=b for a,b in zip(u,v)),2)
        with self.assertRaisesRegex(ValueError,"distinct histories"):
            graph(BLOCK[:-1]+[BLOCK[0]])

    def test_all_graphs_on_three_per_side(self):
        # Compare to checking six permutations for each of the 2**9 edge sets.
        for code in range(1<<9):
            edges = [(u,v) for u,v in product(range(3),repeat=2) if code>>(3*u+v)&1]
            if len({a for a,b in edges})<3:
                continue
            brute = {p for p in permutations(range(3)) if all(a in edges for a in enumerate(p))}
            got = [tuple(dict(edges[i] for i in m)[u] for u in range(3)) for m in matchings(edges)]
            self.assertEqual(set(got),brute)
            self.assertEqual(len(got),len(brute))

    def test_absolute_and_pairwise(self):
        # A one-column reader has four gains in every possible matching.
        one = {v:0 in agreement(v) for v in BLOCK}
        oracle = {v:len(agreement(v))==6 for v in BLOCK}
        result = calculate({"q":{1:one},"t":{1:oracle},"g":{1:one}})
        a,b = result["profiles"]["q"],result["profiles"]["t"]
        self.assertEqual(a["net_bounds"],[4,4])
        self.assertEqual(a["gain"],[4,4,4*16829])
        self.assertEqual(b["primary"],40)
        self.assertEqual(result["contrasts"]["q-g"],[0,0,0])
        self.assertEqual(result["contrasts"]["q-t"],[-16,-16,-16*16829])

    def test_matchings_dependence(self):
        # A four-cycle in a complete toy square. Preserve the same follow marginals.
        lo,hi = BLOCK[::2][:2],BLOCK[1::2][:2]
        edges = list(product(lo,hi))
        m = list(matchings(edges))
        row = dict(zip(lo+hi,(True,False,True,False)))
        a,_ = profile({0:row},edges,m)
        self.assertEqual(a["gain"],[0,1,1])
        self.assertEqual(a["loss"],a["gain"])
        self.assertEqual(a["net"],[0,0,0])
        inverse = {k:not v for k,v in row.items()}
        # Optimizing contexts separately would wrongly give two gains at once.
        b,_ = profile({0:row,1:{**row,**{k:inverse[k] for k in hi}}},edges,m)
        self.assertEqual(b["gain"],[1,1,2])
        row[hi[1]] = None
        c,_ = profile({0:row},edges,m)
        self.assertEqual(c["missing"],[1,1,2])
        self.assertEqual(c["net_bounds"],[0,1])
        self.assertEqual(c["net"],[0,1,1])
