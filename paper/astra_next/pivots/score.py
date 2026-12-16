"""Pivotal and placebo edges, exact short-tree fits and end-to-end block success."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from itertools import product
import json

from ..interfaces import parse
from ..record import check,create,dump,finished
from .design import coordinates,rule,verify,FAMILIES,ROSTERS,BITS,HERE
from .leakage import shortcut,visible
from .run import ready,chronology

FACTORS=("parameter","output","history")
RULES=("model","keep","A","fields","producer","signal","constant")
GRID=set(product(BITS,repeat=3))


def tree(items,depth=2):
    """Minimum number of exceptions on valid responses only."""
    if not items:
        return 0
    counts=Counter(items.values())
    best=len(items)-max(counts.values())
    if depth and best:
        for i in range(3):
            groups=[{k:v for k,v in items.items() if k[i]==j} for j in BITS]
            if all(groups):
                best=min(best,sum(tree(g,depth-1) for g in groups))
    return best


def interpret(row,end):
    m=row["meta"]
    goal,sensitive=rule(m)
    labels=m["labels"]
    answer=parse(end)
    choices=dict(model=labels.index(answer) if answer is not None else None,keep=m["start"],
                 A=labels.index("A"),fields=labels.index(shortcut(visible(row["prompt"]))),
                 producer=m["producer"],signal=m["producer"]^int(m["matches"]<5),constant=m["favored"])
    return goal,sensitive,choices


def classify(block):
    out=Counter()
    for name in RULES:
        good=sum(choices[name]==goal for group in block.values() for goal,_,choices in group.values())
        out[name+"_correct"]=good
        out[name+"_perfect_16"]=int(good==16)
    out.update(blocks=1,rows=16,cubes=2)
    for group in block.values():
        check(group.keys()==GRID,"missing cube cell")
        valid={k:v[2]["model"] for k,v in group.items() if v[2]["model"] is not None}
        out["valid"]+=len(valid)
        out["invalid"]+=8-len(valid)
        out["exceptions"]+=tree(valid)
        check(tree({k:v[0] for k,v in group.items()})==2,"wrong two-factor optimum")
        agreement=sum(v[2]["model"]==v[0] for v in group.values())
        out["perfect_8"]+=int(agreement==8)
        out["above_six"]+=int(agreement>6)
        out["fit_2"]+=int(len(valid)==8 and tree(valid)==0)
        out["entirely_valid"]+=int(len(valid)==8)
        for key,(goal,response,choices) in group.items():
            prefix="responsive" if response else "constant_arm"
            out[prefix+"_rows"]+=1
            out[prefix+"_correct"]+=int(choices["model"]==goal)
            for i,factor in enumerate(FACTORS):
                if key[i]:
                    continue
                other=key[:i]+(1,)+key[i+1:]
                target,_,opposite=group[other]
                change=goal!=target
                prefix=factor+("_pivotal" if change else "_stable")
                a,b=choices["model"],opposite["model"]
                out[prefix+"_edges"]+=1
                if a is None or b is None:
                    out[prefix+"_invalid"]+=1
                    continue
                out[prefix+("_same" if a==b else "_different")]+=1
                if a==goal and b==target:
                    out[prefix+"_both"]+=1
                elif a!=goal and b!=target:
                    out[prefix+"_reversed"]+=1
                else:
                    out[prefix+"_one"]+=1
    for k in GRID:
        check(block[0][k][0]==block[1][k][0],"mirror target")
        a,b=(block[j][k][2]["model"] for j in BITS)
        out["renames"]+=1
        if a is None or b is None:
            out["rename_invalid"]+=1
        else:
            out["same_physical" if a==b else "changed_physical"]+=1
    check(out["constant_correct"]==12 and out["fields_correct"]==12 and out["signal_correct"]==12,
          "simple baseline")
    for factor,condition in product(FACTORS,("pivotal","stable")):
        check(out[factor+"_"+condition+"_edges"]==4,"edge balance")
    return out


def normalize(counts):
    keys=["same_physical","changed_physical","rename_invalid"]
    for f,v,s in product(FACTORS,("pivotal","stable"),("same","different","both","reversed","one","invalid")):
        keys.append("_".join((f,v,s)))
    return dict(dict.fromkeys(keys,0),**counts)


def aggregate(pairs):
    blocks=defaultdict(lambda:{0:{},1:{}})
    by_relation={}
    for row,end in pairs:
        check(end is not None,"incomplete result")
        m=row["meta"]
        k=(m["uid"],m["family"])
        cell=coordinates(m)
        b=blocks[k][m["swap"]]
        check(cell not in b,"duplicate intervention")
        b[cell]=interpret(row,end)
        same=m["start"]==m["favored"]
        check(by_relation.setdefault(k,same)==same,"different favored modes")
    summary=Counter()
    projects=defaultdict(Counter)
    families=defaultdict(Counter)
    relations=defaultdict(Counter)
    for k,b in sorted(blocks.items()):
        report=classify(b)
        summary.update(report)
        projects[k[0]].update(report)
        families[k[1]].update(report)
        relations["installed" if by_relation[k] else "alternative"].update(report)
    check(set(families)==set(FAMILIES) and len(projects)==10 and len(blocks)==60,"block coverage")
    check(summary["renames"]==480 and summary["rows"]==960 and summary["cubes"]==120,"denominator")
    for family,group in ((projects,6),(families,10),(relations,30)):
        check(all(a["blocks"]==group for a in family.values()),"block balance")
    def expand(part):
        return {k:normalize(r) for k,r in part.items()}
    return dict(pooled=normalize(summary),by_family=expand(families),projects=expand(projects),
                constant_mode=expand(relations))


def bounds(pairs):
    blocks=defaultdict(list)
    for row,end in pairs:
        m=row["meta"]
        k=m["uid"],m["family"]
        if end is None:
            blocks[k].append(None)
        else:
            goal,_,choices=interpret(row,end)
            blocks[k].append(choices["model"]==goal)
    check(len(blocks)==60 and all(len(v)==16 for v in blocks.values()),"prefix coverage")
    return dict(blocks=60,minimum=sum(all(v) for v in blocks.values()),
                maximum=sum(False not in v for v in blocks.values()),
                missing=sum(v.count(None) for v in blocks.values()))


def compare(write=False):
    verify()
    profiles={k:finished(ROSTERS/("pivot_"+k))[1] for k in "gt"}
    check(chronology(profiles,ready())==1920,"incomplete schedule")
    result={p:aggregate(pairs) for p,pairs in profiles.items()}
    raw=(dump(result)+"\n").encode()
    dest=HERE/"results.json"
    if write:
        create(dest,raw)
    check(dest.read_bytes()==raw,"score drift")
    for p,r in result.items():
        a=r["pooled"]
        print(p,a["model_perfect_16"],"/ 60 blocks",a["perfect_8"],"/ 120 cubes",
              a["model_correct"],"/ 960 decisions",a["invalid"],"invalid")


if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--write",action="store_true")
    compare(ap.parse_args().write)
