"""Independent checks of published CSV positions, value collisions and rounding."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trace_value as t


class TraceValue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = t.ledger()

    def test_announced_coverage(self):
        self.assertEqual(len(self.data), 1914)
        self.assertEqual(len(t.select(self.data, pdf="manuscript")), 329)
        self.assertEqual(len(t.select(self.data, pdf="appendix")), 1585)
        self.assertEqual(len({r["file"] for r in self.data}), 69)
        self.assertEqual(len({r["key"] for r in self.data}), 1695)

    def test_duplicate_display_uses_context(self):
        matches = t.select(self.data,value="−0.75")
        self.assertEqual([r["occurrence"] for r in matches],["5","82","570","732","1330"])
        a, = t.select(matches,pdf="manuscript",page=1)
        b, = t.select(matches,pdf="appendix",page=10)
        self.assertEqual(a["value"],"-0.75")
        self.assertEqual(b["value"],"-0.74546485")
        self.assertIn("Rnj",t.describe(a))
        self.assertIn("373",t.describe(b))
        self.assertFalse(t.select(self.data,pdf="manuscript",page=1,value="-0.74546485"))

    def test_scope_and_key(self):
        a, = t.select(self.data,occurrence=3,claim="scope",key="risks/panel/hidden")
        self.assertEqual((a["printed"],a["location"]),("34.17","row 2 / risk_pct"))
        self.assertEqual(t.select(self.data, occurrence=3, key="risks/panel/stated"),[])
        self.assertEqual(len(t.select(self.data, key="projects/P03/")),4)
        self.assertEqual(t.select(self.data, occurrence=0),[])
        self.assertEqual(t.select(self.data, value="6,228", occurrence=2)[0]["value"],"6228")

    def test_order_sensitivity(self):
        row, = t.select(self.data, claim="sequence", pdf="manuscript", value="73")
        self.assertEqual(row["key"],"sequence_summary/rows/panel/all/uncovered_1")
        self.assertEqual(row["page"], "6")
        self.assertEqual(t.select(self.data, claim="sequence", pdf="appendix",value="9")[0]["key"],
                         "sequence_summary/rate_distinct/panel/all/uncovered_1")

    def test_decimal_ties(self):
        for raw, shown in (("-0.0049999999999999999","0.00"),("0.005","0.01"),
                           ("-0.005","-0.01"),("1.245","1.25"),("99.999","100.00")):
            self.assertEqual(t.display(raw,"2"),shown)
        self.assertEqual(t.display("-150000","g"),"-150,000")
        for value,rule in (("2026-12-22T14:24:45+06:00","utc"),("01ab","h"),("1","d")):
            with self.assertRaises(ValueError):
                t.display(value,rule)

    def test_malformed_rows(self):
        for raw in (b"a,a\n0,1\n", b"a,b\n1\n", b"a\nx,y\n"):
            with self.assertRaises(ValueError):
                t.rows(raw)
        for pos in ("row 1 / display","row 3 / display","row 0 / display"):
            with self.assertRaises(ValueError):
                t.read_value([{"display":"10"}],pos)
        with self.assertRaises(ValueError):
            t.fields([("a",1),("a",1)])

    def test_tamper_probes(self):
        saved = Path.read_bytes
        def run(name, before, after, error):
            def alter(f):
                raw=saved(f)
                if f.name == name:
                    self.assertIn(before, raw)
                    return raw.replace(before,after,1)
                return raw
            with patch.object(Path,"read_bytes",alter), self.assertRaisesRegex(ValueError,error):
                t.ledger()
        run("printed.csv",b",34.17,",b",34.92,","occurrence 3")
        run("claims.csv",b"row 2 / risk_pct",b"row 3 / risk_pct","occurrence 3")
        run("summary.json",b"{", b"{ ","source digest")
        run("printed.csv",b"manuscript.tex,10,93",b"manuscript.tex,10,94","index mismatch")


if __name__ == "__main__":
    unittest.main()
