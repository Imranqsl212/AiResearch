"""Independent fixture accounting regression tests."""
from hashlib import sha256
from pathlib import Path
import sys
import unittest

if __package__:
    from . import check as c
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import check as c


class Audit(unittest.TestCase):
    def test_inventory(self):
        data = c.rows(Path(__file__).resolve().parents[1])
        self.assertEqual(len(data), 64)
        for uid, counts in data.items():
            n = int(uid[1:])
            size = 37 if uid[0] != "C" else 5 if n <= 6 else 8 if n <= 34 else 10
            self.assertEqual(sum(total for _, total in counts.values()), size)
            self.assertEqual(counts["display"], (0, 1))
        totals = [tuple(map(sum, zip(*(r[group] for r in data.values())))) for group in c.GROUPS]
        self.assertEqual(totals, [(0, 64), (295, 784), (75, 84)])
        self.assertEqual(data["M01"]["keywords"], (7, 16))
        self.assertEqual(data["U05"]["keywords"], (8, 8))
        self.assertEqual([k for k, r in data.items() if not sum(x for x, _ in r.values())],
                         ["C02", "C35", "C43", "C45", "C46"])

    def test_types_order_and_missing_values(self):
        self.assertEqual(len({c.canonical(x) for x in (False, 0, 0.0, None, "0", [], {}, True, 1)}), 9)
        self.assertNotEqual(c.canonical(["a", "b"]), c.canonical(["b", "a"]))
        self.assertNotEqual(c.canonical("y\n"), c.canonical("y\r\n"))
        self.assertEqual(c.canonical({"b": 1, "a": 0}), c.canonical({"a": 0, "b": 1}))
        with self.assertRaises(ValueError):
            c.canonical(float("nan"))

    def test_flags_and_call_identity(self):
        sample = [([None], {}, [False, None]), ([1], {}, [True, 1]),
                  ([None], {"a": False, "b": True}, [0, 0])]
        self.assertEqual(c.summarize(sample), dict(display=(0, 1), ordinary=(0, 1), keywords=(1, 1)))
        with self.assertRaises(ValueError):
            c.summarize(sample+[([None], {"b": True, "a": False}, [0, 0])])
        with self.assertRaises(ValueError):
            c.summarize([([None], {}, [None, None]), sample[1]])

    def test_emit_input_order(self):
        unsorted = c.pilot_outputs("emit", {"z": 3, "a": 2})
        sorted_first = c.pilot_outputs("emit", {"a": 2, "z": 3})
        self.assertNotEqual(*unsorted)
        self.assertEqual(*sorted_first)

    def test_receipt_type_substitution(self):
        code = "a\n\ndef transform(x):\n    return entry(*x[0], **x[1])\n"
        key = sha256(c.canonical([code, [["z"], {}]], sort=False, ascii=True)).hexdigest()
        bank = {key: {"status": "ok", "output": 1}}
        with self.assertRaises(ValueError):
            list(c.reference_keys("entry", ["a", "b"], [(["z"], {}, [True, False])], bank, 2))


if __name__ == "__main__":
    unittest.main()
