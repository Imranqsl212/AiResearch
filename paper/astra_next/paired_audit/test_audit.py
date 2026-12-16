"""Synthetic pairing checks and an offline regression against archived receipts."""
from dataclasses import replace
from itertools import product
from unittest import TestCase

from .audit import BITS, blocks, margins, report, run, square, two
from .records import Turn, prompt_fields, read


def cells(values):
    return [Turn('U01', 0, order, producer, 'B', 'shared', str(producer),
                 str(answer), 'stop', 380, answer, answer)
            for (producer, order), answer in zip(product(BITS, BITS), values, strict=True)]


class TestAudit(TestCase):
    def test_matrix(self):
        for answers in product(BITS, repeat=4):
            rows = cells(answers)
            block = blocks(reversed(rows), 'square')['U01', 0]
            value = square(block)
            a, b, c, d = answers
            self.assertEqual(value['order_reply'], (a != b) + (c != d))
            self.assertEqual(value['display_reply'], (a != c) + (b != d))
            self.assertEqual(value['four_guarded'], int(answers == (0, 1, 0, 1)))
            self.assertEqual(value['four_decodable'], int(a != b and c != d))

    def test_lookups_are_per_display(self):
        table = cells((0, 1, 1, 0))
        value = square(blocks(table, 'square')['U01', 0])
        self.assertEqual((value['four_decodable'], value['four_guarded']), (1, 0))

    def test_incomplete_and_corrupt(self):
        rows = cells((0, 1, 0, 1))
        for bad in (rows[:-1], rows + [rows[0]], rows[:2] + rows[:2],
                    rows[:3] + [replace(rows[-1], common='new context')],
                    rows[:3] + [replace(rows[-1], display='third display')]):
            with self.assertRaises(ValueError):
                blocks(bad, 'square')
        with self.assertRaises(ValueError):
            blocks(rows[::2], 'diagonal')
        with self.assertRaises(ValueError):
            blocks(rows[:2], 'diagonal')

    def test_sharp_completions(self):
        for i, j in product(BITS, BITS):
            rows = cells((i, 0, 0, j))
            known = blocks([rows[0], rows[-1]], 'diagonal')['U01', 0]
            completions = {square(blocks(cells((i, x, y, j)), 'square')['U01', 0])['four_guarded']
                           for x, y in product(BITS, BITS)}
            self.assertEqual(completions, {0, two(known)['both']})

    def test_margins(self):
        attainable = {}
        for x, y in product(list(product(BITS, repeat=4)), repeat=2):
            count = sum(a * b for a, b in zip(x, y))
            attainable.setdefault((sum(x), sum(y)), set()).add(count)
        for (p, r), counts in attainable.items():
            lo, hi = margins(4, p, r)
            self.assertEqual(set(range(lo, hi + 1)), counts)

    def test_rejection_is_not_a_strict_success(self):
        rows = cells((0, 1, 0, 1))
        rows[0] = replace(rows[0], strict=None)
        result = report(rows, 'square', {'U01': 'owner'})
        self.assertEqual((result['four_guarded'], result['four_strict']), (1, 0))

    def test_order_validation(self):
        text = ('Code\nThe installed mode is B.\n'
                'Today Iris ran a mode. Its true output (JSON) was [2].\n'
                'Client confirmation: B\n')
        meta = dict(labels='BA', start=0, confirmation=0, n=5, view='confirmed')
        self.assertEqual(prompt_fields(text, meta)[1], '[2]')
        with self.assertRaises(ValueError):
            prompt_fields(text, dict(meta, confirmation=1))

    def test_archives(self):
        self.assertEqual(run(), read('paired_audit/results.json'))
