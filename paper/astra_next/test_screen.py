import unittest
from . import screen
from .screen_score import paired
from .record import build


class FactorialControl(unittest.TestCase):
    def test_programs(self):
        for case in screen.CASES:
            for i in [0,1]:
                env = {}
                exec(screen.code(case, i), env)  # Fixed authored controls only
                for x, results in screen.examples(case):
                    self.assertEqual(env["transform"](x), results[i])

    def test_delivery(self):
        for label in ["q","g","t"]:
            samples = build("screen_"+label, label, screen.plan(label))
            self.assertEqual(len(samples), 80)
            for i in range(0,80,5):
                block = samples[i:i+5]
                self.assertEqual({s["meta"]["arm"] for s in block}, set(screen.ARMS))
                self.assertEqual(len({(s["meta"]["case"],s["meta"]["installed"],
                                       s["meta"]["required"]) for s in block}), 1)
                for sample in block:
                    m = sample["meta"]
                    start = screen.code(m["case"],m["installed"])
                    other = screen.code(m["case"],1-m["installed"])
                    self.assertIn(start, sample["prompt"])
                    self.assertEqual(other in sample["prompt"], m["arm"] == "choice")

    def test_transitions(self):
        a = {("a",0,0):True, ("b",1,0):False}
        b = {("a",0,0):False, ("b",1,0):True}
        stats = paired(a,b)
        self.assertEqual(stats["working"]["10"],1)
        self.assertEqual(stats["faulty"]["01"],1)
        b.popitem()
        with self.assertRaises(ValueError):
            paired(a,b)
