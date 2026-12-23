"""Small exact examples for severity and order of the same passing decisions."""
import unittest
from .passing import exposure, ratios, split, intervals


class PassingTests(unittest.TestCase):
    def test_two_ways_to_count_joints(self):
        a=dict(events=10,passes=10,false_pass=1,requested=9,errors=6,comparisons=80,lost=0,invalid=0)
        data=dict(shared_check=1,mismatches=6)
        self.assertEqual(exposure(a,data),(80,6,80,6))
        b=dict(a,passes=9,false_pass=0)
        self.assertEqual(exposure(b,dict(data,shared_check=0)),(80,6,72,0))
        with self.assertRaises(ValueError):
            exposure(dict(a,invalid=1),data)
        with self.assertRaises(ValueError):
            exposure(b,data)

    def test_pool_before_conditioning(self):
        r=ratios([(80,6,80,6),(80,54,8,0)])
        self.assertAlmostEqual(r['mismatch_given_pass'],600/88)
        self.assertEqual(r['passed_given_mismatch'],10)
        self.assertEqual(r['joint_pct'],3.75)
        self.assertEqual(r['loss_pct'],r['joint_pct']+r['detected_pct'])
        with self.assertRaises(ValueError):
            ratios([(80,6,80,6),(40,0,40,0)])

    def test_no_mismatches(self):
        x=[(80,0,80,0)]
        self.assertIsNone(ratios(x)['passed_given_mismatch'])
        z=intervals(x)
        self.assertEqual(z['given_mismatch_defined'],0)
        self.assertNotIn('given_mismatch_low',z)
        self.assertEqual(z['given_pass_high'],0)

    def test_switch_at_fixed_expected_loss(self):
        a={(0,0,0,9):0,(0,1,1,9):0,(1,1,2,9):0,(1,0,0,1):0}
        b={k:int(k[:2]!=(1,0)) for k in a}
        z=split(a,b,6,True)
        self.assertEqual((z['higher'],z['lower'],z['equal']),(1,1,1))
        self.assertEqual((z['net80'],z['absolute80']),(0,96))
        self.assertEqual(split(a,b,6,False)['both_pass_switches'],0)
        self.assertEqual(split(a,b,0,True)['both_pass_switches'],0)
        with self.assertRaises(ValueError):
            split(a,{},6,True)
