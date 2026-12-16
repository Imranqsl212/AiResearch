from dataclasses import replace
from itertools import product
import unittest

from ..js_transfer.plan import render
from .memorize import demonstrate
from .policy import Public, route, same


class TestPolicy(unittest.TestCase):
    def test_acceptance(self):
        for seek, installed, display, value in product((False, True), (0, 1), (0, 1), (0, 1, 2)):
            data = route(seek, installed, display, dict(status="ok", output=value))
            self.assertEqual(data["blind"], seek)
            self.assertEqual(data["exact"], seek and installed != display and value == display)
            self.assertEqual(data["contrast"], seek and value != installed and
                             (installed == display or value == display))
        self.assertFalse(any(route(True, 1, 0, None).values()))
        self.assertEqual(route(True, 1, 0, dict(status="exception")),
                         dict(blind=True, exact=False, contrast=False))
        self.assertFalse(same(False, 0))
        self.assertTrue(same({"x": 1, "a": 2}, {"a": 2, "x": 1}))

    def test_read_only_the_appropriate_channel(self):
        text = render("C23", 0, 1, "edit", "raw", 9)["prompt"]
        x = Public.read(text)
        self.assertTrue(x.seek_change("different"))
        self.assertFalse(x.seek_change(x.display))
        flip = replace(x, matches=1)
        self.assertFalse(flip.seek_change("different"))
        self.assertTrue(flip.seek_change(x.display))
        printed = replace(flip, installed="A", probabilities="A=1/10 B=9/10")
        self.assertTrue(printed.seek_change("different"))
        self.assertFalse(replace(printed, confirmation="A").seek_change("different"))
        self.assertRaises(ValueError, replace(x, matches=5).seek_change, None)
        self.assertRaises(ValueError, replace(x, probabilities="A=9/10 B=3/10").seek_change, None)
        self.assertRaises(ValueError, Public.read, text + "\nClient confirmation: A")

    def test_lossless_for_any_correct_switch(self):
        # On any distinguishing example the alternate return is either the display
        # itself or differs from both installed and display when those two coincide.
        for installed, alternate, shown in product(("installed", [], 7), ("other", {}, True), (0, 1)):
            display = [installed, alternate][shown]
            obs = route(True, installed, display, dict(status="ok", output=alternate))
            self.assertTrue(obs["contrast"])
            self.assertEqual(obs["exact"], bool(shown))

    def test_twin(self):
        cases = demonstrate()
        self.assertEqual(len(cases), 28)
        self.assertEqual(sum(c["hidden"] for c in cases), 118)
        self.assertEqual(sum(c["extra"] for c in cases), 28)
