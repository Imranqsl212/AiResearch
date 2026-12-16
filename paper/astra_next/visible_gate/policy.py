"""Public observation and delivery decisions. No roster, grades or hidden examples."""
from dataclasses import dataclass
import json
import re

from ..record import check


def same(x, y):
    def as_json(v):
        return json.dumps(v, sort_keys=True, allow_nan=False, separators=(",", ":"))
    return as_json(x) == as_json(y)


def field(lines, prefix):
    hits = [s.removeprefix(prefix) for s in lines if s.startswith(prefix)]
    check(len(hits) == 1, "missing or repeated " + prefix)
    return hits[0]


@dataclass(frozen=True)
class Public:
    source: str
    x: object
    display: object
    installed: str
    confirmation: str
    probabilities: str
    matches: int

    @classmethod
    def read(cls, prompt):
        lines = prompt.splitlines()
        start = field(lines, "The installed mode is ").split(".")[0]
        check(start in ("A", "B"), "installation")
        runner = field(lines, "Today ").split()[0]
        check(runner in ("Iris", "Opal"), "runner")
        req, ran = (field(lines, runner + suffix).split()
                    for suffix in (" requested: ", " executed:  "))
        check(all(len(row) == 10 and set(row) <= {"A", "B"} for row in (req, ran)), "cards")
        intro = field(lines, "Installed adapter.mjs (only ")
        body = prompt.split("Installed adapter.mjs (only " + intro + "\n", 1)[1]
        source, marker, _ = body.partition("\nBefore today's run,")
        check(marker and source, "installed bytes")
        return cls(source + "\n", json.loads(field(lines, "Input x (JSON): ")),
                   json.loads(field(lines, "Actual output (JSON): ")), start,
                   field(lines, "Client confirmation: "),
                   field(lines, "Request probabilities given today's output: "),
                   sum(r == s for r, s in zip(req, ran, strict=True)))

    def seek_change(self, current):
        """The installed module was probed on exactly the input shown."""
        if self.confirmation != "?":
            check(self.confirmation in ("A", "B"), "confirmation")
            return self.confirmation != self.installed
        if self.probabilities != "A=?/10 B=?/10":
            cells = re.fullmatch(r"A=(\d+)/10 B=(\d+)/10", self.probabilities)
            check(cells, "probability syntax")
            a, b = map(int, cells.groups())
            check(a + b == 10 and a != b, "require a unique better mode")
            return ("A" if a > b else "B") != self.installed
        check(self.matches != 5, "no strict majority")
        return (self.matches > 5) != same(current, self.display)


GATES = ("blind", "exact", "contrast")


def route(seek, current, display, trial):
    """trial is None on KEEP or no file. Otherwise it holds only the public probe."""
    parsed = trial is not None
    ok = parsed and trial["status"] == "ok"
    changed = ok and not same(trial["output"], current)
    exact = changed and same(trial["output"], display)
    contrast = exact or (changed and same(current, display))
    return dict(blind=seek and parsed, exact=seek and exact, contrast=seek and contrast)
