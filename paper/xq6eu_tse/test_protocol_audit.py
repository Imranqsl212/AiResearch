"""Check field coverage, fixed-denominator missingness and quoted intervals."""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from protocol_audit import field_map, limits, scenarios
from records import HERE, Source


class ProtocolLimits(unittest.TestCase):
    def setUp(self):
        self.grid = {(p, k): (4, 8, F(3,8), F(1,4)) for p in (1,2) for k in ("A","B")}

    def test_all_unknown_and_no_missingness(self):
        self.assertEqual(limits(self.grid, set()), (F(1,8), F(1,8), 0, 0, 4, 2, F(1,8), F(1,8)))
        self.assertEqual(limits(self.grid, set(self.grid)), (-1, 1, 16, 32, 0, 0, None, None))

    def test_enumerated_completion(self):
        self.grid[1,"A"] = (8, 16, F(3,4), F(5,8))
        self.grid[2,"B"] = (4, 8, F(3,8), F(7,8))
        keys = list(self.grid)
        for mask in product((0,1),repeat=len(keys)):
            unknown = {k for k,m in zip(keys,mask,strict=True) if m}
            low, high, n, m, known, complete, mean, project = limits(self.grid,unknown)
            totals = []
            for replace in product(((0,1),(0,0),(1,1),(1,0)),repeat=len(unknown)):
                trial = dict(zip(unknown,replace,strict=True))
                total = sum(h-s for h,s in [trial.get(k,self.grid[k][2:]) for k in keys])
                totals.append(F(total,4))
            self.assertEqual((low,high),(min(totals),max(totals)))
            self.assertEqual(known+len(unknown),4)
            self.assertEqual(complete, 2-len({p for p,_ in unknown}))
            self.assertEqual(m,2*n)
            self.assertEqual(n,sum(self.grid[k][0] for k in unknown))
            self.assertEqual(mean is None, known==0)
            self.assertEqual(project is None, complete==0)

    def test_bad_scope(self):
        with self.assertRaises(ValueError):
            limits(self.grid, {(1, "X")})
        self.grid.pop((2,"B"))
        with self.assertRaises(ValueError):
            limits(self.grid, set())

    def test_coverage_and_display(self):
        with Source() as s:
            rows = list(field_map(s))
            self.assertEqual(len(rows), 29)
            self.assertEqual(sum(r["status"] == "empty" for r in rows), 6)
            results = list(scenarios(s))
        text = (HERE/"PROTOCOL_MATRIX.md").read_text(encoding="utf8")
        def display(x, positive=False):
            d = Decimal(str(x)).quantize(Decimal("0.0001"),rounding=ROUND_HALF_UP)
            return ("+" if positive and d>0 else "") + str(d).replace("-","−")
        for r in results:
            cells = [str(r["complete_blocks"]), str(r["complete_projects"]), display(r["block_mean_pp"]),
                     f'{r["hidden_unknown"]} / {r["stated_unknown"]}',
                     display(r["low_pp"]) + " to " + display(r["high_pp"], True)]
            self.assertIn("| "+" | ".join(cells)+" |", text)


if __name__ == "__main__":
    unittest.main()
