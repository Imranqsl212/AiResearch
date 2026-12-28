"""Synthetic populations with known behavior for the retrospective analysis."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from design import Task, grid
from factorial import SIGNS, code, project, redraw, signed, switch, terms


class FactorialTests(unittest.TestCase):
    def test_grids_are_bijective(self):
        for equal,mode in product([True,False], ("main","value")):
            for arm in ("hidden","stated","posterior"):
                cells = [signed(x,mode) for x in grid("P01",equal)
                         if x.arm==arm and (mode=="main" or not x.flip)]
                self.assertEqual(len(set(cells)),len(cells))
                names, = {s for s,_ in cells}
                self.assertEqual({p for s,p in cells},set(product(SIGNS,repeat=len(names))))
                self.assertEqual("O" in names, not equal)
                self.assertEqual("L" in names, mode=="main")

    def test_each_signed_product(self):
        names = "LMPOR"
        for signal in terms(names):
            values = {x:-code(names,x,signal) for x in product(SIGNS,repeat=5)}
            b = project(names, values)
            self.assertEqual(b[signal],-1)
            self.assertEqual(sum(abs(v) for v in b.values()),1)
            self.assertEqual(redraw(names, values), F(bool(set(signal)&set("LMP")), 2))
            self.assertEqual(switch(names, values, b, "LM"), len(set(signal)&set("LM"))%2)

    def test_fixed_probability_order(self):
        values = {p:p[2] for p in product(SIGNS,repeat=3)}
        self.assertEqual(redraw("LMP",values), F(1,2))
        self.assertEqual(redraw("LMP",values,{"L","M"}), 0)

    def test_example_conditional(self):
        # Choose A unless observation is from physical file 1.
        y = {(l,o):l if o==-1 else 1 for l,o in product(SIGNS,repeat=2)}
        self.assertEqual(project("LO",y), {"":F(1,2),"L":F(1,2),"O":F(1,2),"LO":F(-1,2)})
        self.assertEqual(redraw("LO",y), F(1,4))

    def test_fixed_menu_position_vs_fixed_letter(self):
        a = Task("P03","posterior",0,0,1,9,0)
        b = a._replace(flip=1,menu=1)
        c = a._replace(flip=1)
        self.assertEqual(signed(a,"main"), ("LMPOR",(-1,-1,-1,1,1)))
        self.assertEqual(signed(b,"main")[1],(1,-1,-1,1,1))
        self.assertEqual(signed(c,"main")[1],(1,1,-1,1,1))

    def test_incomplete_or_nonbinary(self):
        for data in ({(-1,):1}, {(-1,):0,(1,):1}, {(-1,):None,(1,):1},
                     {(-1,):True,(1,):1}):
            with self.assertRaises(ValueError):
                project("L",data)


if __name__=="__main__":
    unittest.main()
