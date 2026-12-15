import csv
import io
import itertools
from pathlib import Path
import unittest

if __package__:
    from . import check
else:
    import check


def one_axis(slots, alignment):
    # At b=0 each absent bit adds an interval of width one. With all
    # disagreements allowed, donor bits contribute intervals as well.
    v = [s for s in slots if s.align == alignment]
    fixed = sum(s.observed for s in v)
    left = fixed - sum(s.gap == -1 for s in v)
    right = fixed + sum(s.gap == 1 for s in v)
    lo = left + sum(s.donor == int(s.gap > 0) for s in v if s.donor is not None)
    hi = lo + sum(s.gap != 0 and s.donor is None for s in v)
    return {x: max(lo - x, x - hi, 0) for x in range(left, right + 1)}


class SlotTests(unittest.TestCase):
    def test_enumeration(self):
        slots = [check.Slot(k, "repair", 1, s, y, False)
                 for k, s, y in itertools.product((-1, 1), (-1, 1), (None, 0, 1))]
        brute = {}
        for bits in itertools.product((0, 1), repeat=len(slots)):
            d = z = cost = 0
            for s, y in zip(slots, bits):
                d += 1 + s.gap * y
                z += s.align * (1 + s.gap * y)
                cost += s.donor is not None and s.donor != y
            brute[d, z] = min(brute.get((d, z), 99), cost)
        self.assertEqual(check.attainable(slots), brute)

    def test_joint_geometry(self):
        for (model, effort), panel in check.panels().items():
            slots = check.reconstruct(panel)
            for initial in ("all", "preserve", "repair"):
                subset = [s for s in slots if initial == "all" or s.initial == initial]
                plus, minus = (one_axis(subset, k) for k in (1, -1))
                exact = {(a + n, a - n): ca + cn
                         for a, ca in plus.items() for n, cn in minus.items()}
                self.assertEqual(exact, check.attainable(subset))
                if initial != "preserve":
                    d = 2 if (model, effort) == ("gpt-6-luna", "low") else (
                        100 if initial == "all" else 54)
                    self.assertEqual([exact[d, z] for z in (-2, 0, 2)], [0, 0, 0])

    def test_every_budget_and_saved_results(self):
        results = list(check.rows(full=True))
        self.assertEqual(len(results), 1 + 4 * 9 * 59)
        compact = io.StringIO()
        writer = csv.writer(compact, lineterminator="\n")
        writer.writerow(results[0])
        for _, group in itertools.groupby(results[1:], key=lambda r: r[:4]):
            rows = list(group)
            writer.writerows((rows[0], rows[-1]))
            for b, row in enumerate(rows):
                self.assertEqual(row[8], b)
                self.assertEqual(row[-1], {"target": "+", "other": "-", "all": "-0+"}[row[3]])
                for j in (9, 11):
                    self.assertEqual(row[j], max(rows[0][j] - b, rows[-1][j]))
                    self.assertEqual(row[j + 1], min(rows[0][j + 1] + b, rows[-1][j + 1]))
        self.assertEqual(compact.getvalue(), Path(__file__).with_name("bounds.csv").read_text())


if __name__ == "__main__":
    unittest.main()
