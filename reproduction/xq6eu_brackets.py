"""Retrospective check of code-present, omitted, code-present trajectories.

Offline only. No inference or execution of uploaded programs. By default the
review packet supplies all the inputs. Optional author readback compares those
same texts with the six retained upload paths, including shared suite bundles.
"""
import argparse
from base64 import b64decode
from collections import Counter
import csv
from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
from math import gcd, lcm
from pathlib import Path
import re
import sys
import zlib

HERE = Path(__file__).resolve().parent
PAPER = HERE.parent/"paper/xq6eu_tse"
sys.path[:0] = [str(PAPER), str(HERE)]
import check_display as independent
from design import ARMS, PROFILES, REPEAT, clients, schedule
from records import PANEL, Source, decode, instant, sha, wire
from streams import read_all
import xq6eu_messages as text
del sys.path[:2]

DIRECT = ("copy","named")
MODES = ("main","table","repeat")
CLASSES = ("same","middle_only","early_only","late_only")
PLAN = "96919cd7be2a31497cda4c06d2c8f1a63e98320eafeb0b5db6220d727fd84e1e"


def need(ok, why):
    if not ok:
        raise ValueError(why)


def pattern(path):
    need(len(path)==3 and all(type(v) is int and v in (0,1) for v in path), "binary triplet required")
    a,b,c = path
    if a == c:
        return "same" if a == b else "middle_only"
    return "early_only" if a != b else "late_only"


@dataclass(frozen=True)
class Trial:
    profile: str
    uid: str
    project: str
    arm: str
    files: tuple
    positions: tuple
    loss: tuple   # Integer / 80. For controls this is instead error on a direct item.
    different: int
    both: bool
    tokens_removed: int

    @property
    def free(self):
        return self.files[0] != self.files[2]


def strip_code(message, source):
    intro, sep, rest = message.partition("\n")
    block = "Common code with an explicit argument:\n"+source.rstrip()+"\n"
    need(sep and rest.startswith(block) and rest.count(block)==1, "common code boundary")
    return intro+"\n"+rest[len(block):]


def upload(raw, local):
    """Treat every notebook as inert data. Reject changed or ambiguous variant bytes."""
    need(sha(raw)==local["notebook"], "notebook identity")
    cells=decode(raw)["cells"]
    need(len(cells)==3 and all(not c["outputs"] for c in cells), "notebook layout")
    parts=re.findall(r"^    '([A-Za-z0-9+/=]+)'$", "".join(cells[1]["source"]), re.MULTILINE)
    need(bool(parts), "missing literal payload")
    payload=zlib.decompress(b64decode("".join(parts),validate=True))
    need(sha(payload)==local.get("bundle",local["study"]), "payload identity")
    result=decode(payload)
    if "bundle" in local:
        variants=result["variants"]
        need([v["mode"] for v in variants]==["table","repeat","value"], "suite structure")
        result=next(v for v in variants if v["mode"]==local["mode"])
    need(sha(wire(result))==local["study"] and result["mode"]==local["mode"] and
         len(result["inputs"])==local["count"], "variant identity")
    return result["inputs"]


def readback(src, root, panel, schedules, bank):
    """Match all layouts, explicit code, physical letters and request probabilities."""
    specs=src.obj(PANEL)
    by_package={s["package"]: text.client(src.z,root,k,s) for k,s in specs.items()}
    need(len(by_package)==len(panel)==30, "client roster")
    uploads={}
    for mode in MODES:
        expected=[s for t,s in schedules[mode]]
        for profile in PROFILES:
            lane=bank[mode,profile]
            job,={d.job for d in lane.values()}
            if job not in uploads:
                local=src.obj("Inputs/Runs/"+job+"/local.json")
                raw=(root/"cloud"/job/"upload"/"run.ipynb").read_bytes()
                messages=upload(raw,local)
                need(local["mode"]==mode and messages==expected, "upload order or content")
                uploads[job]=(local["notebook"],messages)
            prompts=uploads[job][1]
            for task,d in lane.items():
                need(text.request(profile,prompts[d.index-1])==d.request, "actual payload digest")
    parsed=[]
    for (task,msg),(ot,short) in zip(schedules["main"],schedules["table"], strict=True):
        t,menu,probs=text.interpret(msg,by_package)
        need(task==ot==t and strip_code(msg,panel[t.pid].code)==short, "layout or code transformation")
        if t.arm in ARMS:
            need(probs==(Q(task.p0(),10),1-Q(task.p0(),10)), "independent request distribution")
        else:
            need(probs is None, "direct task")
        for mode,profile in product(MODES,PROFILES):
            d=bank[mode,profile].get(task)
            if d is not None:
                need(menu.get(text.letter(d.raw))==d.choice, "menu decoding")
        parsed.append((t,menu,probs))
    text.check_design(parsed,by_package)
    return dict(paths=len(uploads), notebooks=len({h for h,m in uploads.values()}),
                requests=sum(len(bank[m,p]) for m,p in product(MODES,PROFILES)))


