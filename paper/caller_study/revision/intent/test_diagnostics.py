"""Constructed choices for diagnostics. These records never enter study outputs."""
import unittest
from dataclasses import replace
from itertools import product
from statistics import mean

from . import diagnostics as d, schedule as s, score
from .stats import Outcome


def fixture(shared=False, diff=5, check=True):
    calls = [[('value', 'v'), ('value', 'w' if i < diff else 'v')] for i in range(8)]
    check_row = calls[-1] if check else calls[0]
    o = Outcome(calls, calls, (check_row, check_row))
    o.shared = shared
    return list(s.grid('P01', shared)), o


def answer(rows, rule):
    return {r: r.letter(rule(r)) for r in rows}


class DiagnosticTests(unittest.TestCase):
    def test_decomposition_against_direct_risk(self):
        for shared, count in product([True, False], [0, 1, 5, 8]):
            rows, o = fixture(shared, count)
            for k in range(6):
                ans = answer(rows, lambda r: (r.menu ^ r.flip) if k % 2 else (r.truth() or 0))
                for j, r in enumerate(rows):
                    if k > 0 and (j + r.menu) % k == 0:
                        ans[r] = 'X'
                def risk(arm):
                    return mean(score.row_score(r, o, ans[r], 'rnj')['loss']
                                for r in rows if r.arm == arm)
                x = d.decomposition(rows, ans, o)
                self.assertAlmostEqual(x['delta_pp'], 100 * (risk('hidden') - risk('stated')))
                self.assertAlmostEqual(x['invalid_excess_pp'], x['invalid_raw_pp'] * (1 - count/16))
                if shared:
                    self.assertEqual(x['signal_pp'], 0)
                    self.assertIsNone(x['share_modal_valid'])
                if k == 0:
                    self.assertAlmostEqual(x['delta_pp'], x['ceiling_pp'])
                if k == 1:
                    self.assertEqual(x['delta_pp'], 0)
                ans.pop(next(r for r in rows if r.arm == 'stated'))
                self.assertFalse(d.decomposition(rows, ans, o)['complete'])

    def test_one_factor_at_a_time(self):
        rows, o = fixture()
        # Follow file letter, top physical option, posterior row, or constant file.
        for f, changed in [
            (lambda r: r.flip, {'mapping', 'letter_exchange'}),
            (lambda r: r.menu ^ r.flip, {'mapping', 'menu'}),
            (lambda r: int(r.first == 1), {'row'}),
            (lambda r: 0, set()),
        ]:
            ans = answer(rows, f)
            for axis in ('mapping','menu','letter_exchange','row'):
                counts = d.axis_pairs(rows, ans, o, 'posterior', axis)
                switched = 16 if axis in changed else 0
                self.assertEqual((counts['valid'], counts['changed']), (16, switched))
                self.assertEqual(counts['valid_outputs'], 128)
                self.assertEqual(counts['output_changes'], 5 * switched)
                self.assertEqual(counts['masked'], switched)
                self.assertEqual(counts['lower_risk'] + counts['higher_risk'], switched)
        rows, o = fixture(check=False)
        ans = answer(rows, lambda r: int(r.first == 1))
        counts = d.axis_pairs(rows, ans, o, 'posterior', 'row')
        self.assertEqual((counts['changed'], counts['masked']), (16, 0))

    def test_rate_and_order_are_distinct(self):
        rows, o = fixture()
        for f, both, repeated, wrong in [
                (lambda r: r.truth() or 0, 8, 0, 0),
                (lambda r: 1 - (r.truth() or 0), 0, 0, 8),
                (lambda r: r.flip, 0, 8, 0)]:
            x = d.paired_summary(rows, answer(rows, f), o, 'stated')
            self.assertEqual((x['both_correct'], x['same'], x['both_wrong']),
                             (both, repeated, wrong))
            self.assertEqual(x['modal'], both * 2 + repeated)
        ans = answer(rows, lambda r: r.truth() or 0)
        first = next(r for r in rows if r.arm == 'stated')
        ans[first] = 'X'
        ans.pop(replace(first, menu=1-first.menu))
        counts = d.paired_summary(rows, ans, o, 'stated')
        self.assertEqual([counts[k] for k in ('valid_pairs','missing_pairs','invalid_pairs')], [6,1,1])

    def test_correcting_a_single_variant(self):
        rows, o = fixture()
        ans = answer(rows, lambda r: (r.truth() or 0) ^ int(r.first != 0))
        x = d.posterior_pairs(rows, ans, o)
        self.assertEqual((x['valid'], x['different'], x['gain_one'], x['gain_both']), (16,16,16,0))
        both = answer(rows, lambda r: (r.truth() or 0) ^ int(r.arm == 'stated'))
        x = d.posterior_pairs(rows, both, o)
        self.assertEqual((x['different'], x['gain_one'], x['gain_both']), (0,0,16))
        cells = list(d.controls_and_consistency(o, rows, both))
        expanded = [r for r in cells if r['first'] == 2]
        self.assertEqual(sum(r['all_correct'] for r in expanded), 4)
        self.assertEqual(sum(r['scheduled'] for r in expanded), 32)

    def test_tied_calibration(self):
        rows, o = fixture(shared=True)
        ans = answer(rows, lambda r: 0)
        x = d.posterior_pairs(rows, ans, o)
        self.assertEqual(x['valid'], 8)
        self.assertIsNone(x['retained'])
        x = d.paired_summary(rows, ans, o, 'posterior')
        self.assertEqual(x['same'], 8)
        self.assertIsNone(x['both_correct'])
        self.assertIsNone(x['modal'])
        self.assertTrue(all(r['invariant'] and r['all_correct'] is None
                            for r in d.controls_and_consistency(o, rows, ans)))

    def test_partial_block_is_not_a_negative_result(self):
        rows, o = fixture()
        ans = answer(rows, lambda r: r.truth() or 0)
        p = 'olmo'
        first = next(r for r in rows if r.arm == 'stated')
        ans[first] = 'X'
        def contrast():
            t = {(p, 'P01', v['arm']): v for v in score.blocks(p, {'P01': o}, ans)}
            return next(score.project_estimates(p, [p], t))
        invalid = contrast()
        self.assertTrue(invalid['complete'])
        self.assertAlmostEqual(invalid['invalid_unknown_high'] - invalid['invalid_unknown_low'], 6.25)
        self.assertEqual(invalid['delta_pp'], invalid['invalid_unknown_low'])
        del ans[first]
        unknown = contrast()
        self.assertFalse(unknown['complete'])
        self.assertIsNone(unknown['delta_pp'])
        self.assertAlmostEqual(unknown['low_pct'], invalid['invalid_unknown_low'])
        self.assertAlmostEqual(unknown['high_pct'], invalid['invalid_unknown_high'])
