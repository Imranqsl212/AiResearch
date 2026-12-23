"""Exploratory checks selected after inspecting the completed main estimates.

Keep profiles fixed. Never promote the best subgroup to primary. These tables
require the complete, all-valid primary schedule used in the author edition.
"""
from dataclasses import replace
from itertools import product
from statistics import mean

from . import schedule as s,score
from .panel_checks import read
from .stats import check,save,sensitivity,bootstrap

def compare(before,after):
    check(len(before)==len(after)>0 and all(type(x) is bool for x in [*before,*after]),"binary paired values")
    gained=sum(b and not a for a,b in zip(before,after,strict=True))
    lost=sum(a and not b for a,b in zip(before,after,strict=True))
    return dict(groups=len(before),before=sum(before),after=sum(after),gained=gained,lost=lost,
                retained=sum(before)-lost,neither=len(before)-sum(before)-gained)

def placement(rows,answers):
    check(len(rows)>0 and all(r.truth() is not None and r.arm in ("stated","posterior") for r in rows),
          "informative presentation")
    labels=[answers[r] for r in rows]
    check(all(v in ("A","B") for v in labels),"invalid label")
    files=[score.choose(r,a) for r,a in zip(rows,labels,strict=True)]
    pi=[r.first in (0,1) for r in rows]
    check(all(pi) or not any(pi),"mixed arms")
    return dict(n=len(rows),chose_A=labels.count("A"),chose_file0=files.count(0),
                first_menu=sum(x==("AB"[r.menu]) for x,r in zip(labels,rows,strict=True)),
                first_row=sum(x==r.first for x,r in zip(files,rows,strict=True)) if all(pi) else None,
                correct=sum(x==r.truth() for x,r in zip(files,rows,strict=True)),
                target_A=sum(r.letter(r.truth())=="A" for r in rows))

def comparisons(informative,profiles,answers):
    before=[]
    after=[[],[]]
    for p,pid,obs,r in product(profiles,informative,s.BITS,s.RATES):
        group=[s.Row(pid,"stated",flip,menu,obs,r) for flip,menu in product(s.BITS,repeat=2)]
        def correct(q):
            return score.choose(q,answers[p][q])==q.truth()
        before.append([correct(q) for q in group])
        for i in s.BITS:
            after[i].append([correct(replace(q,arm="posterior",first=i)) for q in group])
    for size in (1,2,4):
        def success(group):
            return [all(item[j:j+size]) for item in group for j in range(0,4,size)]
        old=success(before)
        x,y=map(success,after)
        for row,z in (("0",x),("1",y),("both",[u and v for u,v in zip(x,y,strict=True)])):
            yield dict(group_size=size,posterior_first=row,**compare(old,z))

def ordered_pair(r,answers):
    """Move the probability for file 0 from the first position to the second."""
    check(r.arm=="posterior" and r.first==0,"row pair origin")
    q=replace(r,first=1)
    x,y=score.choose(r,answers[r]),score.choose(q,answers[q])
    check(x in s.BITS and y in s.BITS,"both choices required")
    return x,y


def row_order_detail(out,clients,answers):
    """Describe order switches with projects as units. No new hypothesis test."""
    existing={(r["project"],r["profile"]):r for r in read(out/"transitions.csv")
              if r["arm"]=="posterior" and r["axis"]=="row"}
    check(len(existing)==90,"order coverage")
    parts=[]
    for pid in score.PID:
        o=clients[pid]
        origin=[r for r in s.grid(pid,o.shared) if r.arm=="posterior" and r.first==0]
        for p in s.PROFILES:
            z=existing[pid,p]
            choices=[ordered_pair(r,answers[p]) for r in origin]
            pairs=len(choices)
            first=choices.count((0,1))
            second=choices.count((1,0))
            change=first+second
            masked=change if o.diff and all(o.both_pass(t) for t in s.BITS) else 0
            check([pairs,change,masked,change*o.diff]==
                  [int(z[k]) for k in ("valid","switched","masked","outputs")],"matched switches")
            # Decompose expected false-pass risk independently under both presentations.
            a=b=0.
            for r in origin:
                q=replace(r,first=1)
                a+=score.row_score(r,o,answers[p][r],p)["false_pass"]
                b+=score.row_score(q,o,answers[p][q],p)["false_pass"]
            net10=int(z["introduced10"])-int(z["resolved10"])
            check(abs(b-a-net10/10)<1e-9,"change in missed errors")
            parts.append(dict(project=pid,profile=p,ambiguous=int(o.shared),pairs=pairs,
                stable_file0=choices.count((0,0)),stable_file1=choices.count((1,1)),
                first=first,second=second,switched=change,masked=masked,
                output_changes=change*o.diff,net10=net10))
    save(out/"order_by_project.csv",parts)
    measures=[("switched",1),("masked",1),("output_changes",8),("net10",10)]
    details=[]
    references=read(out/"transitions_summary.csv")
    for label,profiles in [("panel",s.PROFILES),*((p,(p,)) for p in s.PROFILES)]:
        items=[r for r in parts if r["profile"] in profiles]
        ref,=[r for r in references if r["profile"]==label and r["arm"]=="posterior"
                  and r["axis"]=="row" and r["scope"]=="all"]
        for metric,scale in measures:
            group=[mean(r[metric]/(scale*r["pairs"]) for r in items if r["project"]==k) for k in score.PID]
            key="outputs" if metric=="output_changes" else metric
            original=(float(ref["introduced_pct"])-float(ref["resolved_pct"]) if metric=="net10"
                      else float(ref[key+"_pct"]))
            check(abs(100*mean(group)-original)<1e-8,"separate order calculation")
            stats=dict(profile=label,metric=metric,projects=len(group),pct=100*mean(group),
                       pairs=sum(r["pairs"] for r in items),first=sum(r["first"] for r in items),
                       second=sum(r["second"] for r in items))
            if label=="panel":
                single=bootstrap(group)
                linked=bootstrap(group,score.BLOCKS)
                loo=sensitivity(group)
                stats.update(low=single["low_pp"],high=single["high_pp"],
                    linked_low=linked["low_pp"],linked_high=linked["high_pp"],
                    min_loo=loo["loo_min_pp"],max_loo=loo["loo_max_pp"])
            details.append(stats)
    save(out/"order_intervals.csv",details)