def losses(t,calls):
    """Enumerate the 40 latent worlds. Condition on the exact displayed information."""
    if t.arm in DIRECT:
        truth = (t.target ^ t.flip) if t.arm=="copy" else t.target
        return tuple(80*int(i!=truth) for i in (0,1))
    n=0
    hits=[0,0]
    for truth,rate,ticket in product((0,1),(1,9),range(10)):
        if t.arm!="hidden" and t.rate!=rate:
            continue
        seen=truth if ticket<rate else 1-truth
        if calls[0][seen]!=calls[0][t.obs%2]:
            continue
        n+=1
        for i in (0,1):
            hits[i]+=sum(pair[i]!=pair[truth] for pair in calls[2:])
    need(n>0 and all(v*10%n==0 for v in hits), "request mass")
    return tuple(v*10//n for v in hits)


def ordered(bank, key, schedules):
    """Check within-profile order, also at boundaries between the three lanes."""
    end=None
    for mode in MODES:
        lane=bank[mode,key]
        need(list(lane)==[t for t,s in schedules[mode]],"schedule mismatch")
        for i,(t,s) in enumerate(schedules[mode],1):
            d=lane[t]
            need(d.task==t and d.index==i and d.state=="valid" and type(d.choice) is int
                 and d.choice in (0,1) and sha(s.encode())==d.prompt
                 and text.request(key,s)==d.request, "incomplete, invalid or mismatched request")
            a,b=instant(d.launched),instant(d.ended)
            need((end is None or end<=a) and a<=b,"chronology")
            end=b


def load(author=None):
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,11),"CPython 3.11")
    calls, raw=independent.evidence()
    with Source() as src:
        panel=clients(src)
        bank,_,_=read_all(src,panel)
        schedules={m:schedule(panel,m) for m in MODES}
        checked=None if author is None else readback(src,author,panel,schedules,bank)
    main=schedules["main"]
    repeat=schedules["repeat"]
    need([pair for pair in main if pair[0].pid in REPEAT]==repeat and len(repeat)==404, "retest subset")
    for p in PROFILES:
        ordered(bank,p,schedules)
    rows=[]
    for (t,s),(v,short) in zip(main,schedules["table"],strict=True):
        c=panel[t.pid]
        need(t==v and strip_code(s,c.code)==short,"additional prompt difference")
        series=calls[t.pid]
        distance=sum(a!=b for a,b in series[2:])
        both=series[1][0]==series[1][1]
        need(distance==sum(c.mask)>0 and c.both==both, "call equality")
        risk=losses(t,series)
        factor=distance if t.arm in ARMS else 8
        need(risk==((10-t.p0())*factor,t.p0()*factor), "loss disagreement")
        for p in PROFILES:
            modes=MODES if t.pid in REPEAT else MODES[:2]
            ds=tuple(bank[m,p][t] for m in modes)
            need(all(raw[m,p][t]==(d.choice,d.index) for m,d in zip(modes,ds,strict=True)),
                 "independent journal decoding")
            a,b=ds[:2]
            need(a.index==b.index and a.request!=b.request,"comparison order")
            if t.pid in REPEAT:
                r=ds[2]
                need((a.request,a.prompt,a.prompt_tokens)==(r.request,r.prompt,r.prompt_tokens),
                     "repeat payload")
            rows.append(Trial(p,t.uid(),t.pid,t.arm,tuple(d.choice for d in ds),
                              tuple(d.index for d in ds),risk,distance,both,a.prompt_tokens-b.prompt_tokens))
    need(len(rows)==len({(r.profile,r.uid) for r in rows})==6228 and
         sum(len(r.files) for r in rows)==13668,"scope")
    return rows,checked


def group(rows, p, a):
    return [r for r in rows if (p=="panel" or r.profile==p)
            and (r.arm in ARMS if a=="inference" else r.arm==a)]


