"""Small counterexamples for permissive output readers and the two optimistic bounds."""
from itertools import product
from unittest import TestCase

from ..analysis.archive import INVALID, Answer
from ..analysis.formatting import form, limits
from .formatting import possible


def classify(raw, strict=-1, recovered=0):
    return form(Answer(raw, strict, recovered, "stop", 0, "demo", 1), ("None", "False"))


class ReadingTests(TestCase):
    def test_restore_literals(self):
        self.assertEqual(classify(" None ", 0), {"spelling":1})
        self.assertEqual(classify("(None)", 0), {"equivalent":1})
        self.assertEqual(classify('"None"'), {"literal":1, "unquoted":1})
        self.assertEqual(classify("A"), {"letter":1})
        self.assertEqual(classify("```python\nx = None\n```"), {"assignment":1, "fenced":1})
        self.assertEqual(classify('"f(x=None, y=False)"'),
                         {"call":1, "extra_arguments":1, "unquoted":1, "unquoted_call":1})
        self.assertEqual(classify("Not a choice", recovered=-1), {"unresolved":1})

    def test_repeated_wrong_literal(self):
        scores = limits([0, 0], ("None", "None"), (1, 0))
        self.assertEqual([scores[k] for k in ("observed", "credit", "consistent", "lookup")],
                         [1, 1, 1, 1])

    def test_one_unusable_and_one_wrong(self):
        scores = limits([INVALID, 0], ("x", "None"), (0, 1))
        self.assertEqual([scores[k] for k in ("observed", "credit", "consistent", "lookup")],
                         [0, 1, 1, 2])

    def test_same_answer_opposite_requests(self):
        scores = limits([-1, -1], ("True", "True"), (0, 1))
        self.assertEqual([scores[k] for k in ("observed", "credit", "consistent", "lookup")],
                         [0, 2, 1, 1])

    def test_every_outcome_and_orientation(self):
        names = ["old", "new", "X"]
        n = 0
        for target, a, b, collision in product(range(2), range(-1, 2), range(-1, 2), range(2)):
            if collision and a != b:
                continue
            raw = ("str1", "str1" if collision else "str2")
            goals = (target, 1-target)
            s = limits((a, b), raw, goals)
            r = [("menu", text, names[value], names[goal])
                 for value, text, goal in zip((a,b), raw, goals)]
            for key, fixed, shared in (("credit", True, False), ("consistent", True, True),
                                       ("lookup", False, True)):
                self.assertEqual(possible(r, fixed, shared)[0], s[key])
            n += 1
        self.assertEqual(n, 24)

    def test_different_menus_are_different_keys(self):
        items = [("old", "x", "X", "old"), ("new", "x", "X", "new")]
        self.assertEqual(possible(items, True, True), (2, 4))
        self.assertEqual(possible([items[0], ("old", "x", "X", "new")], True, True), (1, 2))
