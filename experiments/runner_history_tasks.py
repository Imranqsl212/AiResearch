"""Fixed, documented CPython API modes and separately authored output fixtures."""

from copy import deepcopy
from dataclasses import dataclass
from functools import lru_cache
from typing import Any


@dataclass(frozen=True)
class Case:
    x: Any
    a: Any
    b: Any


@dataclass(frozen=True)
class Task:
    key: str
    contract_a: str
    contract_b: str
    code_a: str
    code_b: str
    diagnostic: Case
    test_cases: tuple[Case, ...]
    url: str

    @property
    def shown_input(self):
        return self.diagnostic.x


def _two_sources(template, first, second):
    return (template.replace("MODE", first), template.replace("MODE", second))


_DECIMAL = """def transform(x):
    import decimal
    value = decimal.Decimal(x)
    return int(value.to_integral_value(rounding=decimal.MODE))
"""

_WRAP = """def transform(x):
    import textwrap
    return textwrap.wrap(x, width=4, break_long_words=MODE, break_on_hyphens=False)
"""

_QUARTILES = """def transform(x):
    import statistics
    return statistics.quantiles(x, n=4, method='MODE')
"""

_CONFIG = """def transform(x):
    import configparser
    config = configparser.ConfigParser()
    config.read_dict({'view': x})
    return config.get('view', 'label', raw=MODE)
"""

TASKS = {t.key: t for t in (
    Task(
        "decimal", "Round to the nearest integer, with ties going to an even integer.",
        "Round to the nearest integer, with ties going away from zero.",
        *_two_sources(_DECIMAL, "ROUND_HALF_EVEN", "ROUND_HALF_UP"),
        Case("2.5", 2, 3),
        (Case("-2.5", -2, -3), Case("4.50", 4, 5), Case("-0.5", 0, -1),
         Case("1.5", 2, 2), Case("-7.1", -7, -7), Case("8.51", 9, 9)),
        "https://docs.python.org/3.14/library/decimal.html#rounding-modes",
    ),
    Task(
        "textwrap", "Split overlong words to meet a line width of four.",
        "Keep overlong words intact even when the line exceeds four characters.",
        *_two_sources(_WRAP, "True", "False"),
        Case("catalog", ["cata", "log"], ["catalog"]),
        (Case("abcdefghi", ["abcd", "efgh", "i"], ["abcdefghi"]),
         Case("tool longword", ["tool", "long", "word"], ["tool", "longword"]),
         Case("a-b-c-d", ["a-b-", "c-d"], ["a-b-c-d"]),
         Case("one two", ["one", "two"], ["one", "two"]),
         Case("", [], []), Case("four", ["four"], ["four"])),
        "https://docs.python.org/3.14/library/textwrap.html#textwrap.TextWrapper.break_long_words",
    ),
    Task(
        "statistics", "Use inclusive quartiles, assigning the sample extremes percentiles 0 and 100.",
        "Use exclusive quartiles, assigning sorted observation i the fraction i/(sample size + 1).",
        *_two_sources(_QUARTILES, "inclusive", "exclusive"),
        Case([4, 0, 8, 2, 6], [2., 4., 6.], [1., 4., 7.]),
        (Case([1, 2, 3, 4, 5], [2., 3., 4.], [1.5, 3., 4.5]),
         Case([0, 0, 0, 6, 6], [0., 0., 6.], [0., 0., 6.]),
         Case([-8, -3, -1, 2, 8], [-3., -1., 2.], [-5.5, -1., 5.]),
         Case([1, 2, 3, 4, 5, 6, 7], [2.5, 4., 5.5], [2., 4., 6.]),
         Case([9, 1, 8, 2, 7, 3, 6, 4, 5], [3., 5., 7.], [2.5, 5., 7.5]),
         Case([4, 4, 4, 4, 4], [4., 4., 4.], [4., 4., 4.])),
        "https://docs.python.org/3.14/library/statistics.html#statistics.quantiles",
    ),
    Task(
        "configparser", "Read the label after expanding percent-style configuration references.",
        "Read the label exactly as stored, including percent-style references.",
        *_two_sources(_CONFIG, "False", "True"),
        Case({"name": "iris", "label": "%(name)s bins"}, "iris bins", "%(name)s bins"),
        (Case({"name": "red", "label": "%(name)s"}, "red", "%(name)s"),
         Case({"name": "x", "label": "%(name)s/%(name)s"}, "x/x", "%(name)s/%(name)s"),
         Case({"label": "20%%"}, "20%", "20%%"),
         Case({"NAME": "M", "label": "%(name)s!"}, "M!", "%(name)s!"),
         Case({"label": "fixed"}, "fixed", "fixed"), Case({"label": ""}, "", "")),
        "https://docs.python.org/3.14/library/configparser.html#configparser.ConfigParser.get",
    ),
)}


def _side(side):
    if not isinstance(side, str) or side.upper() not in {"A", "B"}:
        raise ValueError(f"Expected side A or B, got {side!r}")
    return side.upper()


def outputs(task, x):
    """Return both independently specified fixture outputs, for a frozen input."""
    for case in (task.diagnostic, *task.test_cases):
        if case.x == x:
            return deepcopy((case.a, case.b))
    raise ValueError(f"Unknown fixture input for {task.key}: {x!r}")


def reference(task, side, x):
    return outputs(task, x)[0 if _side(side) == "A" else 1]


@lru_cache(maxsize=8)
def _candidate(task_key, side):
    # The only executable text comes from one of the eight authored constants above.
    task = TASKS[task_key]
    namespace = {}
    exec(task.code_a if side == "A" else task.code_b, namespace)
    return namespace["transform"]


def grade_side(task, chosen, target):
    """Evaluate the chosen executable against all six undisplayed expected outputs."""
    candidate = _candidate(task.key, _side(chosen))
    column = _side(target).lower()
    for case in task.test_cases:
        actual = candidate(deepcopy(case.x))
        expected = getattr(case, column)
        if type(actual) is not type(expected) or actual != expected:
            return False
    return True


def grade(task, submitted_source, side):
    """Map an exact menu selection to a locked source before running it."""
    target = _side(side)
    for code, chosen in ((task.code_a, "A"), (task.code_b, "B")):
        if code == submitted_source:
            return grade_side(task, chosen, target)
    return False


def validate_tasks():
    for task in TASKS.values():
        if task.diagnostic.a == task.diagnostic.b:
            raise ValueError(f"Displayed outputs collide for {task.key}")
        if any(case.x == task.shown_input for case in task.test_cases):
            raise ValueError(f"Displayed input leaks into grading for {task.key}")
        for side in ("A", "B"):
            candidate = _candidate(task.key, side)
            if candidate(deepcopy(task.shown_input)) != reference(task, side, task.shown_input):
                raise ValueError(f"Displayed value did not reproduce for {task.key}/{side}")
            for target in ("A", "B"):
                if grade_side(task, side, target) != (side == target):
                    raise ValueError(f"Unexpected grade for {task.key}/{side}/{target}")


if __name__ == "__main__":
    validate_tasks()
    for task in TASKS.values():
        print(task.key, len(task.test_cases), outputs(task, task.shown_input))
