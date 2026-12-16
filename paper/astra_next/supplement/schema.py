"""Content primitives shared by the editable supplement and reference render."""
import json
from dataclasses import dataclass, field
from pathlib import Path

from ..record import ROOT, check

HERE = Path(__file__).resolve().parent
TITLE = "When Should a Model Put the Bug Back?"
GROUPS = {"guide": "Reader’s guide", "archive": "Historical selections", "theory": "Decision rules",
          "histories": "History experiments", "engineering": "Software changes",
          "requests": "Clarification", "other": "Additional diagnostics", "audit": "Reproduction"}


def read(name):
    return json.loads((ROOT/name).read_bytes())


@dataclass
class Sheet:
    key: str
    section: str
    title: str
    lead: str
    sources: list
    blocks: list = field(default_factory=list)

    def __post_init__(self):
        check(self.section in GROUPS and 2 <= len(self.sources) <= 5, self.key+" sources")
        for src in self.sources:
            path = (ROOT/src).resolve()
            check(path.is_relative_to(ROOT.parents[1]) and path.is_file(), "missing file "+src)

    def add(self, label, value):
        check(type(value) is str and len(value.strip()) > 1, "empty content")
        self.blocks.append(dict(kind=label, text=value))

    def h(self, value):
        self.add("heading", value)

    def p(self, value):
        self.add("paragraph", value)

    def eq(self, value):
        self.add("identity", value)

    def call(self, value):
        self.add("takeaway", value)

    def table(self, name, header, records, left=1, groups=(), compact=False):
        array = [list(map(str, row)) for row in (header, *records)]
        check(name and len(array) > 1 and all(len(row) == len(header) for row in array), "table size")
        check(all(v.strip() and "\n" not in v and "|" not in v for r in array for v in r), "cell")
        check(all(0 < i < len(array) for i in groups), "group rows")
        self.blocks.append(dict(kind="table", title=name, data=array, left=left,
                                groups=list(groups), compact=compact))

    def record(self, number):
        check(self.blocks and self.blocks[-1]["kind"] != "heading", "empty section")
        return dict(id=self.key, group=self.section, label=GROUPS[self.section], title=self.title,
                    lead=self.lead, blocks=self.blocks, sources=self.sources, page=number)
