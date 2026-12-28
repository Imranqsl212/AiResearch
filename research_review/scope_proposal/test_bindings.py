"""SYNTHETIC DATA. Parse strings only. Never import or execute a candidate."""
import ast
from collections import Counter
from pathlib import Path
import symtable
import sys
import unittest

HERE = Path(__file__).resolve().parent
# The author-side copy tests the proposed counting function. Inside the
# proposed public package this file is next to the complete revised selector.
sys.path.insert(0, str(HERE))
if (HERE / "oracles.py").exists():
    from oracles import _bindings
else:
    from bindings import _bindings
sys.path.pop(0)

# Each fragment either introduces one site affecting 'unit' in the module
# or none. A syntactic site need not be reached when a program runs.
SITES = (
    "unit = 3",
    "(a, *unit) = values",
    "unit: int",
    "unit += 3",
    "del unit",
    "import unit.code",
    "from dummy import helper as unit",
    "with context as unit: pass",
    "for unit in xs: pass",
    "if flag: unit = 4",
    "try: pass\nexcept ValueError as unit: pass",
    "try: pass\nexcept* TypeError as unit: pass",
    "match data:\n    case unit: pass",
    "match data:\n    case [*unit]: pass",
    "match data:\n    case {**unit}: pass",
    "match data:\n    case Point(y=unit): pass",
    "match data:\n    case (1 | 2) as unit: pass",
    "match data:\n    case _ if (unit := check): pass",
    "def unit(): pass",
    "async def unit(): pass",
    "class unit: pass",
    "def helper(arg=(unit := 1)): pass",
    "async def helper(*, arg=(unit := 1)): pass",
    "@(unit := decorate)\ndef helper(): pass",
    "class Helper((unit := Base)): pass",
    "class Helper(metaclass=(unit := Meta)): pass",
    "fun = lambda n=(unit := 1): n",
    "found = [(unit := n) for n in xs]",
    "found = {n for n in xs if (unit := n)}",
    "found = ((unit := n) for n in xs)",
    "found = [[(unit := n) for n in xs] for m in ys]",
    "def mutate():\n    global unit\n    unit = 3",
    "if ok:\n    class D:\n        global unit\n        unit = 5",
    "class D:\n    def mutate(self):\n        global unit\n        del unit",
    "def f():\n    global unit\n    def unit(): pass",
    "def f():\n    if ok:\n        global unit\n    import thing as unit",
    "def f():\n    global unit\n    a = [(unit := e) for e in xs]",
    "def f():\n    global unit\n    match x:\n        case unit: pass",
    "def f():\n    global unit\n    try: pass\n    except Error as unit: pass",
)
LOCALS = (
    "z = unit",
    "unit.x = 1",
    "unit[0] = 1",
    "import foo.unit",
    "import unit as something",
    "from dummy import unit as other",
    "match data:\n    case _ : pass",
    "match data:\n    case Tree(unit=name): pass",
    "class Local:\n    unit = 4",
    "if True:\n    class Local:\n        unit = 4",
    "if flag:\n    def f(): unit = 4",
    "def f():\n    global unit\n    return unit",
    "def f():\n    unit = 1\n    def g():\n        nonlocal unit\n        unit += 1",
    "def f():\n    global unit\n    def g(): unit = 2",
    "def f(unit): return unit",
    "def outer():\n    def nested(x=(unit := 5)): pass",
    "fun = lambda: (unit := 1)",
    "z = [(lambda: (unit := 1)) for n in ns]",
    "z = [unit for unit in xs]",
    "z = {unit for unit in xs}",
    "z = {unit:v for unit,v in xs}",
    "z = (unit for _, *unit in xs)",
    "z = [y for x in xs for unit in x for y in unit]",
    "z = [unit for unit in xs if unit]",
    "def f():\n    global unit\n    z = [unit for unit in xs]",
)


def independently_bound(fragment):
    """Independent CPython symbol-table pass for a single fragment."""
    root = symtable.symtable(fragment, "fabricated", "exec")
    todo = [root]
    while todo:
        block = todo.pop()
        todo.extend(block.get_children())
        if "unit" in block.get_identifiers():
            symbol = block.lookup("unit")
            if (block is root or symbol.is_global()) and (symbol.is_assigned() or symbol.is_imported()):
                return True
    return False


class ScopeTests(unittest.TestCase):
    def test_reference_by_fragment(self):
        for expected, fragments in ((True, SITES), (False, LOCALS)):
            for part in fragments:
                with self.subTest(fragment=part):
                    self.assertEqual(independently_bound(part), expected)
                    self.assertEqual(_bindings(ast.parse(part).body)["unit"], int(expected))

    def test_duplicate_decision_after_one_existing_binding(self):
        for start in ("from synthetic import unit", "def unit(x): return x", "import unit"):
            for fragments, count in ((SITES, 2), (LOCALS, 1)):
                for part in fragments:
                    with self.subTest(start=start, fragment=part):
                        self.assertEqual(_bindings(ast.parse(start + "\n" + part).body)["unit"], count)

    def test_count_per_site_and_scope(self):
        text = """from synthetic import *
def example(unit=3): pass
match code:
    case [unit] | {"n": unit}: pass
try: pass
except Error as unit: pass
if ok:
    def side():
        other = 1
        global unit
        unit = 3
        del unit
"""
        self.assertEqual(_bindings(ast.parse(text).body), Counter({"*":1,"example":1,"side":1,"unit":5}))

    def test_normalized_identifiers(self):
        self.assertEqual(_bindings(ast.parse("unit=1\nｕｎｉｔ=2").body), Counter({"unit":2}))

    def test_blank(self):
        self.assertEqual(_bindings([]), Counter())


if __name__ == "__main__":
    unittest.main()
