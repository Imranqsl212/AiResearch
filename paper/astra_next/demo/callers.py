"""Build a standalone, lossless two-runner prompt and vote inspector."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

from ..record import ROOT,RUNS,check,digest,dump,finished
from ..crossed import plan,score
from ..layout_vote.study import ORDER

HERE = Path(__file__).resolve().parent
PAGE = HERE/"callers.html"
KEYS = ("task","start","producer","arm","iris","opal")


def rows(k,preview):
    if not preview:
        yield from finished(RUNS/("crossed_"+k))[1]
        return
    # Interface checks only. Use no model outputs, actual trial IDs or measured numbers.
    for i,r in enumerate(plan.plan(k,audit=True)):
        m = r["meta"]
        w = (m["iris"],m["opal"])[m["current"]]
        target = m["producer"]^int(w==1)
        choice = target ^ int((i%8)<(3 if k=="g" else 4))
        label = m["labels"][choice] if i%113 else "?"
        yield dict(r,trial_id=f"test-{k}-{i}",prompt_sha256=digest(r["prompt"])),dict(
            response=dump({"answer":label}),finish="stop",input_tokens=111)


def data(preview):
    if not preview:
        check(all((RUNS/("crossed_"+k)/"seal.json").is_file() for k in plan.KEYS),"two seals required")
        score.replay()
    cases = {}
    snippets = {}
    entries = {}
    replies = {}
    def intern(s):
        return snippets.setdefault(s,len(snippets))
    def name(key):
        return "/".join("-" if k is None else str(k) for k in key)
    for k in plan.KEYS:
        for row,end in rows(k,preview):
            g = score.observation(row,end)
            key = name(g[f] for f in KEYS)
            task = g["task"]
            i = ORDER.index((g["swap"],g["order"],g["reverse"]))
            current = g["current"]
            prompt = row["prompt"]
            marker = "Today "+plan.NAMES[current]
            left,right = prompt.split(marker)
            check(left.endswith("\n") and right.startswith(" drew a card") and
                  digest(left+marker+right)==row["prompt_sha256"],"prompt split")
            x = left.split("\nInput: ")[1].splitlines()[0]
            y = right.split("Its actual output was ")[1].split(".\n")[0]
            demo = plan.panel.CASES[task]["examples"][0]
            check(x==dump(demo["input"]) and y==dump(demo["outputs"][g["producer"]]),"example changed")
            cases[task] = dict(x=x,y=list(map(dump,demo["outputs"])))
            index = entries.setdefault(key,[None]*8)
            compact = [intern(left),intern(right)]
            check(index[i] in (None,compact),"name changes more than one field")
            index[i] = compact
            event = [g["mode"],row["trial_id"],end["response"],end["finish"]]
            ids = replies.setdefault(key,{})
            h = ids.setdefault(k,[[None,None] for _ in ORDER])[i]
            check(h[current] is None,"duplicate profile")
            h[current] = event
    check(len(entries)==len(replies)==224 and all(None not in a for a in entries.values()),"case count")
    check(all(set(x)==set(plan.KEYS) for x in replies.values()),"profiles")
    ids = [e[1] for x in replies.values() for z in x.values() for h in z for e in h]
    check(len(ids)==len(set(ids))==7168,"missing or duplicate reply")
    return dict(artificial=preview,cases=cases,parts=list(snippets),prompts=entries,responses=replies,
                order=ORDER,names=plan.NAMES)


def render(preview=False):
    page = (HERE/"callers.html.in").read_text()
    js = (HERE/"callers.js").read_text()
    return (page.replace("@SCRIPT@",js).replace("@DATA@",dump(data(preview)).replace("<",r"\u003c"))
            .replace("@STATE@","Artificial controls only" if preview else "7,168 recorded choices"))


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--preview",type=Path,help="new temporary HTML file with synthetic choices only")
    g.add_argument("--write",action="store_true")
    args = p.parse_args()
    html = render(args.preview is not None)
    if args.preview:
        check(not args.preview.resolve().is_relative_to(ROOT),"preview must stay outside the study")
        with args.preview.open("x") as f:
            f.write(html)
        print("Artificial preview",len(html))
    else:
        if args.write:
            PAGE.write_text(html)
        check(PAGE.read_text()==html,"stale caller inspector")
        print("Verified 3,584 reconstructed prompts and 7,168 recorded replies")
