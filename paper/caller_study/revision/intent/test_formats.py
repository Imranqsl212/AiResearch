"""Tests on small constructed examples, never used as observations."""
import unittest
from . import formats as f


def item(value='0', **fields):
    r = dict(profile='olmo', pid='P01', arm='stated', flip='0', menu='1',
             first='-1', target='-1', rate='9', obs='0', prompt_sha256='u',
             letter={'1': 'B', '0': 'A', '?': '?', 'X': 'X'}[value],
             state={'?': 'no_terminal', 'X': 'invalid'}.get(value, 'valid'),
             physical=value if value in ('1', '0') else '',
             finish='length' if value == 'X' else 'stop')
    return dict(r, **fields)


class FormatTests(unittest.TestCase):
    def test_losses(self):
        self.assertEqual(f.cost(item('0'), 6), 6)
        self.assertEqual(f.cost(item('1'), 6), 54)
        self.assertEqual(f.cost(item('1', rate='1'), 6), 6)
        self.assertEqual(f.cost(item('1', obs='2'), 5), 25)
        self.assertEqual(f.cost(item(arm='hidden'), 5), 25)
        self.assertEqual(f.cost(item('X'), 0), 80)
        self.assertIsNone(f.cost(item('?'), 8))
        self.assertEqual(f.cost(item(arm='copy', flip='1', letter='B', target='1'), 6), 0)
        self.assertEqual(f.cost(item(arm='named', flip='1', letter='B', target='1'), 6), 80)
        with self.assertRaises(ValueError):
            f.cost(item('0', letter='B'), 5)

    def test_condition_after_weighting_each_project(self):
        a = f.project([(item(), item('1')), (item('1'), item('X'))], 8)
        b = f.project([(item('1'), item())], 4)
        z = f.summarize([a, b])
        self.assertEqual(z['valid'], 2)
        self.assertEqual(z['length_invalid'], 1)
        self.assertEqual(z['retained_pct'], 75)
        self.assertEqual(z['base_pct'], 47.5)
        self.assertEqual(z['alt_pct'], 50)
        self.assertEqual(z['alt_lower_pct'], 25)
        self.assertEqual(z['alt_upper_pct'], 50)
        self.assertAlmostEqual(z['base_valid_pct'], 100/3)
        self.assertAlmostEqual(z['alt_valid_pct'], 100/3)

    def test_all_answers_unavailable(self):
        z = f.summarize([f.project([(item(), item('?')), (item(), item('X'))], 5)])
        self.assertIsNone(z['alt_pct'])
        self.assertIsNone(z['alt_valid_pct'])
        self.assertIsNone(z['base_valid_pct'])
        self.assertEqual((z['alt_lower_pct'], z['alt_upper_pct']), (0, 100))
        self.assertEqual(z['retained_pct'], 0)
        self.assertEqual(z['base_pct'], 6.25)

    def test_response_format_matched_by_coordinate(self):
        f.verify_pair('reason', item(), item('1', profile='think'))
        f.verify_pair('repeat', item(), item('1'))
        f.verify_pair('value', item(), item('1', prompt_sha256='v'))
        with self.assertRaises(ValueError):
            f.verify_pair('repeat', item(), item(prompt_sha256='v'))
        with self.assertRaises(ValueError):
            f.verify_pair('table', item(), item(menu='0', prompt_sha256='v'))
        with self.assertRaises(ValueError):
            f.verify_pair('reason', item(profile='gemma'), item(profile='think'))
        with self.assertRaises(ValueError):
            f.verify_pair('value', item(flip='1'), item(flip='1', prompt_sha256='v'))

    def test_compare_and_reject_bad_result(self):
        z = f.project([(item(), item('1'))], 6)
        expected = dict(n=1, valid=1, invalid=0, missing=0, changed=1,
                        original_pct=7.5, alternate_pct=67.5)
        f.verify_project(expected, z)
        with self.assertRaises(ValueError):
            f.verify_project(dict(expected, original_pct=6), z)

    def test_four_schedules_have_a_joint_denominator(self):
        q=f.matched_choice_set(['0010','0001','1111','0101','1101','0X01','?X11'])
        self.assertEqual((q['planned'],q['usable'],q['missing'],q['invalid']),(7,5,1,1))
        self.assertEqual((q['repeat_changes'],q['table_changes'],q['value_changes']),(1,2,2))
        self.assertEqual((q['table_only_vs_repeat'],q['value_only_vs_repeat']),(2,1))
        self.assertEqual((q['all_same'],q['unchanged_repeat']),(1,4))
        with self.assertRaises(ValueError):
            f.matched_choice_set(['01A0'])
