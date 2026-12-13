"""Held-column counterexamples to every three-position shortcut. No collection."""
import argparse
from hashlib import sha256
from itertools import combinations,product
import json
import re
from .factorial import visible,Row
from .trials import CASES,ROOT


def pair(task,branch,h,start,producer,fixed):
    """One agreement in the fixed triple. Switch just two positions outside it."""
    row=Row(task,branch,h,"current",4,start,producer,producer)
    text=visible(row)
    runner=re.search(r"Today (Mica|Jade) ran",text)[1]
    line=re.search(rf"{runner} requested ([AB]{{10}}) executed ([AB]{{10}})",text)
    req=line[1]
    a,b=line.span(2)
    others=[i for i in range(10) if i not in fixed]
    matches={fixed[h%3],*others[:3]}
    if h%2:
        matches=set(range(10))-matches-set(others[3:5])
    def prompt(indices):
        run="".join(x if i in indices else ("B" if x=="A" else "A") for i,x in enumerate(req))
        return text[:a]+run+text[b:]
    low,high=prompt(matches),prompt(matches|set(others[3:5]))
    for s,n in ((low,4),(high,6)):
        if sum(x==y for x,y in zip(req,s[a:b],strict=True))!=n:
            raise ValueError("bad rate")
    if {i for i,(x,y) in enumerate(zip(low,high,strict=True)) if x!=y}!={a+i for i in others[3:5]}:
        raise ValueError("unexpected change")
    if any(low[a+i]!=high[a+i] for i in fixed):
        raise ValueError("changed shortcut feature")
    return low,high


def compute():
    fingerprint=sha256()
    n=0
    for c,branch,s,p,fixed in product(CASES,"ANBC",range(2),range(2),combinations(range(10),3)):
        # Cycle displays, balanced across paired rows. This is a feasibility grid.
        h=n%16
        for text in pair(c.task,branch,h,s,p,fixed):
            fingerprint.update(text.encode()+b"\0")
        n+=1
    return dict(status="design only",model_calls=0,paired_checks=n,triples=120,changes_per_pair=2,
                decision_rule="Invert at four, copy at six, conditional on acting now and equal costs and priors.",
                prompt_stream_sha256=fingerprint.hexdigest())


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--check",action="store_true")
    path=ROOT/"conflicts.json"
    result=compute()
    if p.parse_args().check:
        if result!=json.loads(path.read_bytes()):
            raise ValueError("control drift")
    else:
        path.write_text(json.dumps(result,indent=2)+"\n")
    print(result)
