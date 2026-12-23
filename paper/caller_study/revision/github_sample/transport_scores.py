"""Deterministically change only the input weights, never the previous choices."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from .choices import loss, old_weights
from .layout import average, percent, pct
from .literal_calls import APIS

SUBSETS=("tests","other","all")


def inputs(repo,data):
    """Deduplicate each operation/input within each project and path class."""
    ids=defaultdict(set)
    for f in data["files"]:
        for panel,_,_,kind,key in f["sites"]:
            if panel=="C":
                if data["C"][key]["api"]!=kind:
                    raise ValueError("operation key mismatch")
                ids[f["subset"],kind].add(key)
    projects=[]
    for name in APIS:
        ids["all",name]=ids["tests",name]|ids["other",name]
        for subset in SUBSETS:
            examples=ids[subset,name]
            if examples:
                positive=sum(data["C"][k]["diff"] for k in examples)
                projects.append(dict(subset=subset,api=name,repo=repo,n=len(examples),
                                 sensitive=positive,pct=pct(positive,len(examples))))
    return projects


def operation_summary(projects):
    ref=old_weights()
    by_api=defaultdict(list)
    for r in projects:
        by_api[r["api"]].append(r)
    result=[]
    balanced,pooled,weights={},{},{}
    for name in APIS:
        rows=by_api[name]
        n=sum(r["n"] for r in rows)
        yes=sum(r["sensitive"] for r in rows)
        if n:
            balanced[name]=average(F(r["sensitive"],r["n"]) for r in rows)
            pooled[name]=F(yes,n)
            weights[name]=n
        result.append(dict(api=name,projects=len(rows),n=n,sensitive=yes,
                projects_sensitive=sum(r["sensitive"]>0 for r in rows),
                largest=max((r["n"] for r in rows),default=0),
                project_pct=percent(balanced.get(name)),pooled_pct=pct(yes,n),
                old_sensitive=int(4*ref[name]),old_pct=pct(ref[name])))
    return result,balanced,pooled,weights


def compute(counts,weights,operation_mass=None):
    if not weights:
        return dict(raw_pct=None,provided_pct=None,benefit_pp=None)
    denom=(sum(operation_mass[k] for k in weights) if operation_mass else len(weights))
    risks={arm:sum(loss(counts[k],arm,s)*(operation_mass[k] if operation_mass else 1)
                   for k,s in weights.items())/denom for arm in ("raw","provided")}
    return dict(raw_pct=pct(risks["raw"]),provided_pct=pct(risks["provided"]),
                benefit_pp=pct(risks["raw"]-risks["provided"]))


def ranges(vals):
    present=[x for x in vals if x is not None]
    return min(present,default=None),max(present,default=None)


def compare(profiles,projects,unique=None):
    operations,balanced,pooled,mass=operation_summary(projects)
    old=old_weights()
    matched={k:old[k] for k in balanced}
    if unique is None:
        unique=pooled
    if balanced.keys()!=unique.keys():
        raise ValueError("distinct typed inputs")
    scores,omitted,details=[],[],[]
    for profile,counts in profiles.items():
        passed=next(iter(counts.values()))["screen"]
        main=compute(counts,balanced)
        baseline=compute(counts,matched)
        alternatives={"old":baseline,"within_pool":compute(counts,pooled),
             "unique":compute(counts,unique),
             "micro":compute(counts,pooled,mass),"old_micro":compute(counts,matched,mass)}
        leave=[]
        for key in balanced:
            removed=compute(counts,{name:v for name,v in balanced.items() if name!=key})
            omitted.append(dict(profile=profile,api=key,**removed))
            leave.append(removed["benefit_pp"])
            single=compute(counts,{key:balanced[key]})
            details.append(dict(profile=profile,api=key,**single))
        lo,hi=ranges(leave)
        differences=[counts[k]["provided_hits"]-counts[k]["raw_hits"] for k in balanced]
        unusable=sum(counts[k]["raw_unusable"]+counts[k]["provided_unusable"] for k in balanced)
        if balanced and not unusable:
            check=average(F(h,20)*s for h,s in zip(differences,balanced.values(),strict=True))
            if pct(check)!=main["benefit_pp"]:
                raise ValueError("choice difference factorization")
        scores.append(dict(profile=profile,screen=passed,operations=len(balanced),**main,
                unusable=unusable,higher=sum(h>0 for h in differences),equal=sum(h==0 for h in differences),
                lower=sum(h<0 for h in differences),
                any_mix_nonnegative=bool(balanced and not unusable and min(differences)>=0),
                any_mix_nonpositive=bool(balanced and not unusable and max(differences)<=0),
                **{k+"_"+s:v for k,x in alternatives.items() for s,v in x.items()},
                delete_min_pp=lo,delete_max_pp=hi))
    summary=dict(operations=len(balanced),projects=len({r["repo"] for r in projects}),
                 project_operations=len(projects),inputs=sum(mass.values()),
                 sensitive=sum(r["sensitive"] for r in projects),
                 project_pct=percent(average(balanced.values())),old_pct=percent(average(matched.values())),
                 pooled_pct=percent(average(pooled.values())),unique_pct=percent(average(unique.values())),
                 probability_rule_pct=percent(average(v/10 for v in balanced.values())),
                 constant_pct=percent(average(v/2 for v in balanced.values())),
                 micro_pct=pct(sum(r["sensitive"] for r in projects),sum(mass.values())))
    for label,records in (("passed",[r for r in scores if r["screen"]]),("all",scores)):
        lo,hi=ranges(r["benefit_pp"] for r in records)
        summary[label]=dict(profiles=len(records),evaluated=sum(r["benefit_pp"] is not None for r in records),
                    low_pp=lo,high_pp=hi,
                    better=sum((r["benefit_pp"] or 0)>0 for r in records),
                    worse=sum((r["benefit_pp"] or 0)<0 for r in records),
                    equal=sum(r["benefit_pp"]==0 for r in records),
                    stricter=sum(r["delete_min_pp"] is not None and r["delete_min_pp"]>0 for r in records))
    return summary,operations,scores,omitted,details


def setting_files(repo,data):
    rows=[]
    for f in data["files"]:
        counts=Counter(k for p,_,_,_,k in f["sites"] if p=="D")
        if counts:
            if set(counts)-{"True","False","omitted"}:
                raise ValueError("invalid option label")
            rows.append(dict(repo=repo,path=f["path"],subset=f["subset"],file_sha256=f["sha256"],
                                true=counts["True"],false=counts["False"],omitted=counts["omitted"]))
    return rows


def setting_scores(files,inclusive):
    data=defaultdict(list)
    for f in files:
        true=f["true"]+(f["omitted"] if inclusive else 0)
        false=f["false"]
        if true+false:
            data[f["repo"]].append((f["path"],true,false))
    projects=[]
    scores=[]
    n_files=sum(map(len,data.values()))
    n_calls=sum(t+f for cases in data.values() for _,t,f in cases)
    for repo,cases in sorted(data.items()):
        n=sum(t+f for _,t,f in cases)
        positive=sum(t for _,t,_ in cases)
        eligible=len(cases)>=2
        local=ties=prefer_true=0
        if eligible:
            for path,t,f in sorted(cases):
                train=n-t-f
                v=positive-t
                y=2*v>=train
                hits=f if y else t
                scores.append(dict(repo=repo,path=path,true=t,false=f,train_calls=train,train_true=v,
                             tie=int(2*v==train),predict_true=int(y),errors=hits))
                ties+=int(2*v==train)
                prefer_true+=int(y)
                local+=hits
        projects.append(dict(repo=repo,eligible=eligible,files=len(cases),n=n,true=positive,false=n-positive,
                    errors_true=n-positive,errors_false=positive,errors_local=local if eligible else None,
                    train_ties=ties if eligible else None,files_predicted_true=prefer_true if eligible else None))
    use=[p for p in projects if p["eligible"]]
    m=len(use)
    total=sum(x["n"] for x in use)
    n_true=sum(x["true"] for x in use)
    share=sum(F(r["true"],r["n"]) for r in use)
    for x in projects:
        available=m>=2 and x["eligible"]
        for rule in ("calls","projects"):
            predict=errors=None
            if available:
                predict=int(2*(n_true-x["true"])>=total-x["n"]) if rule=="calls" else int(
                        2*(share-F(x["true"],x["n"]))>=m-1)
                errors=x["false" if predict else "true"]
            x["other_"+rule+"_true"]=predict
            x["errors_other_"+rule]=errors
    summary=dict(with_any=len(projects),files_before=n_files,calls_before=n_calls,
         all_true=sum(x["true"] for x in projects),all_false=sum(x["false"] for x in projects),
         projects=m,files=sum(x["files"] for x in use),n=total,true=n_true,false=total-n_true,
         mixed=sum(bool(x["true"] and x["false"]) for x in use),
         true_only=sum(not x["false"] for x in use),false_only=sum(not x["true"] for x in use),
         training_ties=sum(x["train_ties"] for x in use))
    for rule in ("true","false","local","other_calls","other_projects"):
        key="errors_"+rule
        applicable=[x for x in use if x[key] is not None]
        summary[rule+"_pct"]=percent(average(F(x[key],x["n"]) for x in applicable))
        summary[rule+"_pooled_pct"]=pct(sum(x[key] for x in applicable),sum(x["n"] for x in applicable))
        if rule!="local":
            deltas=[F(x[key]-x["errors_local"],x["n"]) for x in applicable]
            summary[rule+"_minus_local_pp"]=percent(average(deltas))
            summary[rule+"_improved"]=sum(x>0 for x in deltas)
            summary[rule+"_worsened"]=sum(x<0 for x in deltas)
            summary[rule+"_equal"]=sum(x==0 for x in deltas)
            if len(deltas)>1:
                diff=sum(deltas)
                summary[rule+"_delete_min_pp"]=pct(diff-max(deltas),len(deltas)-1)
                summary[rule+"_delete_max_pp"]=pct(diff-min(deltas),len(deltas)-1)
    return summary,projects,scores