def weights(rows):
    sizes=Counter((r.project,r.profile,r.arm) for r in rows)
    blocks=Counter(a for j,p,a in sizes)
    denoms=[sizes[r.project,r.profile,r.arm]*blocks[r.arm] for r in rows]
    common=lcm(*denoms)
    return [common//d for d in denoms], 80*common


def mean_pct(rows,i):
    w,scale=weights(rows)
    need(len({r.arm for r in rows})==1 and rows and sum(w)*80==scale, "one balanced arm")
    return Q(100*sum(a*r.loss[r.files[i]] for a,r in zip(w,rows,strict=True)),scale)


def difference(rows,i,j):
    changed=[r for r in rows if r.files[i]!=r.files[j]]
    moves=Counter((x>y)-(x<y) for x,y in
                  ((r.loss[r.files[i]],r.loss[r.files[j]]) for r in changed))
    return dict(n=len(rows), changed=len(changed), calls=sum(r.different for r in changed),
                both=sum(r.both for r in changed), both_calls=sum(r.different for r in changed if r.both),
                better=moves[1],worse=moves[-1],equal=moves[0])


def table(name):
    with (PAPER/"results"/(name+".csv")).open(encoding="utf8",newline="") as f:
        return list(csv.DictReader(f))


def reconcile(all_rows,repeated):
    """Compare the two outer margins and the early/middle margin with existing outputs."""
    seen=set()
    for f in table("formats"):
        mode,p,a=f["mode"],f["profile"],f["arm"]
        if mode not in ("table","repeat"):
            continue
        need((mode,p,a) not in seen,"duplicate comparison")
        seen.add((mode,p,a))
        index=MODES.index(mode)
        rows=group(all_rows if mode=="table" else repeated,p,a)
        result=difference(rows,0,index)
        base,alt=mean_pct(rows,0),mean_pct(rows,index)
        need(int(f["valid"])==len(rows)==int(f["n"]) and
             all(int(f[k])==result[k] for k in ("n","changed","better","worse")) and
             int(f["output_changes"])==result["calls"], "switch margin "+repr((mode,p,a)))
        need(all(abs(Q(f[k])-v)<Q(1,10**9) for k,v in
                 (("base_loss_pct",base),("alternative_loss_pct",alt),("delta_pp",base-alt))),
             "loss margin "+repr((mode,p,a)))
    need(seen==set(product(("repeat","table"),PROFILES,ARMS+DIRECT)),"format coverage")
    seen=set()
    for row in table("repeat_effects"):
        p,a=row["profile"],row["arm"]
        x=difference(group(repeated,p,a),0,2)
        need((p,a) not in seen and all(int(row[k])==x[v] for k,v in
             zip(("pairs","switched","outputs_changed","both","lower","higher","unchanged"),
                 ("n","changed","calls","both","better","worse","equal"),strict=True)),
             "repeat margin")
        seen.add((p,a))
    need(seen==set(product(PROFILES,ARMS+DIRECT)),"repeat coverage")


def boundaries(rows):
    """Minimum cuts in the common serial clock for arbitrary piecewise-constant decisions."""
    need(len({r.profile for r in rows})==1 and all(len(r.positions)==3 for r in rows),"clock scope")
    gaps=[]
    for r in rows:
        # Count actual requests even if a project did not enter the repeat set.
        seq=tuple(u+2076*j for j,u in enumerate(r.positions))
        need(0 < seq[0] < seq[1] < seq[2] and seq[0]<=2076 and
             2076<seq[1]<=4152 and 4152<seq[2]<=4556, "lane offsets")
        for j in (0,1):
            if r.files[j]!=r.files[j+1]:
                gaps.append((seq[j],seq[j+1]-1))
    cuts=[]
    for a,b in sorted(gaps,key=lambda it: it[1]):
        if not cuts or cuts[-1]<a:
            cuts.append(b)
    need(all(any(a<=i<=b for i in cuts) for a,b in gaps),"missed time interval")
    # The fixed phase boundaries are a separate, generally nonminimal construction.
    need(all(any(a<=i<=b for i in (2076,4152)) for a,b in gaps),"impossible phase ordering")
    need(max((sum(x!=y for x,y in zip(r.files,r.files[1:])) for r in rows),default=0)
         <=len(cuts)<=2,"inconsistent minimum")
    return dict(minimum=len(cuts), cuts=cuts, unequal_steps=len(gaps))


def terms(rows, metric):
    """Return (contribution at the early choice, at its opposite, outer disagreement)."""
    need(rows and all(len(r.files)==3 for r in rows), "missing outer choice")
    if metric in ("switches","calls","masked","masked_calls"):
        sizes=[dict(switches=1,calls=r.different,masked=int(r.both),
                    masked_calls=r.both*r.different)[metric] for r in rows]
        return [(s*int(r.files[0]!=r.files[1]),s*int(r.files[0]==r.files[1]),r.free)
                for s,r in zip(sizes,rows,strict=True)],1
    kinds={r.arm for r in rows}
    need((metric=="loss" and len(kinds)==1) or
         (metric=="contrast" and kinds=={"hidden","stated"}),"invalid loss scope")
    scales,den=weights(rows)
    values=[]
    for r,m in zip(rows,scales,strict=True):
        if metric=="contrast" and r.arm=="stated":
            m=-m
        x,y,_=r.files
        values.append((m*(r.loss[x]-r.loss[y]),m*(r.loss[1-x]-r.loss[y]),r.free))
    return values, Q(den,100)  # Convert totals into percentage points.


def optimized(values):
    """Linear objectives with Hamming cost. Sort favorable nonzero steps on each side."""
    kmax=sum(not u for a,b,u in values)
    for sign in (1,-1):
        total=sum((min(sign*a,sign*b) if u else sign*a) for a,b,u in values)
        steps=sorted(min(0,sign*(b-a)) for a,b,u in values if not u)
        need(len(steps)==kmax,"budget")
        curve=[sign*total]
        for d in steps:
            total+=d
            curve.append(sign*total)
        yield curve


def min_cost(values):
    """Independent exact support recurrence. Keep the cheapest path to each sum."""
    g=gcd(*(v for x,y,u in values for v in (x,y))) or 1
    states={0:0}
    for a,b,free in values:
        a,b=a//g,b//g
        if a==b==0:
            continue
        following={s+a:c for s,c in states.items()}
        extra=int(not free)
        for s,c in states.items():
            if c+extra<following.get(s+b,len(values)+1):
                following[s+b]=c+extra
        states=following
    return {s*g:c for s,c in states.items()}


def bounds(rows,metric):
    """Check both endpoints at every budget, separately test membership of zero."""
    values,den=terms(rows,metric)
    low,high=optimized(values)
    support=min_cost(values)
    limits={}
    for value,cost in support.items():
        a,b=limits.get(cost,(value,value))
        limits[cost]=min(a,value),max(b,value)
    left,right=limits[0]
    first=None
    for k,(a,b) in enumerate(zip(low,high,strict=True)):
        x,y=limits.get(k,(left,right))
        left,right=min(left,x),max(right,y)
        need((a,b)==(left,right),"dynamic and ordered optima differ")
        if first is None and a<=0<=b:
            first=k
    need(first is not None and 0 in support and support[0]>=first,"zero construction")
    def point(i):
        return [Q(low[i])/den,Q(high[i])/den]
    return dict(restricted=point(0),unrestricted=point(-1),span_zero=first,
                exact_zero=support[0],exception_candidates=len(low)-1)


def trajectory(rows):
    tally=Counter(pattern(r.files) for r in rows)
    special=[r for r in rows if pattern(r.files)=="middle_only"]
    info=difference(special,0,1)
    need(info["n"]==info.pop("changed")==tally["middle_only"] and
         info["n"]==info["better"]+info["worse"]+info["equal"] and
         tally["middle_only"]+tally["early_only"]==difference(rows,0,1)["changed"] and
         tally["early_only"]+tally["late_only"]==difference(rows,0,2)["changed"] and
         tally["middle_only"]+tally["late_only"]==difference(rows,1,2)["changed"],"trajectory margins")
    low,high=min(r.tokens_removed for r in rows),max(r.tokens_removed for r in rows)
    result=dict(n=len(rows),patterns={s:tally[s] for s in CLASSES},returns=info,
                reported_token_decrease=[low,high],calls_total=8*len(rows))
    if all(r.arm in ARMS for r in rows):
        result.update(switches=bounds(rows,"switches"),calls=bounds(rows,"calls"))
    return result


def arm_summary(rows):
    record=trajectory(rows)
    record.update(error_pct=[mean_pct(rows,i) for i in range(3)],difference_pp=bounds(rows,"loss"))
    return record


def summarize(rows):
    repeated=[r for r in rows if len(r.files)==3]
    need(len(repeated)==1212 and {r.project for r in repeated}==set(REPEAT), "expected six projects")
    reconcile(rows,repeated)
    out={}
    for p in (*PROFILES,"panel"):
        sample=[r for r in repeated if p=="panel" or r.profile==p]
        inference=group(sample,p,"inference")
        total=trajectory(inference)
        for metric in ("masked","masked_calls"):
            total[metric]=bounds(inference,metric)
        arms={a:arm_summary(group(sample,p,a)) for a in ARMS+DIRECT}
        target=[r for r in sample if r.arm in ("hidden","stated")]
        delta=bounds(target,"contrast")
        for item in ("restricted","unrestricted"):
            need(delta[item]==[-v for v in reversed(arms["stated"]["difference_pp"][item])],
                 "hidden loss fixed")
        levels=[x-y for x,y in zip(arms["hidden"]["error_pct"],arms["stated"]["error_pct"],strict=True)]
        result=dict(arms=arms,inference=total,hidden_minus_stated=levels,change_in_contrast_pp=delta)
        if p!="panel":
            result["boundaries"]=boundaries(sample)
        out[p]=result
    with_early=out["panel"]["hidden_minus_stated"]
    need(with_early[0]==Q(25,144) and with_early[2]==0,"six-project endpoint contrast")
    all_cases={}
    for a in ARMS+DIRECT:
        v=group(rows,"panel",a)
        all_cases[a]=dict(comparison=difference(v,0,1),error_pct=[mean_pct(v,i) for i in (0,1)])
    need(all_cases["hidden"]["error_pct"][0]-all_cases["stated"]["error_pct"][0]==-Q(3,4),
         "main H1 contrast")
    examples={}
    for r in repeated:
        if pattern(r.files)=="middle_only" and r.arm in ARMS and r.both:
            x,y,_=r.files
            effect="lower" if r.loss[y]<r.loss[x] else "higher" if r.loss[y]>r.loss[x] else "equal"
            examples.setdefault(effect,dict(profile=r.profile,uid=r.uid,positions=r.positions,files=r.files,
                differing_calls=r.different,loss_over_80=[r.loss[i] for i in r.files]))
    need(set(examples)=={"lower","higher","equal"},"examples")
    return dict(repeated=out,full_pair_only=all_cases,first_examples_in_design_order=examples)


def report(data):
    print("Retrospective. Existing replies only. C = code, O = omission, R = repeat.")
    print("Main versus omission, 30 projects. Loss is direct error on controls.")
    for k,v in data["full_pair_only"].items():
        d=v["comparison"]
        print(f"{k:10}  {d['changed']:4}/{d['n']:<5}  {' '.join(f'{float(x):8.4f}%' for x in v['error_pct'])}")
    for p,d in data["repeated"].items():
        print("\nSix projects.",p)
        print("Arm             n    same   O-only C-only R-only  C %     O %     R %")
        for a,v in d["arms"].items():
            print(f"{a:11}{v['n']:6}",*(f"{s:6}" for s in v["patterns"].values()),
                  *(f"{float(x):7.3f}" for x in v["error_pct"]))
        print("Only the middle choice differs, inference requests",d["inference"]["returns"])
        print("Minimum regime boundaries",d.get("boundaries",{}).get("minimum","per profile"))
        print("Hypothetical C at O time minus O, pp. At most one change per prompt.")
        for label,rec in [*( (k,v["difference_pp"]) for k,v in d["arms"].items()),
                          ("H-S diff",d["change_in_contrast_pp"])]:
            print(f"{label:11}",*(f"{float(x):9.4f}" for x in rec["restricted"]),
                  f"exceptions to span / attain zero: {rec['span_zero']}/{rec['exact_zero']}")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--author-records",type=Path,help="optional retained study root")
    p.add_argument("--json",action="store_true",help="exact rational output to stdout")
    p.add_argument("--example",metavar="PROFILE/UID",help="inspect one repeated choice without printing raw inputs")
    args=p.parse_args()
    note=(HERE/"XQ6EU_BRACKETS.md").read_bytes().split(b"\n## Observed trajectories",1)[0].rstrip()+b"\n"
    need(sha256(note).hexdigest()==PLAN,"retrospective plan")
    rows,checked=load(args.author_records)
    data=summarize(rows)
    data.update(status="Post hoc, no causal code comparison or new answers",
                plan_sha256=PLAN,author_readback=checked)
    if args.example:
        examples=[r for r in rows if r.profile+"/"+r.uid==args.example and len(r.files)==3]
        need(len(examples)==1,"unknown repeated observation")
        print(json.dumps(vars(examples[0]),sort_keys=True))
    elif args.json:
        print(json.dumps(data,indent=2,sort_keys=True,default=str))
    else:
        if checked is not None:
            print("Upload paths, distinct notebooks and matching request hashes",checked)
        report(data)


if __name__=="__main__":
    main()
