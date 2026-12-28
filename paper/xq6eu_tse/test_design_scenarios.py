"""Small designs with exhaustive original samples and bootstrap supports."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from design_scenarios import binomial_tail, conditional, contrast, decimal, decide, pmf, seeded


class ScenarioTests(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual(decide(F(0),F(1)),(False,False,False))
        self.assertEqual(decide(F(1,20),F(1,20)),(True,True,False))
        self.assertEqual(decide(F(-1),F()),(False,False,False))
        self.assertEqual(contrast(4,F(1,10),3),F(1,20))

    def test_exact_tails(self):
        with localcontext() as ctx:
            ctx.prec=60
            for p in [F(0),F(1,11),F(1,2),F(9,10),F(1)]:
                for n in (2,7,16,31):
                    for j in range(n):
                        q=sum(pmf(n,p)[:j+1])
                        self.assertLess(abs(binomial_tail(p,j,n)-decimal(q)),D("1e-56"))
        with self.assertRaises(ValueError):
            binomial_tail(F(1,3),2,2)

    def test_empirical_reference_by_cartesian_product(self):
        n=4
        for sample in product((-1,1),repeat=n):
            a=F(1,10)
            draws=sorted(a*F(sum(v),n) for v in product(sample,repeat=n))
            low=draws[(len(draws)-1)//40]
            high=draws[(39*len(draws)-1)//40]
            self.assertEqual(conditional(n,a,sample.count(1))[0],decide(low,high))
            for sign,limit,pred in zip((lambda x:x<=0,lambda x:x<F(1,20),lambda x:x>=0),
                                        (249,249,250),conditional(n,a,sample.count(1))[1],strict=True):
                self.assertEqual(binomial_tail(F(sum(map(sign,draws)),len(draws)),limit),pred)

    def test_seeded_arrangements(self):
        lookup=seeded(6)
        for order in ("first","last"):
            r=Random(20261222)
            def positive(i):
                return i<2 if order=="first" else i>=4
            totals=sorted(sum(positive(r.randrange(6)) for _ in range(6)) for _ in range(10000))
            self.assertEqual(lookup[order][2],(totals[249],totals[9749]))

    def test_rank_asymmetry(self):
        p=F(1,40)
        self.assertGreater(binomial_tail(p,250),binomial_tail(p,249))
        self.assertEqual(conditional(30,F(1,10),30)[0],(True,True,False))
        self.assertEqual(conditional(30,F(1,10),0)[0],(False,False,True))


if __name__=="__main__":
    unittest.main()
