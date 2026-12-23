from fractions import Fraction as F
from random import Random
from unittest import TestCase
from .precision import simulate,scenario

class PrecisionChecks(TestCase):
    def test_exact_ties_at_half_benchmark(self):
        a,=simulate([F(-1,40),F(1,40)],(1,),100)
        self.assertEqual(a["q95_absolute_error_pp"],2.5)
        self.assertTrue(a["meets_grid_goal"])
        self.assertEqual(a["within"],100)

    def test_pilot_constant_gives_no_target(self):
        a,=simulate([F(-1,8)]*30,(10,),20)
        self.assertEqual(a["pilot_sd_pp"],0)
        self.assertEqual(a["q95_absolute_error_pp"],0)
        self.assertFalse(a["meets_grid_goal"])

    def test_fraction_enumeration_against_streamed_draws(self):
        values=[F(5,32),F(-1,24),F(-1,9),F(0),F(1,4)]
        source=Random(48)
        errors={3:[],11:[]}
        for _ in range(200):
            sample=[source.choice(values) for _ in range(11)]
            for n in errors:
                errors[n].append(abs(sum(sample[:n])/n-sum(values)/5))
        for row in simulate(values,(3,11),200,48):
            errs=sorted(errors[row["projects"]])
            self.assertEqual(row["q95_absolute_error_pp"],float(100*errs[189]))
            self.assertEqual(row["within"],sum(x<=F(1,40) for x in errs))

    def test_precision_requirements(self):
        self.assertEqual([scenario(x) for x in (10,20,30)],[62,246,554])
        for args in [([F(2),F(0)],),([F(-1)],),([F(1),F(0)],(10,10)),
                     ([F(1),F(0)],(10,),24)]:
            with self.assertRaises(ValueError):
                simulate(*args)
