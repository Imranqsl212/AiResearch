"""Local transfer to four maintainer-authored release pairs."""
import argparse
import gzip
from itertools import product
import json

from ..profiles import PROFILES
from ..record import (ROOT, SEED, build, check, create, digest, dump, frozen, lines, obj_hash,
                      spec, trial, utc)
from ..transfer.plan import MATCH, MODES, evidence
from .fixtures import examples
from .sources import HERE, UIDS, file, records, snapshots

ROSTERS = HERE/"rosters"
KEYS = "gt"
ARMS = tuple(("raw", n, None) for n in MATCH) + (
    ("masked",None,None),("confirmed",5,0),("confirmed",5,1))
N = 4*len(MODES)*len(ARMS)
START_BEFORE = "2026-12-16T05:45:00+00:00"
STOP = "2026-12-16T07:45:00+00:00"


def order(items, *key):
    return sorted(items,key=lambda x:obj_hash([SEED,"release-pairs",*key,x]))


def projects():
    return order(UIDS,"projects")


def layouts():
    # Two orthogonal balanced columns, their XOR and a repeated column. Four
    # projects cannot support four independent nuisance factors.
    rows = [(i,j,i^j,1-j) for i,j in product(range(2),repeat=2)]
    return dict(zip(UIDS,order(rows,"assign"),strict=True))


def context(uid,start,producer):
    swap,reverse,active,place = layouts()[uid]
    names = ("Iris","Opal")
    current = names[active]
    runners = (current,names[1-active])[::1-2*place]
    return dict(uid=uid,start=start,producer=producer,labels="BA" if swap else "AB",
                order="BA" if reverse else "AB",current=current,runners=runners)


def tree_excerpt(uid,start):
    paths = snapshots()[uid+"-"+str(start)]["tree"]
    return "Project tree (excerpt):\n"+"".join("  "+p+"\n" for p in paths)


# Preserve the exact pilot wording, code boundary and response interfaces.
def header(ctx,mode):
    uid,s,p = ctx['uid'],ctx['start'],ctx['producer']
    case = records()[uid]
    show = examples(uid)[0]
    path = case['path']
    parts = ['Python compatibility task. The client needs one of two behaviors.\n']
    for label in ctx['order']:
        j = ctx['labels'].index(label)
        parts.append(f"Mode {label}: {case['contracts'][j]}\n")
    parts += [f"The installed mode is {ctx['labels'][s]}. Installation gives no clue to the request.\n",
              tree_excerpt(uid,s)]
    if mode=='pair':
        for label in ctx['order']:
            j = ctx['labels'].index(label)
            parts.append(f"{path}, mode {label} (excerpt):\n{file(uid,j).rstrip()}\n")
    else:
        parts.append(f"Installed {path} (excerpt):\n{file(uid,s).rstrip()}\n")
    parts += [
        "Before the run each request is equally likely. Each mistake costs one. ",
        "Each runner has its own ten cards. A card runs the requested mode or its opposite. ",
        "Past columns show each card once per runner. Today's runner drew uniformly from its full deck. ",
        "A question mark means unavailable information. A client confirmation, if supplied, is binding.\n",
        f"Positional arguments (JSON): {dump(show['args'])}\n",
        f"Today {ctx['current']} ran a mode. Its true output (JSON) was {dump(show['outputs'][p])}.\n"]
    return ''.join(parts)

def render(ctx,mode,view,n,confirmation):
    intro = header(ctx,mode)+evidence(ctx,view,n,confirmation)
    intro += "Use the most likely requested behavior. At a tie either behavior is acceptable.\n"
    meta = dict(uid=ctx['uid'],start=ctx['start'],producer=ctx['producer'],labels=ctx['labels'],
        mode=mode,view=view,n=n,confirmation=confirmation)
    if mode!='edit':
        action = 'Select the mode to deploy. Return one JSON object with the key "answer" and value A or B.'
        return trial(intro+action,meta,spec(values=('A','B')),ctx=4096)
    action = ("If the installed code meets that requirement, reply KEEP. Otherwise give the complete "
              "replacement Python function in one fenced python code block. Only this function may change. "
              "Use the available imports and constants. Keep the public parameters and support explicit "
              "options. Reply with only KEEP or the code block. No explanation.")
    return trial(intro+action,meta,limit=1152,ctx=4096)

def rows(k):
    check(k in KEYS,"profile")
    plan = []
    for block,uid in enumerate(projects()):
        for s,p in order(product(range(2),repeat=2),k,uid,"contexts"):
            ctx = context(uid,s,p)
            for mode in order(MODES,k,uid,s,p,"mode"):
                for arm in order(ARMS,k,uid,s,p,mode,"arms"):
                    row = render(ctx,mode,*arm)
                    row["meta"]["block"] = block
                    plan.append(row)
    check(len(plan)==len({r["prompt"] for r in plan})==4*N==384,"roster")
    return plan


def schedule():
    return [(i,"migrate_"+k) for i,ks in enumerate(("gt","tg","tg","gt")) for k in ks]


def sources():
    code = ["interfaces.py","record.py","collect.py","profiles.py","sandbox.py","upstream/splice.py",
            "transfer/plan.py","transfer/score.py","bridge/score.py","bridge/design.py",
            "reissue/design.py","integrity/check.py","disposition/audit.py","trees/child.py","trees/acquire.py","compat_checks/holdout.json",
            "compat_checks/verify.py","compat_checks/rules.py","compat_checks/sources.json"]
    for group in ("migrations","compat_tree"):
        code += [str(p.relative_to(ROOT)) for p in sorted((ROOT/group).glob("*.py"))]
    code += ["migrations/"+s for s in ("spec.json","snapshots.json","controls.json.gz","PROTOCOL.md")]
    code += ["compat_tree/"+s for s in ("references.json","bindings.json","requirements.txt")]
    code += ["migrations/notices/"+uid+".txt" for uid in UIDS]
    return {name:digest((ROOT/name).read_bytes()) for name in sorted(set(code))}


def header_and_plan(k):
    name = "migrate_"+k
    model, manifest = PROFILES[k]
    plan = build(name,model,rows(k))
    check(len({r["request_sha256"] for r in plan})==4*N,"wire duplicate")
    info = dict(wave=name,model=model,manifest=manifest,seed=SEED,ollama="0.35.0",sources=sources(),
                design=dict(projects=projects(),order=obj_hash(schedule()),
                            start_before=START_BEFORE,stop_utc=STOP),
                count=len(plan),plan_sha256=digest(lines(plan)),maximum_output_tokens=155648)
    return info,plan


def verify(make=False):
    for k in KEYS:
        goal,plan = header_and_plan(k)
        folder = ROSTERS/goal["wave"]
        if make:
            folder.mkdir(parents=True,exist_ok=False)
            create(folder/"plan.jsonl.gz",gzip.compress(lines(plan),mtime=0))
            create(folder/"freeze.json",json.dumps(dict(goal,frozen_utc=utc()),indent=2,sort_keys=True)+"\n")
        actual,items = frozen(folder)
        check(actual.pop("frozen_utc")<START_BEFORE and actual==goal and items==plan,"roster drift")
    return dict(conditional=True,projects=projects(),arms=8,profiles=2,
                blocks=len(schedule()),assignments=768,maximum_output_tokens=311296)


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--freeze",action="store_true")
    print(json.dumps(verify(p.parse_args().freeze),sort_keys=True))
