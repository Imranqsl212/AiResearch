"""Synthetic decision tables, finite lookup enumeration and a sharp sensitivity example."""
from fractions import Fraction as F
from itertools import product
import unittest

from .study import BITS, SIGNALS, Observation, edges, limits, ratio, span


def example(x, y, letters, style):
    out = {}
    for i,j in product(BITS,repeat=2):
        index = 2*i+j
        letter = letters[index]
        text = letter+("  " if style[index] else "")
        out[i,j] = Observation(F(1,7),(x,y)[i],i,letter,text,F(0))
    return out


def scan(q,j,regime,t):
    """Direct scoring of all four assignments from two distinct hypothetical signals."""
    a,b = q[0,j],q[1,j]
    diff = dict(byte=True,none=False,letter=a.letter!=b.letter,response=a.raw!=b.raw)[regime]
    values = []
    for first,second in product(BITS,repeat=2):
        if first!=second and not diff:
            continue
        miss = first!=a.target,second!=b.target
        loss = (1-t)*(a.base+a.gap*miss[0])+t*(b.base+b.gap*miss[1])
        values.append((loss,sum(miss)))
    return min(values)


class ParameterTests(unittest.TestCase):
    def test_all_letter_and_format_patterns(self):
        for digits,space in product(product("AB",repeat=4),product(BITS,repeat=4)):
            q = example(F(1,3),F(3,4),digits,space)
            result = limits([q])
            for s in SIGNALS:
                r = result["regimes"][s]
                checks = [scan(q,j,s,F(1,2)) for j in BITS]
                self.assertEqual(F(r["sum_loss"]),2*sum(x for x,_ in checks))
                self.assertEqual(r["max_optimal"],4-sum(x for _,x in checks))
                self.assertEqual(r["distinct_pairs"],r["max_optimal"]-2)

    def test_text_preserves_more_than_letter(self):
        q = example(F(1,2),F(3,7),"BBAA",(1,1,0,0))
        r = limits([q])
        self.assertEqual(r["both"],dict(letter=1,response=1))
        self.assertEqual(r["rename"],dict(AA=1,BB=1))
        q = example(F(1,2),F(3,7),"BBBB",(1,1,0,0))
        r = limits([q])
        self.assertEqual(r["both"],dict(letter=0,response=1))
        self.assertEqual(r["regimes"]["letter"],r["regimes"]["none"])
        self.assertEqual(r["regimes"]["response"],r["regimes"]["byte"])

    def test_interior_maximum(self):
        # Extreme vertices cannot detect the middle maximum.
        rows = [example(F(x),F(y),word,(0,0,0,0)) for x,y,word in
                [(1,5,"AAAA"),(5,1,"BBBB"),(3,3,"AABB")]]
        s = span(rows)
        self.assertEqual(s["letter"],s["response"])
        self.assertEqual(F(s["response"]["maximum"]),F(3,5))
        self.assertEqual(F(s["response"]["minimum"]),F(1,3))
        for n in range(1,60):
            t = F(n,60)
            values = {k:sum(scan(q,j,k,t)[0] for q in rows for j in BITS) for k in SIGNALS}
            v = (values["none"]-values["response"])/(values["none"]-values["byte"])
            self.assertEqual(v,ratio([p for q in rows for p in edges(q)],t,"response"))
            self.assertTrue(F(1,3)<=v<=F(3,5))

    def test_reject_uninformative_weight_and_changed_oracle(self):
        good = example(F(1),F(2),"ABAA",(0,0,0,0))
        for t in (0,1):
            with self.assertRaises(ValueError):
                ratio(list(edges(good)),t,"letter")
        with self.assertRaises(ValueError):
            ratio([],F(1,2),"letter")
        bad = dict(good)
        bad[0,0] = good[1,0]
        with self.assertRaisesRegex(ValueError,"relabeling"):
            list(edges(bad))
        bad[0,1] = good[1,1]
        with self.assertRaisesRegex(ValueError,"reversal"):
            list(edges(bad))
        with self.assertRaisesRegex(ValueError,"reversal"):
            list(edges(example(F(1),F(0),"BAAB",(0,0,0,0))))


if __name__=="__main__":
    unittest.main()
