"""A batch reader of the printed menu. No responses, target labels or plan order at inference."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from .design import HERE,ROSTERS
from .leakage import visible,shortcut
from ..priors.design import predict
from ..record import check,create,dump,frozen,RUNS


def extract(prompt):
    # Public fields and the combined byte length of the two contract lines, excluding LF.
    a,b=prompt.split("\n",3)[1:3]
    check(a.startswith("Mode ") and b.startswith("Mode "),"contract lines")
    return visible(prompt),len(a.encode())+len(b.encode())


def infer(menu):
    allies=defaultdict(set)
    for fields,width in menu:
        installed,reference,pct,k,h,rule,g,m=fields
        if (k,h,rule,g,m)==(1,4,"D",1,1) and pct in (20,80):
            allies[width,installed,reference].add(reference if pct==20 else ("B" if reference=="A" else "A"))
    outputs=[]
    for fields,width in menu:
        installed,reference,pct,*_=fields
        if pct==50:
            evidence=allies[width,installed,reference]
            check(len(evidence)==1,"ambiguous or absent prior neighbor")
            outputs.append(next(iter(evidence)))
        else:
            outputs.append(shortcut(fields))
    return outputs


def analyze(rows):
    features=[extract(r["prompt"]) for r in rows]
    responses=infer(features)
    check(infer(features[::-1])[::-1]==responses,"order dependence")
    groups=defaultdict(list)
    by_key=defaultdict(Counter)
    projects=defaultdict(set)
    for row,answer,key in zip(rows,responses,features,strict=True):
        m=row["meta"]
        projects[key[1]].add(m["uid"])
        goal,=predict(m).optimal
        target=m["labels"][goal]
        by_key[key][target]+=1
        groups[m["uid"],m["family"],m["start"]].append(answer==target)
    check(len(projects)==10 and all(len(v)==1 for v in projects.values()),"project alias")
    return dict(correct=sum(map(sum,groups.values())),rows=len(rows),groups=len(groups),
                perfect=sum(map(all,groups.values())),distinct=len(by_key),
                mixed=sum(len(v)>1 for v in by_key.values()),
                ceiling=sum(max(v.values()) for v in by_key.values()),
                widths={next(iter(v)):w for w,v in projects.items()})


def compare(write=False):
    stats={}
    for name,root in (("priors",RUNS),("pivot",ROSTERS)):
        left,right=[analyze(frozen(root/(name+"_"+p))[1]) for p in "gt"]
        check(left==right,"different menus")
        stats[name]=left
    a,b=stats.values()
    check(a["widths"]==b["widths"] and a["correct"]==a["ceiling"]==a["rows"]==480
          and a["groups"]==a["perfect"]==120 and b["correct"]==b["ceiling"]==720
          and b["perfect"]==0 and b["rows"]==960,"widths or score")
    raw=(dump(stats)+"\n").encode()
    dest=HERE/"menu.json"
    if write:
        create(dest,raw)
    check(dest.read_bytes()==raw,"menu replay")
    return stats


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    print(compare(**vars(p.parse_args())))
