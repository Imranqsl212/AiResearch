"""Small independent control cases. Uses no saved observations."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import comb
from unittest import TestCase

from . import verify as audit


def enumerate_law(law,n):
    a,r,s = law.a,law.r,law.s
    mass = {(0,0):a*a*s+r,(1,0):a*s-r,(0,1):a*s-r,(1,1):s+r}
    out = {(0,0):1}
    for _ in range(n):
        counts = Counter()
        for (x,y),value in out.items():
            for (j,k),w in mass.items():
                counts[x+j,y+k] += value*w
        out = counts
    return out


class FiniteDesign(TestCase):
    def test_exact_rectangle(self):
        for law in (audit.CENTRAL,audit.WIDE,audit.RARE,audit.Law("positive",1,1,2,30,60)):
            n = 8
            joint = enumerate_law(law,n)
            for u,v in product(range(n),repeat=2):
                direct = sum(w for (x,y),w in joint.items() if 0<x<=u and 0<y<=v)
                self.assertEqual(law.probability(n,u,v),Q(direct,sum(joint.values())))

    def test_rare_stopping_region(self):
        for guard,bound in [(False,(20,45)),(True,(12,38))]:
            self.assertEqual(audit.RARE.cuts(288,p=0,guard=guard),bound)
            self.assertEqual(audit.RARE.cuts(288,r=-10,guard=guard),bound[::-1])
            n = 288
            self.assertEqual(audit.RARE.probability(n,*bound),audit.direct_rare(n,*bound))

    def test_no_constant_component(self):
        for n,h,s in ((24,30,60),(96,40,60),(480,10,100)):
            self.assertFalse(audit.student(n,0,h,s))
            self.assertFalse(audit.student(n,n,h,s))
            k = audit.t_limit(n,h,s)
            self.assertTrue(not k or audit.student(n,k,h,s))
            self.assertFalse(audit.student(n,k+1,h,s))
        with self.assertRaises(ValueError):
            audit.student(23,1,10,100)

    def test_concentrated_variation(self):
        p = Q(999,1000)
        self.assertLess(1-p**960,Q(4,5))
        self.assertEqual(audit.lattice_examples(),Q(1,200))

    def test_grid_support(self):
        audit.validate_mass((100,0),(20,0))
        audit.validate_mass((0,100),(0,20))
        for a,b in [((100,1),(5,15)),((101,0),(5,15)),((10,30),(1,5)),
                     ((22,45),(5,20)),((0,0),(True,0))]:
            with self.assertRaises(ValueError):
                audit.validate_mass(a,b)

    def test_clusters(self):
        self.assertEqual(audit.duplicate_rate(48,1),(0,0))
        k,p = audit.duplicate_rate(48,10)
        self.assertEqual(k,19)
        self.assertTrue(Q(96,1000)<p<Q(97,1000))
        self.assertGreater(audit.duplicate_rate(120,4)[1],Q(1,40))
        self.assertLess(audit.duplicate_rate(480,1)[1],Q(1,40))

    def test_criterion(self):
        n = 480
        detect = audit.WIDE.power(n)
        practical = audit.WIDE.power(n,point=True)
        self.assertTrue(Q(908,1000)<detect<Q(909,1000))
        self.assertTrue(Q(473,1000)<practical<Q(474,1000))
        self.assertLessEqual(practical,Q(1,2)+Q(comb(n,n//2),2**(n+1)))
        self.assertLess(audit.WIDE.power(n,superiority=10),Q(1,40))
        self.assertLess(audit.WIDE.power(n,p=16,superiority=10),Q(1,2))

    def test_conditional_flip_moments(self):
        for inputs,expected in zip(([(q,q-10) for q in (1,4,5,6,9)*2],[(25,-25)]*2),
                                   audit.verify_moments()):
            terms = Counter()
            for bits in product((0,1),repeat=len(inputs)):
                x,y = (sum(w*b for w,b in zip(values,bits)) for values in zip(*inputs))
                terms.update({"xx":x*x,"yy":y*y,"xy":x*y})
            exact = tuple(Q(terms[k],2**(len(inputs)+1)) for k in ("xx","yy","xy"))
            self.assertEqual(exact,expected)

    def test_group_correction(self):
        # Resampling one of two projects of an owner. These numbers are invented.
        groups = [[(-3,8)],[(2,-1)],[(4,-1),(0,-7)],[(1,3)],[(-4,0)]]
        n = len(groups)
        def average(pairs):
            return [Q(sum(seq),len(seq)) for seq in zip(*pairs)]
        def sample(pairs,j,k):
            center = average(pairs)
            return sum((r[j]-center[j])*(r[k]-center[k]) for r in pairs)/(n-1)
        means = [average(g) for g in groups]
        for j,k in product(range(2),repeat=2):
            within = sum(sum((r[j]-m[j])*(r[k]-m[k]) for r in g)/len(g)
                         for g,m in zip(groups,means))/n
            expected = sum(sample(draw,j,k) for draw in product(*groups))/2
            self.assertEqual(sample(means,j,k)+within,expected)

    def test_repeated_variance(self):
        # Variance of a mean of two correlated signs with fixed copy probability.
        for copy in (Q(1,4),Q(4,5),Q(1,2)):
            joint = [(Q(1,4)*(1-copy)+Q(int(i==j),2)*copy,(i+j)//2)
                     for i,j in product((-1,1),repeat=2)]
            self.assertEqual(sum(p*u*u for p,u in joint),(1+copy)/2)

    def test_wilson_gate(self):
        z = Q(1959963984540054,10**15)
        target,n = Q(4,5),20_000
        boundary = target*(1-target)*n*z*z
        self.assertTrue((16110-n*target)**2<boundary<(16111-n*target)**2)
