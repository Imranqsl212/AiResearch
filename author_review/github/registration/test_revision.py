"""Invented Git identities and hashes. No repository content or test execution."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from revision import compare


class Delta(unittest.TestCase):
    def setUp(self):
        self.a, self.b, self.c = [("100644", str(i)*64) for i in range(3)]
        self.py = ("a/example.py", "implementation", self.a, self.b)
        self.test = ("tests/unit.py", "test", None, self.c)
        self.docs = ("example.md", "documentation", self.c, None)
        self.x, self.y, self.z = [k*40 for k in "abc"]
        self.record = dict(strategy="merge", target_before=self.x, final_head=self.y,
                           merge=self.z, parents=(self.x, self.y), independent_base=True,
                           pr_delta=[self.py, self.docs, self.test],
                           merged_delta=[self.test, self.py, self.docs])

    def test_symmetric_net_change(self):
        for change in ({}, dict(strategy="squash", parents=[self.x])):
            self.assertEqual(compare(**(self.record | change)),
                             (self.py[0], self.a[1], self.b[1]))

    def test_unsupported_parent_history(self):
        for change in (dict(strategy="rebase"), dict(parents=(self.y, self.x)),
                       dict(parents=(self.x,)), dict(target_before=self.z),
                       dict(merge=self.x), dict(merge="bad"), dict(independent_base=None),
                       dict(parents=(self.x, self.y, "d"*40))):
            with self.assertRaises(ValueError):
                compare(**(self.record | change))

    def test_partial_change_or_wrong_base(self):
        for delta in ([self.py], [self.py, self.py, self.test, self.docs],
                      [(*self.py[:2], self.c, self.b), self.test, self.docs]):
            with self.assertRaises(ValueError):
                compare(**(self.record | dict(merged_delta=delta)))

    def test_disallowed_changes_even_when_equal(self):
        for rows in ([], [self.docs], [self.py, ("b.py", *self.py[1:])],
                     [("a.py","implementation",None,self.a)],
                     [("a.py","implementation",self.a,self.a)],
                     [("a.py","implementation",self.a,("120000", "a"*64))],
                     [self.py, ("../b.md", "documentation", self.a, None)],
                     [self.py, ("b.md", "build", self.a, self.b)]):
            with self.assertRaises(ValueError):
                compare(**(self.record | dict(merged_delta=rows, pr_delta=rows)))


if __name__ == "__main__":
    unittest.main()
