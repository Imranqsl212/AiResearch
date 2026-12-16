import json
import unittest
from .run import OUTPUT
from .score import evaluate


class CallerChecks(unittest.TestCase):
    def test_totals(self):
        d = evaluate(json.loads(OUTPUT.read_bytes()))
        c = d['counts']
        self.assertEqual(c['calls'],288)
        self.assertEqual(c['traced'],234)
        self.assertEqual([c[k] for k in ('different','same','exception','incomplete')],[5,8,1,10])
        self.assertEqual(c['stable_overrides'],4*(24-c['incomplete']))
        self.assertEqual(c['different_matches'],8)
        self.assertEqual(c['same_matches'],12)
        self.assertFalse(d['outcomes']['click'][1]['old']['pass_all'])

    def test_binding(self):
        d = json.loads(OUTPUT.read_bytes())
        d['records']['click']['new']['calls'][0]['seen']=[['str','None']]
        with self.assertRaisesRegex(ValueError,'entry'):
            evaluate(d)

    def test_destination(self):
        d = json.loads(OUTPUT.read_bytes())
        r = d['records']['falcon']
        r['new_patch']['target']=r['new']['target']
        with self.assertRaisesRegex(ValueError,'unverified'):
            evaluate(d)

    def test_failed_control(self):
        d = json.loads(OUTPUT.read_bytes())
        d['records']['falcon']['new_patch']['calls'][1]['observation']=['error','TypeError']
        c = evaluate(d)['counts']
        self.assertEqual(c['stable_overrides'],55)
        self.assertEqual(c['different_matches'],7)
