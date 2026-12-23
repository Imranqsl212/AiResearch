"""Compare presentation switches across a repeat or withdrawal of client code."""
from collections import Counter,defaultdict
from itertools import product
from . import schedule as s
from .consequences import AXES, pair_key, file_index, moved
from .panel_checks import read
from .stats import check,save

CATEGORIES=("neither","original_only","repeat_only","same_direction","opposite")
NUM=("sets","valid","missing","invalid",*CATEGORIES,"fixed_prompt_changes",
     "original_masked","repeated_masked","repeated_output_changes",
     "original_first_row","original_second_row","repeat_first_row","repeat_second_row",
     "same_first_row","same_second_row")

def classify(a,b,c,d):
    if a==b:
        return "neither" if c==d else "repeat_only"
    if c==d:
        return "original_only"
    return "same_direction" if a==c else "opposite"

def switches(original,repeat,axis,differences,both_pass,*,same_prompts=True):
    check(set(original)==set(repeat),"different repeat keys")
    ix=AXES[axis]
    counted=Counter()
    for key in sorted(original):
        if key[ix[0]]!=0:
            continue
        other=moved(key,ix)
        rows=original[key],original[other],repeat[key],repeat[other]
        check(all((x["prompt_sha256"]==y["prompt_sha256"])==same_prompts
                  for x,y in zip(rows[:2],rows[2:])),"inconsistent matched prompts")
        counted["sets"]+=1
        labels={r["letter"] for r in rows}
        if "?" in labels or "X" in labels:
            counted["missing" if "?" in labels else "invalid"]+=1
            continue
        counted["valid"]+=1
        a,b,c,d=map(file_index,rows)
        branch=classify(a,b,c,d)
        counted[branch]+=1
        if axis=="row":
            # Both prompts choose the first row exactly when files move 0 -> 1.
            for kind,x,y in (("original",a,b),("repeat",c,d)):
                if x!=y:
                    side="first" if x==0 else "second"
                    counted[kind+"_"+side+"_row"]+=1
            if branch=="same_direction":
                counted["same_first_row" if a==0 else "same_second_row"]+=1
        counted["fixed_prompt_changes"]+=int(a!=c)+int(b!=d)
        if both_pass and differences and a!=b:
            counted["original_masked"]+=1
            if branch=="same_direction":
                counted["repeated_masked"]+=1
        if branch=="same_direction":
            counted["repeated_output_changes"]+=differences
    check(counted["sets"]*2==len(original),"axis accounting")
    check(sum(counted[k] for k in CATEGORIES)==counted["valid"],"branch accounting")
    check(counted["sets"]==counted["missing"]+counted["invalid"]+counted["valid"],"coverage")
    if axis=="row":
        for stem,extra in (("original","original_only"),("repeat","repeat_only"),("same",None)):
            expected=counted["same_direction"]+(counted[extra]+counted["opposite"] if extra else 0)
            check(counted[stem+"_first_row"]+counted[stem+"_second_row"]==expected,"row direction")
    return {k:counted[k] for k in NUM}

def tables(path,projects=s.SUBSET,arms=s.ARMS):
    groups=defaultdict(dict)
    for r in read(path):
        if r["pid"] not in projects or r["arm"] not in arms:
            continue
        dataset=groups[r["profile"],r["pid"],r["arm"]]
        k=pair_key(r)
        check(k not in dataset,"duplicate unit")
        dataset[k]=r
    return groups

def compare_source(main,clients,out):
    """Limit the cross-format analysis to the axis fixed in SOURCE_CHECK.md."""
    if not (main/"table_ledger.csv").is_file():
        return
    arms=("posterior",)
    original=tables(main/"main_ledger.csv",clients,arms)
    no_code=tables(main/"table_ledger.csv",clients,arms)
    check(set(original)==set(no_code)==set(product(s.PROFILES,clients,arms)),"table panel")
    source={(r["profile"],r["project"]):r for r in read(out/"switches.csv")
            if r["arm"]=="posterior" and r["axis"]=="row"}
    alt={(r["profile"],r["project"]):r for r in read(out/"secondary_by_project.csv")
         if r["mode"]=="table" and r["arm"]=="posterior"}
    detail=[]
    for key,items in sorted(original.items()):
        profile,pid,_=key
        case=clients[pid]
        v=switches(items,no_code[key],"row",case.diff,case.can_hide(0),same_prompts=False)
        base,match=source[profile,pid],alt[profile,pid]
        check(v["sets"]==int(base["pairs"]) and 2*v["sets"]==int(match["n"]),"pairing")
        if v["sets"]==v["valid"]:
            check(v["same_direction"]+v["opposite"]+v["original_only"]==int(base["changed"])
                  and v["original_masked"]==int(base["masked"]),"source counts")
            check(v["fixed_prompt_changes"]==int(match["changed"]),"table counts")
        detail.append(dict(profile=profile,project=pid,sets=v["sets"],valid=v["valid"],
                           missing=v["missing"],invalid=v["invalid"],neither=v["neither"],
                           with_only=v["original_only"],without_only=v["repeat_only"],
                           same=v["same_direction"],opposite=v["opposite"],
                           with_masked=v["original_masked"],same_masked=v["repeated_masked"],
                           changes_at_fixed_order=v["fixed_prompt_changes"]))
    summary=[]
    for profile in (*s.PROFILES,"panel"):
        group=[r for r in detail if r["profile"]==profile or profile=="panel"]
        summary.append(dict(profile=profile,**{k:sum(r[k] for r in group)
                           for k in group[0] if k not in ("project","profile")}))
    save(out/"source_pairs.csv",detail)
    save(out/"source_overview.csv",summary)


def compare(main,clients,out):
    compare_source(main,clients,out)
    if not (main/"repeat_ledger.csv").is_file():
        return
    original=tables(main/"main_ledger.csv")
    repeat=tables(main/"repeat_ledger.csv")
    check(set(original)==set(repeat)==set(product(s.PROFILES,s.SUBSET,s.ARMS)),"repeat subset")
    direct={(x["profile"],x["project"],x["arm"]):int(x["changed"])
            for x in read(out/"secondary_by_project.csv") if x["mode"]=="repeat"}
    detail=[]
    pooled=defaultdict(list)
    for (p,code,arm),a in sorted(original.items()):
        b=repeat[p,code,arm]
        o=clients[code]
        for axis in AXES:
            if axis=="row" and arm!="posterior":
                continue
            v=switches(a,b,axis,o.diff,o.can_hide(0))
            if v["sets"]==v["valid"]:
                check(v["fixed_prompt_changes"]==direct[p,code,arm],"identical fixed prompt count")
            detail.append(dict(profile=p,project=code,arm=arm,axis=axis,**v))
            for name in (p,"panel"):
                pooled[name,arm,axis].append(v)
    summary=[]
    for (name,arm,axis),group in sorted(pooled.items()):
        summary.append(dict(profile=name,arm=arm,axis=axis,cells=len(group),
                **{k:sum(row[k] for row in group) for k in NUM}))
    save(out/"repeat_presentations.csv",detail)
    save(out/"repeat_overview.csv",summary)
