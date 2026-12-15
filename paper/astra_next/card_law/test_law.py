"""Small exact controls. Do not assume the target behavior for a probed card."""
from fractions import Fraction as F
from itertools import combinations_with_replacement,product
from unittest import TestCase

from .bounds import Log,best,loss,ask_plan,robust
from .blocks import cost,values,frontier,guarantees,planned
from .report import policy


def tables(n):
    for i,j,k in combinations_with_replacement(range(n+1),3):
        yield Log("A"*j+"B"*(n-j),"A"*i+"B"*(j-i)+"A"*(k-j)+"B"*(n-k))


def opposite_results(g):
    for second in product("AB",repeat=g.n):
        agree = sum((a!=y) for a,y in zip(g.request,second))
        x = sum((a=="A" and b=="A") or (a=="B" and y=="A")
                for a,b,y in zip(g.request,g.result,second))
        yield second,x,g.matches+agree-x


class BoundsTests(TestCase):
    def test_reversal_is_not_universal(self):
        g = Log("AAAAABBBBB","AAABBBAABB")
        self.assertEqual((g.matches,g.fair()),(6,(3,8)))
        self.assertEqual(g.fair(dict(enumerate(g.complete(4)))),(4,4))
        self.assertEqual(g.fair(dict(enumerate(g.balanced_witness()))),(5,5))
        g = Log("AAAAABBBBB","AAAAABAAAA")
        self.assertEqual(g.fair(),(5,6))
        with self.assertRaises(ValueError):
            g.complete(4)

    def test_failed_check_and_incompatibility(self):
        g = Log("AABB","AABB")
        self.assertEqual(g.fair(),(2,4))
        self.assertEqual(g.fair({0:"A"}),(2,3))
        self.assertEqual(g.fair({0:"A",1:"A"}),(2,2))
        with self.assertRaisesRegex(ValueError,"no completion"):
            g.fair({0:"A",1:"A",2:"A"})
        with self.assertRaisesRegex(ValueError,"probe"):
            g.fair({4:"B"})
        with self.assertRaises(ValueError):
            Log("AA","AB").certify_sign(2)


    def test_every_tolerance(self):
        for n in range(1,6):
            for g in tables(n):
                decks = list(opposite_results(g))
                lo,hi = g.fair()
                self.assertEqual(set(range(lo,hi+1)),{x for _,x,y in decks if x==y})
                for t in range(lo,hi+1):
                    v = g.complete(t)
                    self.assertIn((tuple(v),t,t),decks)
                if g.matches*2==n:
                    continue
                opt = g.matches*2-n
                good = g.mirror
                bad = [(sum(1<<i for i in range(n) if second[i]!=good[i]),abs(x-y))
                       for second,x,y in decks if (x+y-n)*opt<=0]
                for d in range(n+1):
                    ids = g.certify_sign(d)
                    certificate = sum(1<<i for i in ids)
                    valid = [bits for bits in range(1<<n)
                             if all(bits&mask or diff>d for mask,diff in bad)]
                    self.assertIn(certificate,valid)
                    self.assertEqual(len(ids),min(i.bit_count() for i in valid))

    def test_ticket_breaks(self):
        for w in range(11):
            expected = "SWITCH" if w<=3 else "ASK" if w<=7 else "KEEP"
            self.assertEqual(best(10,w,True),[expected])
            self.assertEqual(best(10,10-w,False),[expected])
            for a,v in loss(10,w,True).items():
                self.assertEqual(v,100*cost(w,a,"other"))
                for ticket in ("same","neither"):
                    self.assertGreaterEqual(cost(w,a,ticket),cost(w,"KEEP",ticket))
        g = Log("AAAAABBBBB","AAABBBAABB")
        self.assertEqual(len(ask_plan(g,True)),2)
        self.assertEqual(robust(g,True)["loss"],F(100,3))
        self.assertEqual(robust(g,False)["switch_probability"],F(1,6))


    def test_mixed_implementation_pilot(self):
        blocks = planned("g")
        keys = sorted({(u,s) for u,m in blocks for s in range(2)})
        for r in range(21):
            tickets = {k:"other" if i<r else ("same" if i%2 else "neither")
                       for i,k in enumerate(keys)}
            corners = frontier(blocks,tickets)
            self.assertTrue(all(guarantees(r,n)==w for n,w in corners))
            p = {t:["invalid","KEEP","ASK","SWITCH","LOG"][i%5]
                 for i,t in enumerate(t for b in blocks.values() for _,t,_ in b.values())}
            points,_ = values(blocks,tickets,p)
            result = policy(blocks)(p,tickets,points["nominal"])
            self.assertGreaterEqual(result["above_oracle"],0)
            with self.assertRaises(ValueError):
                policy(blocks)(p,tickets,points["nominal"]+1)
