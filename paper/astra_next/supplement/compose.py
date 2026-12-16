"""Emit and check the same semantic content in a text edition and a PDF input."""
from argparse import ArgumentParser
from itertools import groupby
import json

from ..record import check, digest
from .schema import HERE, TITLE, GROUPS, Sheet
from .archive import archive
from .theory import theory
from .histories import histories
from .cycle import cycle
from .callers import callers
from .engineering import engineering
from .pilot import pilot
from .evidence import private, messages
from .replies import replies
from .signal import information
from .power import power
from .reproduce import reproduce
from .questions import questions
from .closed import instructions, account, checks
from .auxiliary import auxiliary
from .adapters import adapters
from .optin import optin
from .examples import examples
from .specificity import specificity
from .location import location
from .real_defaults import defaults
from .bindings import releases


POINTS = {"archive": "What the old choices can identify",
          "theory": "Optimal actions and short logs",
          "histories": "What changed with the display fixed",
          "engineering": "Code, interfaces and execution checks",
          "requests": "Question costs and delivered changes",
          "other": "Roles, forecasts and JavaScript adapters",
          "audit": "Power, replay and testing a new model"}


def guide(items):
    p = Sheet("guide", "guide", "When should a model put the bug back?",
              "Technical supplement   /   Choosing and editing code from execution logs",
              ["article/blind.md", "supplement/compose.py", "Makefile"])
    p.p("Suppose the installed sorter keeps duplicates. The log shows one copy of each key. The user might need a sorted list or an index of unique keys. Was the example chosen because it served this user? A truthful display can support either action. The pages below give the denominators, decision rules and tests behind that distinction.")
    entries = []
    for key, group in groupby(items, key=lambda x: x["group"]):
        subset = list(group)
        entries.append([subset[0]["id"], subset[0]["page"], subset[-1]["page"], GROUPS[key], POINTS[key]])
    check([e[3] for e in entries] == [GROUPS[k] for k in POINTS if any(x["group"]==k for x in items)],
          "section order")
    p.blocks.append(dict(kind="contents", rows=entries))
    p.h("Three scores answer different questions")
    p.p("Following records whether the respondent selected the program that printed the example. Policy agreement compares a decision with the best expected action under stated costs and information. Contract success asks if the delivered behavior works for the client. Only the last measure penalizes a good intention that produces a broken file.")
    p.p("The original service panel, local screens, history interventions and software changes have different sampling frames. Read the denominators within each section. All new empirical comparisons are exploratory. The proofs concern finite schedules and explicit decision models.")
    p.call("Select a section above to jump to its first page. Use the title at the foot of any later page to return here. File references start at the same directory in either review copy. The text edition links to the underlying records.")
    return p.record(1)


def compose():
    sheets = [p for f in (archive, theory, histories, private, cycle, callers, engineering, specificity, pilot, optin, examples, location, defaults, messages, releases, replies, information, questions, instructions, auxiliary, adapters, power, account, checks, reproduce) for p in f()]
    parts = [p.record(i) for i,p in enumerate(sheets, 2)]
    doc = [guide(parts), *parts]
    check(len(set(p["id"] for p in doc)) == len(doc), "page identifiers")
    return doc


def markdown(doc):
    lines = ["# "+TITLE, "", "Technical supplement · [PDF](../output/pdf/supplement.pdf)", ""]
    for p in doc:
        lines.extend(['<a id="s-'+p["id"]+'"></a>', "",
                      f'## S{p["page"]:02d}   {p["title"]}', "", "**"+p["lead"]+"**", ""])
        for e in p["blocks"]:
            if e["kind"] == "table":
                header, *body = e["data"]
                lines.extend(["**"+e["title"]+"**", ""])
                sep = ["---" if j<e["left"] else "---:" for j in range(len(header))]
                for cells in (header,sep,*body):
                    lines.append("| "+" | ".join(cells)+" |")
            elif e["kind"] == "contents":
                for key,a,b,title,description in e["rows"]:
                    num = f"S{a:02d}" if a==b else f"S{a:02d}–S{b:02d}"
                    lines.append(f"- [{num}   {title}](#s-{key})   {description}")
            else:
                prefix = {"heading":"### ", "identity":"    ", "takeaway":"> ", "paragraph":""}[e["kind"]]
                lines.append(prefix+e["text"])
            lines.append("")
        links = [f"[{name}](../{name})" for name in p["sources"]]
        if p["page"] > 1:
            links.append("[Contents](#s-guide)")
        lines.extend([" · ".join(links), "", "---", ""])
    return "\n".join(lines[:-2])


def main():
    parser = ArgumentParser()
    parser.add_argument("--write", action="store_true")
    opts = parser.parse_args()
    doc = compose()
    outputs = {"pages.json":json.dumps(doc, ensure_ascii=False, indent=2)+"\n",
               "notes.md":markdown(doc)}
    for name, value in outputs.items():
        file = HERE/name
        if opts.write:
            file.write_bytes(value.encode("utf8"))
        check(file.read_bytes() == value.encode("utf8"), "changed "+name)
    print(dict(sheets=len(doc), tables=sum(b["kind"]=="table" for p in doc for b in p["blocks"]),
               hash=digest(outputs["pages.json"])))


if __name__ == "__main__":
    main()
