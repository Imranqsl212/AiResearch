from fractions import Fraction as F
from unittest import TestCase
from .family_weights import label,weights,estimate


class TagWeightTests(TestCase):
    def test_group_weight_is_independent_of_variant_count(self):
        tags={'a':'A','b':'A','c':'B'}
        groups={(k,t):w for k,t,w in weights(tags)}
        self.assertEqual(groups['balanced','all'],{'a':F(1,4),'b':F(1,4),'c':F(1,2)})
        self.assertEqual(groups['omit','B'],groups['only','A'])
        self.assertEqual(groups['profiles','all']['b'],F(1,3))
        self.assertTrue(all(sum(w.values())==1 for w in groups.values()))

    def test_changes_hold_evidence_fixed(self):
        cells={('a','p','presentations'):dict(n=4,before=2,after=1,gained=0,lost=1),
               ('b','p','presentations'):dict(n=4,before=1,after=4,gained=3,lost=0)}
        self.assertEqual(estimate(cells,{'a':F(3,4),'b':F(1,4)},['p'],'presentations'),
                         [(F(7,16),F(7,16),F(0))])

    def test_prefixes_and_unknown_tag(self):
        self.assertEqual(label('mistral-nemo:12b'),label('mistral:7b'))
        self.assertEqual(label('qwen2.5-coder:7b'),'Qwen2.5')
        with self.assertRaises(ValueError):
            label('masked')
