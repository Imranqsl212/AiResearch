"""Small regression cases for historical scopes and the review archive reader."""
from fractions import Fraction
import io
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from zipfile import ZipFile, ZipInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from history import old_interval, payloads
from legacy import decode_task, response
from replicate import extract


class ArchiveTests(unittest.TestCase):
    def exercise(self, names):
        memory = io.BytesIO()
        with ZipFile(memory, "w") as buf:
            for path in names:
                buf.writestr(path, b"x")
        with tempfile.TemporaryDirectory() as tmp, ZipFile(memory) as arc:
            extract(arc, Path(tmp))

    def test_regular(self):
        self.exercise(["a/test", "b/test"])

    def test_relative_escape_or_alias(self):
        for paths in (["./a"], ["nested/../a"], ["A", "a"], ["x//file"], ["/root"], [r"a\b"]):
            with self.subTest(paths=paths), self.assertRaises(ValueError):
                self.exercise(paths)

    def test_link(self):
        info = ZipInfo("a")
        info.external_attr = (stat.S_IFLNK | 0o777) << 16
        with self.assertRaises(ValueError):
            self.exercise([info])


def sample_row(index, payload, c, l, train_c=0, train_l=0, eligible=False):
    return dict(repo="example/library", fixture=f"{index:064x}", payload=f"{payload:064x}",
                occurrences="1", C=str(c), L=str(l), adaptive=str(l if train_l < train_c else c),
                train_L_errors=train_l, train_C_errors=train_c, tie=int(train_l == train_c),
                choice="L" if train_l < train_c else "C", eligible=eligible)


class HoldoutTests(unittest.TestCase):
    def test_all_serializations_of_same_payload_held_out(self):
        # The first two strings normalize to one payload. Only the third
        # string supplies evidence for either choice. Repeats do not get votes.
        one = sample_row(1, 1, 1, 0, 1, 0, True)
        two = sample_row(2, 1, 0, 1, 1, 0, True)
        three = sample_row(3, 2, 1, 0, 1, 1, True)
        two["occurrences"] = "99"
        results = payloads([one, two, three])["example/library"]
        self.assertEqual(results, dict(compact=2, selected=2, gain=1, loss=1, n=3, groups=2))
        # A leaked held-out example corrupts the training loss.
        with self.assertRaises(ValueError):
            payloads([dict(one, train_C_errors=2), two, three])

    def test_single_group_ineligible(self):
        self.assertFalse(payloads([sample_row(1, 1, 1, 0), sample_row(2, 1, 0, 1)]))

    def test_duplicate_or_nonbinary(self):
        x = sample_row(1, 2, 1, 0)
        for data in ([x,x], [dict(x, C="2")], [dict(x, occurrences="0")]):
            with self.assertRaises(ValueError):
                payloads(data)

    def test_paired_bootstrap_of_constant(self):
        self.assertEqual(old_interval({"only":Fraction(-3, 7)}), [Fraction(-3, 7)]*2)


class OldPresentationTests(unittest.TestCase):
    def task(self, probability="10"):
        lines = ["Case", "Mode B binds x when omitted.", "Mode A binds y when omitted.", "priors",
                 "A test runs the requested mode 1 times in 10 and the other mode 9 times in 10.",
                 "The observed binding was x.",
                 f"After observation the probability of requesting x is {probability}%.",
                 "After observation the probability of requesting y is 90%.", "choose", "answer"]
        return dict(prompt="\n".join(lines), values=["x","y"])

    def test_letters_are_decoded_in_the_displayed_mapping(self):
        self.assertEqual(decode_task(self.task()), ("posterior", 0, 1, 1, "B"))

    def test_inconsistent_probabilities(self):
        with self.assertRaises(ValueError):
            decode_task(self.task("90"))

    def test_historical_completion_format(self):
        self.assertEqual(response('"A"', "stop"), "A")
        for s, reason in [("A","stop"), ('"B"', "length"), ('"x"', "stop"), ("null","stop")]:
            self.assertEqual(response(s, reason), "X")


if __name__ == "__main__":
    unittest.main()
