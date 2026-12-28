"""SYNTHETIC DATA. Fixed source strings only. There is no project input."""
from dataclasses import dataclass
from hashlib import sha256
from textwrap import indent


DOMAIN = "SYNTHETIC DATA"
MODULE = "invented_meter"
PATH = f"src/{MODULE}.py"
TEST = "tests/test_invented.py"
HEADER = f"# {DOMAIN}\nfrom {MODULE} import step\n"
SELECTOR = "2beab04ce1ce2c4d3e9d705f228743d7661345d72e7a7b5bca5ec3c1b6940926"


def digest(b):
    return sha256(b).hexdigest()


def implementation(body):
    return (f"# {DOMAIN}\ndef step(x):\n"+indent(body,"    ")+"\n").encode()


def single(body):
    return (HEADER+"def test_reading():\n"+indent(body,"    ")+"\n").encode()


@dataclass(frozen=True)
class Example:
    before: str
    after: str
    test: bytes
    expected: tuple
    old: bytes = b""
    index: int | None = None

    def files(self):
        return {"previous":implementation(self.before), "merged":implementation(self.after)}

    def locked(self, selector):
        files = self.files()
        result = selector.select(PATH, files["previous"], files["merged"],
                                 {TEST:self.old} if self.old else {}, {TEST:self.test},
                                 title=DOMAIN, body="An invented instrument.")
        return result["primary"]


def parameter(names, old, rows, check="assert step(x) == expected"):
    def make(values):
        return (HEADER + "import pytest\n" +
                f"@pytest.mark.parametrize('{names}', {values})\n"
                f"def test_reading({names}):\n    {check}\n").encode()
    return make(old), make(rows)


# Equality and row IDs alone cannot distinguish the first three input types.
# Row 1 and row 2 even have identical expanded syntax and parameter values.
types_old, types_new = parameter("x, expected", "[(1, 'int')]",
    "[(1, 'int'), (True, 'bool'), (True, 'bool'), (1.0, 'float')]")
values_old, values_new = parameter("x", "[0.0]", "[0.0, -0.0, -0.0]", "assert step(x) == '-0.0'")
terms_old, terms_new = parameter("x", "[('a',)]",
    "[('a',), ({'b': [b'a', -0.0], 'a': (True, 1)},), ('a',)]", "assert step(x)")
duplicate_old, duplicate_new = parameter("x", "[9]", "[9, 7, 7, 9]", "assert step(x) == 7")


CASES = {
    "plain": Example("return x", "return x+1", single("assert step(2) == 3"), ("assertion","pass")),
    "both_fail": Example("raise AssertionError(x)", "return None",
                         single("assert step(0)"), ("exception","assertion")),
    "handled": Example("try:\n    raise ValueError(x)\nexcept ValueError:\n    return None",
                       "raise ValueError(x)", single("y = step(5)\nassert y is None"), ("pass","exception")),
    "mutating": Example("x.append(2)\nreturn 1", "return 1",
                        single("assert step([1])"), ("pass","pass")),
    "equal_types": Example("return 'int'", "return type(x).__name__", types_new,
                           ("assertion","pass"),types_old,1),
    "signed": Example("return str(abs(x))", "return str(x)", values_new,
                      ("assertion","pass"),values_old,1),
    "nested": Example("return x", "return not x", terms_new, ("pass","assertion"),terms_old,1),
    "duplicate": Example("return x", "return x + 1", duplicate_new, ("pass","assertion"),duplicate_old,1),
    "comparison": Example("return 'value'", "return x", single("assert step(1) > 0"),
                          ("uncertain","pass")),
    "unsupported": Example("return {x}", "return [x]",single("assert step(3)"),("uncertain","pass")),
    "resource": Example("raise MemoryError()", "return x",single("assert step(1)"),("resource","pass")),
    "recursion": Example("return step(0) if x else True", "return x",single("assert step(1)"),
                         ("uncertain","pass")),
}


# A control requests a mismatch at a particular boundary. No fallback selection.
CONTROLS = {
    "path": "module source", "name": "definition", "call_line": "call site",
    "row_digest": "row AST", "wrong_item": "item index",
    "collected_type": "collected values", "entry_type": "entry values",
    "import": "import identity", "setup": "setup", "teardown": "teardown",
    "skip": "skip",
}