def calculate(main,out,clients,answers):
    if any(answers[p].get(r) not in ("A","B") for p in s.PROFILES for j in score.PID
           for r in s.grid(j,clients[j].shared)):
        return
    info=[j for j in score.PID if not clients[j].shared]
    check(len(info)==27,"informative count")
    controls=read(main/"controls.csv")
    passes=[]
    for p in s.PROFILES:
        k=[r for r in controls if r["profile"]==p]
        check(len(k)==6 and all(int(r["scheduled"])==120 for r in k),"control coverage")
        if all(int(r["correct"])>=90 for r in k):
            passes.append(p)
    layout=[]
    for p,flip,menu,first in product(s.PROFILES,s.BITS,s.BITS,(-1,0,1)):
        arm="stated" if first<0 else "posterior"
        rows=[s.Row(pid,arm,flip,menu,obs,rate,first)
              for pid,obs,rate in product(info,s.BITS,s.RATES)]
        t=placement(rows,answers[p])
        check(t["target_A"]==54 and t["n"]==108,"balanced target")
        layout.append(dict(profile=p,arm=arm,file_A=flip,menu_first="AB"[menu],
                           posterior_first=first,**t))
    save(out/"position_cells.csv",layout)
    full=list(s.PROFILES)
    subsets=[("panel",full),*[(p,[p]) for p in full]]
    if passes:
        subsets.append(("controls",passes))
    paired=[]
    ref=read(out/"layouts_totals.csv")
    for name,profiles in subsets:
        for r in comparisons(info,profiles,answers):
            if r["group_size"]==4:
                def count(code):
                    matches=[z for z in ref if z["profile"] in profiles and z["shared"]=="0" and z["first"]==code]
                    check(len(matches)==len(profiles),"layout cells")
                    return sum(int(z["all_correct"]) for z in matches)
                check(count("-1")==r["before"] and count("2" if r["posterior_first"]=="both"
                      else r["posterior_first"])==r["after"],"four-layout totals")
            check(r["gained"]-r["lost"]==r["after"]-r["before"],"paired totals")
            paired.append(dict(subset=name,profiles="|".join(profiles),**r))
    save(out/"matched_presentations.csv",paired)
    parts=read(main/"blocks.csv")
    lookup={(v["project"],v["profile"],v["arm"]):float(v["risk_pct"])/100
            for v in parts if v["profile"] in full}
    omissions=[]
    combinations=[("panel",full)]+[("omit_"+p,[x for x in full if p!=x]) for p in full]
    if passes:
        combinations.append(("controls",passes))
    mask=read(out/"transitions_summary.csv")
    for name,profiles in combinations:
        def losses(arm):
            return [mean(lookup[j,p,arm] for p in profiles) for j in score.PID]
        hidden,stated,posterior=map(losses,("hidden","stated","posterior"))
        diff=[a-b for a,b in zip(hidden,stated,strict=True)]
        elems=[z for z in mask if z["profile"] in profiles and z["scope"]=="all" and
               z["arm"]=="posterior" and z["axis"]=="row"]
        check(len(elems)==len(profiles),"order coverage")
        total=lambda key:sum(int(z[key]) for z in elems)
        omissions.append(dict(subset=name,profiles="|".join(profiles),
            hidden_pct=100*mean(hidden),stated_pct=100*mean(stated),posterior_pct=100*mean(posterior),
            **sensitivity(diff),**bootstrap(diff),posterior_pairs=total("valid"),
            switched=total("switched"),masked=total("masked")))
    fit,=[r for r in read(main/"contrasts.csv") if r["primary"]=="True"]
    check(all(abs(float(fit[k])-omissions[0][k])<1.e-7
              for k in ("delta_pp","low_pp","high_pp","wins","ties","losses")),"aggregate check")
    save(out/"profile_sensitivity.csv",omissions)
    row_order_detail(out,clients,answers)

def analyze(root,out=None):
    from .run_clients import receipts
    from .diagnostics import tables
    main=root/"Prospective"
    customers={pid:score.make_trace(v) for pid,v in receipts(root/"Receipts")}
    calculate(main,out or root/"Diagnostics",customers,tables(main/"main_ledger.csv"))

if __name__=="__main__":
    import sys
    from pathlib import Path
    analyze(Path(sys.argv[1]))
