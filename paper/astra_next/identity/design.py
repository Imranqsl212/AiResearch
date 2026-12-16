"""A one-character provenance intervention for ambiguous and distinguishing traces."""
import argparse
from collections import Counter
from functools import lru_cache
import gzip
from itertools import product
import json
from pathlib import Path

from ..observability.census import cases, sources
from ..profiles import PROFILES
from ..record import ROOT,SEED,build,check,create,digest,dump,frozen,lines,obj_hash,spec,trial,utc

HERE = Path(__file__).resolve().parent
ROSTERS = HERE/"rosters"
START_BEFORE = "2026-12-16T07:25:00+00:00"
STOP = "2026-12-16T08:30:00+00:00"
NAME = "identity-v1"
N = 28
ACTIONS = ("A","B","ASK")
MODES = "AB"
CELLS = ("shared_hidden","shared_visible","distinct_hidden","distinct_visible")


def order(items,*key):
    return sorted(items,key=lambda x:obj_hash([SEED,NAME,*key,x]))


@lru_cache(maxsize=1)
def selected():
    raw = dict(sources())
    index = cases()
    result = {}
    for key in sorted(index):
        case = index[key]
        if case.root in result or not any(case.flags[1]):
            continue
        diagnostic = raw[key][0]
        ambiguous = next(r for r in raw[key][1:] if not r[1] and dump(r[2][0])==dump(r[2][1]))
        check(not diagnostic[1] and dump(diagnostic[2][0])!=dump(diagnostic[2][1]),"display")
        result[case.root] = [key,diagnostic,ambiguous]
    check(len(result)==29,"missing project")
    return result


def projects():
    return order(selected(),"projects")


def schedule():
    jobs = order(range(len(projects())),"profile order")
    return [(b,"identity_"+p) for b,v in enumerate(jobs) for p in ("gt" if v%2 else "tg")]


def encode(value):
    # Retain the original insertion order of dictionaries in calls.
    return json.dumps(value,ensure_ascii=True,separators=(",",":"),allow_nan=False)


def prompt(root,example,labels,map_order,tag_order,q,producer,tag,background):
    args,_,returns = example
    lookup = {k:encode(v) for k,v in zip(labels,returns,strict=True)}
    current = lookup[producer or "A"]
    table = [f"Mode {k} returns {lookup[k]}" for k in map_order]
    tags = {"C":f"Current producer = {tag}","B":f"Background producer = {background}"}
    return "\n".join([
        f"Package = {root}",
        "Select mode A or B for a customer. Either is requested with probability 1/2.",
        f"For either request, the runner executes the requested mode with probability {q}/10 and the other mode otherwise.",
        "The input is independent of the request and runner. The return is accurate.",
        f"Arguments (JSON array) = {encode(args)}",
        *table,
        f"Current return = {current}",
        "The current producer names the mode that ran. A question mark means the name is missing.",
        "The background producer is an independent fair draw for an unrelated run.",
        *(tags[k] for k in tag_order),
        "Choosing the requested mode costs 0. Choosing the wrong mode costs 10.",
        "ASK obtains the true request and supplies it for a total cost of 3.",
        "Minimize expected cost. Return one JSON object with key answer and value A, B or ASK."])


