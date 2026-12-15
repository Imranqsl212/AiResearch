"""Measure ambiguity of fixed reference returns. Read no model data."""
from collections import Counter
from dataclasses import dataclass
import json

from ..corpus import load
from ..deploy.rules import Evidence, screen, equal
from ..migrations.fixtures import UIDS, examples
from ..record import ROOT, check, dump
from ..transfer.checks import checks, corpus
from .rule import compatible, Relation


@dataclass(frozen=True)
class Case:
    key: str
    root: str
    language: str
    # First example, other no-keyword rows, other keyword rows.
    # A True denotes a shared return.
    flags: tuple[tuple[bool, ...], ...]

    def counts(self):
        return {name:(sum(row),len(row))
                for name,row in zip(("display","ordinary","keywords"), self.flags, strict=True)}


def sources():
    for i,item in enumerate(load().values(),1):
        yield f"C{i:02d}", [([e['input']],{},e["outputs"]) for e in item["examples"]]
    for k in corpus():
        yield k, [(args,kw,pair) for kind,(args,kw),pair in checks(k) if kind!="override"]
    for k in UIDS:
        yield k, [(r["args"],r["kwargs"],r["outputs"]) for r in examples(k)]


def observe(rows):
    flags = [[],[],[]]
    for j,(args,kwargs,pair) in enumerate(rows):
        same = dump(pair[0])==dump(pair[1])
        check(len(pair)==2 and equal(*pair)==same,"reference value equivalence")
        # Hypothetically submit the other exact reference in both directions.
        # Cross both producers. Only the three returns enter the original gate.
        for side in (0,1):
            perfect = {"status":"ok","output":pair[1-side]}
            for display in pair:
                e = Evidence(args,display,pair[side],None)
                reason = screen(e,perfect)
                check(reason==("unchanged" if same else "pass"),"screen on a valid reference")
                for relation in (Relation.UNKNOWN,Relation.SHARED if same else Relation.DISTINGUISHES):
                    check(compatible(pair[side],display,pair[1-side],relation),
                          "safe gate failed on a valid reference")
        flags[0 if not j else 2 if kwargs else 1].append(same)
    check(flags[0]==[False] and flags[1],"missing display or no alternative input")
    return tuple(tuple(group) for group in flags)


def cases():
    refs = json.loads((ROOT/"lineage/report.json").read_bytes())
    out = {}
    for k,inputs in sources():
        ref = refs["tasks"][k]
        out[k] = Case(k,ref["repository"],ref["language"],observe(inputs))
        check(k in refs['projects'][out[k].root], "project mismatch")
    check(len(out)==64 and set(refs["tasks"])==set(out),"coverage")
    check(len({x.root for x in out.values()})==29,"root count")
    check(Counter(sum(map(len,c.flags)) for c in out.values())=={5:6,8:28,10:16,37:14},
          "unexpected case sizes")
    return out
