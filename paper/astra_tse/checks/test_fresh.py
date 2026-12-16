"""Tamper with copies of the observed data. No distribution code runs here."""
from copy import deepcopy
from unittest import TestCase

from . import fresh


class ReceiptTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = fresh.data()

    def setUp(self):
        self.pairs, self.rows, self.totals = deepcopy(self.data)

    def examine(self):
        return fresh.verify(self.pairs, self.rows, self.totals)

    def test_one_missing_record(self):
        del self.pairs[3]
        with self.assertRaisesRegex(ValueError, "table extent"):
            self.examine()

    def test_wrong_choice(self):
        self.pairs[0][0]["task"]["choice"] = 0
        with self.assertRaisesRegex(ValueError, "address"):
            self.examine()

    def test_different_trace(self):
        self.pairs[0][1]["call"]["seen"][0] = ["bool", "False"]
        with self.assertRaisesRegex(ValueError, "trace_equal"):
            self.examine()

    def test_typed_output(self):
        # 7 equals 7.0 in Python. Its JSON representation must still differ.
        obs = self.pairs[0][1]["call"]["observation"]
        self.assertEqual(obs, ["ok",7])
        obs[1] = 7.0
        with self.assertRaisesRegex(ValueError, "result_equal"):
            self.examine()

    def test_well_formed_but_detached(self):
        self.pairs[1][0]["previous"] = self.pairs[0][0]["previous"]
        with self.assertRaisesRegex(ValueError, "request chain"):
            self.examine()

    def test_stale_call_hash(self):
        self.rows[0]["new_digest"] = self.rows[1]["new_digest"]
        with self.assertRaisesRegex(ValueError, "new_digest"):
            self.examine()

    def test_total_cannot_hide_missing_data(self):
        self.totals["unstarted"] = 1
        with self.assertRaisesRegex(ValueError, "denominator"):
            self.examine()

    def test_wrong_last_response(self):
        self.totals["last_response"] = fresh.sign(self.pairs[-2][1])
        with self.assertRaisesRegex(ValueError, "anchor"):
            self.examine()