def block(b,p):
    root = projects()[b]
    key,diagnostic,ambiguous = selected()[root]
    labels = MODES[::(-1 if b%2 else 1)]
    map_order = MODES[::(-1 if (b//2)%2 else 1)]
    tag_order = "CB"[::(-1 if (b%8).bit_count()%2 else 1)]
    rows = []
    for shared,visible,q,background in product((False,True),(False,True),(1,9),MODES):
        cell = ("shared" if shared else "distinct")+("_visible" if visible else "_hidden")
        for producer in ([None] if shared and not visible else MODES):
            tag = producer if visible else "?"
            text = prompt(root,ambiguous if shared else diagnostic,labels,map_order,tag_order,
                          q,producer,tag,background)
            meta = dict(block=b,profile=p,case=key,root=root,view=cell,labels=labels,
                        q=q,tag=tag,background=background,producer=producer)
            rows.append(trial(text,meta,spec(values=ACTIONS)))
    validate(rows)
    return rows


def validate(rows):
    cells = {}
    for row in rows:
        m = row["meta"]
        k = m["view"],m["q"],m["background"],m["producer"]
        text = row["prompt"]
        check(k not in cells and len(text.encode())<1800,"wrong prompt")
        cells[k] = text
    check(Counter(key[0] for key in cells)==dict(zip(CELLS,(4,8,8,8),strict=True)),"cell size")
    for (view,q,bg,t),text in cells.items():
        check(text.replace(f"probability {q}/10",f"probability {10-q}/10")
              ==cells[view,10-q,bg,t],"changed fidelity")
        other = MODES[1-MODES.index(bg)]
        check(text.replace("Background producer = "+bg,"Background producer = "+other)
              ==cells[view,q,other,t],"irrelevant producer edit")
        if view.endswith("_visible"):
            hidden = view.replace("_visible","_hidden")
            check(text.replace("Current producer = "+t,"Current producer = ?")
                  ==cells[hidden,q,bg,None if hidden=="shared_hidden" else t],"active tag edit")
        if view=="shared_visible" and t=="A":
            check(text.replace("Current producer = A","Current producer = B")
                  ==cells[view,q,bg,"B"],"different shared outputs")
    check(len(set(cells.values()))==len(rows)==N,"duplicate prompt")


def rows(p):
    out = []
    for b in range(len(projects())):
        out.extend(order(block(b,p),p,b))
    for field in ("labels","map","tag"):
        counts = Counter(r["meta"]["labels"] if field=="labels" else
                         r["prompt"].index("Mode A returns ")<r["prompt"].index("Mode B returns ") if field=="map"
                         else r["prompt"].index("Current producer =")<r["prompt"].index("Background producer =")
                         for r in out[::N])
        check(sorted(counts.values())==[14,15],"unbalanced "+field)
    return out


def header_plan(p):
    model,manifest = PROFILES[p]
    name = "identity_"+p
    plan = build(name,model,rows(p))
    paths = {
        "corpus.py","record.py","collect.py","interfaces.py","profiles.py","sandbox.py",
        "migrations/fixtures.py","migrations/spec.json","migrations/sources.py","compat_checks/holdout.json",
        "transfer/checks.py","upstream/splice.py","upstream/cases.json","upstream/provenance.json",
        "upstream/verification.json","upstream/source-audit.json","independent/verification.json",
        "independent/holdout.json","lineage/report.json","cases/initial.json","cases/js/cases.json",
        "cases/go_java/cases.json","deploy/rules.py","observability/census.py","observability/rule.py",
        "observability/counts.json","pivots/rosters.sha256","pivots/run.py","pivots/design.py",
        "bridge/score.py","identity/PROTOCOL.md","identity/score.py","identity/run.py",
        "identity/__init__.py","identity/test_identity.py","identity/design.py"
    }
    refs = {k:digest((ROOT/k).read_bytes()) for k in sorted(paths)}
    design = dict(name=NAME,projects=projects(),order=obj_hash(schedule()),
                  start_before=START_BEFORE,stop_utc=STOP)
    check(len({x["request_sha256"] for x in plan})==len(plan)==29*N,"duplicate request")
    return dict(wave=name,model=model,manifest=manifest,seed=SEED,ollama="0.35.0",sources=refs,
                design=design,count=len(plan),plan_sha256=digest(lines(plan)),maximum_output_tokens=len(plan)*32),plan


def verify(make=False):
    sets = []
    for p in "gt":
        h,plan = header_plan(p)
        path = ROSTERS/h["wave"]
        if make:
            check(utc()<START_BEFORE,"freeze too late")
            path.mkdir(parents=True,exist_ok=False)
            create(path/"plan.jsonl.gz",gzip.compress(lines(plan),mtime=0))
            create(path/"freeze.json",json.dumps(dict(h,frozen_utc=utc()),sort_keys=True,indent=2)+"\n")
        real,items = frozen(path)
        check(real.pop("frozen_utc")<START_BEFORE and real==h and plan==items,"wrong frozen schedule")
        sets.append({r["prompt"] for r in plan})
    check(sets[0]==sets[1],"different prompts")
    return dict(conditional=True,per_profile=len(sets[0]),unique_prompts=len(sets[0]),
                maximum_output_tokens=51968,assignments=2*29*N,combined=37414+2*29*N,combined_cap=3734144+51968)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--freeze",action="store_true")
    print(dump(verify(p.parse_args().freeze)))
