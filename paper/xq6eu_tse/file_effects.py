"""Rebuild S9 frame E file holdouts and separate size and composition.

All primary inputs are stored per-snapshot fact records. Check the older CSV
tables only after reconstruction. Never import the historical scorer, access
external sources, or pool this sample with XQ6EU.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
import gzip
from itertools import combinations
from math import comb, lcm
from pathlib import Path
from random import Random
import re
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from history import checked_archive, expect, rows
from records import HERE, decode, pin, pretty, render, require, sha, tabulate
from selection import s9_bytes

RULES=("blob","owner","union")
SCOPES=("full","unshared")
GAINS=("all_payload","compact_vs_payload","compact_vs_file","payload_vs_file")
TERMS=("total","size","composition")


def avg(values):
    seq=list(values)
    return sum(seq,F())/len(seq)


def pct(x):
    return round(float(x*100),10) if x is not None else None


def by_dp(signs,m):
    """Polynomial coefficients by subset size and net error margin."""
    require(0<=m<=len(signs),"subset size")
    tables=[Counter() for _ in range(m+1)]
    tables[0][0]=1
    for i,sign in enumerate(signs):
        for r in range(min(i+1,m),0,-1):
            for margin,n in tables[r-1].items():
                tables[r][margin+sign]+=n
    return tables[m]


@lru_cache(maxsize=4096)
def subset_dist(pro_l,pro_c,ties,m):
    """Exact probability of choosing L under C and L tiebreaks."""
    n=pro_l+pro_c+ties
    require(0<m<=n and min(pro_l,pro_c,ties)>=0,"nonempty reference")
    ways=Counter()
    for i in range(min(pro_l,m)+1):
        for j in range(min(pro_c,m-i)+1):
            k=m-i-j
            if k<=ties:
                ways[i-j]+=comb(pro_l,i)*comb(pro_c,j)*comb(ties,k)
    den=comb(n,m)
    require(sum(ways.values())==den and
            by_dp([1]*pro_l+[-1]*pro_c+[0]*ties,m)==ways,"subset enumeration")
    strict=sum(k for margin,k in ways.items() if margin>0)
    return F(strict,den),F(strict+ways[0],den)


@dataclass(frozen=True)
class Entry:
    slot:int
    repo:str
    values:dict
    paths:dict
    digests:dict

    @property
    def owner(self):
        return self.repo.partition("/")[0].casefold()

    def exclude(self,shared):
        kept={p:v for p,v in self.paths.items() if self.digests[p] not in shared}
        present={x for keys in kept.values() for x in keys}
        return Entry(self.slot,self.repo,{x:self.values[x] for x in sorted(present)},kept,
                     {p:self.digests[p] for p in kept})


def inputs(z):
    projects={}
    users=defaultdict(set)
    roster=list(rows(z,"inputs/roster.csv"))
    require(len(roster)==len({r["repo_id"] for r in roster})==700,"S9 roster")
    for i,r in enumerate(roster,1):
        payload=decode(gzip.decompress(z.read("inputs/facts/"+r["repo_id"]+".json.gz")))
        require(payload["row"]==r and (payload["status"]=="ok")==("facts" in payload),"fact identity")
        if "facts" not in payload:
            continue
        facts=payload["facts"]
        pin(s9_bytes(facts),payload["facts_sha256"],"stored facts")
        repo=r["repo"]
        paths,hashes={},{}
        for part in facts["files"]:
            p,d=part["path"],part["sha256"]
            require(re.fullmatch("[a-f0-9]{64}",d),"file SHA-256 representation")
            if part["subset"]=="tests":
                users[d].add(repo)
            sites=[s[-1] for s in part["sites"] if s[0]=="A"]
            if sites:
                require(part["subset"]=="tests" and p not in paths,"contributing path")
                paths[p]=tuple(sites)
                hashes[p]=d
        if r["frame"]!="E":
            continue
        values=facts["A"]
        require(repo not in projects and {k for v in paths.values() for k in v}==set(values),
                "fixture-to-path coverage")
        for key,item in values.items():
            require(all(re.fullmatch("[0-9a-f]{64}",s) for s in (key,item["payload"]))
                    and all(type(item[k]) is int and item[k] in (0,1) for k in "CL"),"fixture")
        projects[repo]=Entry(i,repo,values,paths,hashes)
    require(len(projects)==286,"E scans")
    return projects,{d:names for d,names in users.items() if len(names)>1}


def training(values,keys,target):
    return {x for x in keys if values[x]["payload"]!=values[target]["payload"]}


def fit(values,keys,k):
    nc,nl=(sum(values[x][s] for x in keys) for s in "CL")
    choice="L" if nl<nc else "C"
    item=values[k]
    return dict(payload=item["payload"],C=item["C"],L=item["L"],training=len(keys),
                train_L_errors=nl,train_C_errors=nc,choice=choice,tie=int(nc==nl),
                oracle=min(item["C"],item["L"]),adaptive=item[choice],
                tie_L=item["C" if nc<nl else "L"])


def decompose(values,k,whole,fewer,a,b):
    require(fewer and fewer<=whole and k not in whole,"retained training")
    votes=Counter(values[x]["C"]-values[x]["L"] for x in whole)
    strict,weak=subset_dist(votes[1],votes[-1],votes[0],len(fewer))
    out={}
    for label,keys in (("P",whole),("F",fewer)):
        votes=Counter(values[x]["C"]-values[x]["L"] for x in keys)
        out.update({label+"_favor_L":votes[1],label+"_favor_C":votes[-1],label+"_tie":votes[0]})
    for suffix,prob,rule in (("",strict,"adaptive"),("_tieL",weak,"tie_L")):
        ref=(1-prob)*values[k]["C"]+prob*values[k]["L"]
        out.update({"p_L"+suffix:prob,"reference"+suffix:ref,"payload"+suffix:F(a[rule]),
                    "file"+suffix:F(b[rule]),"size"+suffix:ref-a[rule],
                    "composition"+suffix:b[rule]-ref,"total"+suffix:F(b[rule]-a[rule])})
        require(out["total"+suffix]==out["size"+suffix]+out["composition"+suffix],
                "case decomposition")
        if len(fewer)==len(whole):
            require(out["size"+suffix]==out["composition"+suffix]==0,"intact set")
    return out


def assess(p):
    """One training vote per unique expected string, including across files."""
    values=p.values
    occurrences=Counter(k for v in p.paths.values() for k in v)
    groups={v["payload"] for v in values.values()}
    all_rows={}
    pairs=[]
    for k in sorted(values):
        other=training(values,values,k)
        a=fit(values,other,k)
        all_rows[k]=dict(**a,occurrences=occurrences[k],eligible=len(groups)>1)
    containing=defaultdict(set)
    for path,keys in p.paths.items():
        for key in keys:
            containing[key].add(path)
    for path,keys in sorted(p.paths.items()):
        rest={k for k,names in containing.items() if names-{path}}
        for k in sorted(set(keys)):
            whole=training(values,values,k)
            fewer=training(values,rest,k)
            if not fewer:
                continue
            a=all_rows[k]
            b=fit(values,fewer,k)
            terms=decompose(values,k,whole,fewer,a,b)
            pairs.append(dict(path=path,key=k,train_P=len(whole),train_F=len(fewer),fit=b,
                              moved=int(a["choice"]!=b["choice"]),**terms))
    stats=dict(unique=len(values),C=sum(x["C"] for x in all_rows.values()),
               adaptive=sum(x["adaptive"] for x in all_rows.values()),n=len(pairs),
               compact=sum(v["fit"]["C"] for v in pairs),payload=sum(int(v["payload"]) for v in pairs),
               file=sum(int(v["file"]) for v in pairs),moves=sum(x["moved"] for x in pairs),
               reduced=sum(x["total"]<0 for x in pairs),increased=sum(x["total"]>0 for x in pairs))
    require(len(groups)>1 or not pairs,"heldout eligibility")
    return dict(meta=p,base=all_rows,matched=pairs,stats=stats,eligible=len(groups)>1)


def partition(projects,rule):
    """Construct equivalence classes by union of shared labels on this set."""
    require(rule in RULES and projects,"components")
    labels={}
    root={name:name for name in projects}
    def representative(k):
        while k!=root[k]:
            root[k]=root[root[k]]
            k=root[k]
        return k
    for repo in sorted(projects):
        info=projects[repo]["meta"]
        links=set()
        if rule in ("blob","union"):
            links.update(("blob",d) for d in info.digests.values())
        if rule in ("owner","union"):
            links.add(("owner",info.owner))
        for link in sorted(links):
            a=representative(repo)
            b=representative(labels.setdefault(link,repo))
            root[max(a,b)]=min(a,b)
    out=defaultdict(list)
    for repo in sorted(projects):
        out[representative(repo)].append(repo)
    return [tuple(out[k]) for k in sorted(out)]


def columns(projects,matched):
    stats={k:row["stats"] for k,row in projects.items()}
    if not matched:
        return {"all_payload":{k:F(r["C"]-r["adaptive"],r["unique"]) for k,r in stats.items()}}
    data={label:{k:F(r[a]-r[b],r["n"]) for k,r in stats.items()}
          for label in GAINS[1:] for a,b in (label.split("_vs_"),)}
    for term in TERMS:
        data[term]={k:avg(x[term] for x in row["matched"]) for k,row in projects.items()}
    require(all(-data["payload_vs_file"][k]==data["total"][k]==data["size"][k]+data["composition"][k]
                for k in stats),"project decomposition")
    return data


def sample(data,groups):
    """Sample one vector of dependent contrasts per component.

    Reproduce CPython Random.choices with equal probabilities via the half-open
    unit variates. Every column gets the identical draw. No interpolation.
    """
    n=len(groups)
    require(n>0,"empty comparison")
    keys=[k for group in groups for k in group]
    require(len(keys)==len(set(keys)) and all(set(v)==set(keys) for v in data.values()),"draw index")
    sizes=list(map(len,groups))
    largest=sizes.index(max(sizes))
    rng=Random(20261222)
    draws=[]
    if n>1:
        for _ in range(10000):
            choice=[int(rng.random()*n) for _ in range(n)]
            draws.append((choice,sum(map(sizes.__getitem__,choice))))
    for label,vec in data.items():
        scale=lcm(*(x.denominator for x in vec.values()))
        total=[int(scale*sum(vec[k] for k in g)) for g in groups]
        delta=avg(vec.values())
        equal=avg(F(s,scale*m) for s,m in zip(total,sizes,strict=True))
        low=high=mn=mx=drop=None
        if n>1:
            sims=sorted(F(sum(map(total.__getitem__,ix)),scale*m) for ix,m in draws)
            low,high=sims[249],sims[9749]
            omit=[F(sum(total)-s,scale*(len(keys)-m)) for s,m in zip(total,sizes,strict=True)]
            mn,mx,drop=min(omit),max(omit),omit[largest]
        yield label,dict(projects=len(keys),groups=n,largest=sizes[largest],
             improved=sum(x>0 for x in vec.values()),tied=sum(x==0 for x in vec.values()),
             worse=sum(x<0 for x in vec.values()),delta_pp=delta,equal_group_pp=equal,
             low_pp=low,high_pp=high,delete_min=mn,delete_max=mx,delete_largest=drop)


def exhaustive(details):
    """Enumerate the complement when smaller. No combination is sampled.

    Work from the public vote counts and score through retained margins, with
    no use of either probability algorithm in subset_dist().
    """
    totals=Counter()
    for r in details:
        n,m=int(r["train_P"]),int(r["train_F"])
        a,b,t=(int(r["P_"+k]) for k in ("favor_L","favor_C","tie"))
        require(n==a+b+t and 0<m<=n,"exhaustive denominator")
        signs=(1,)*b+(-1,)*a+(0,)*t
        # Signs now use legacy errors minus compact errors.
        small=min(m,n-m)
        strict=tied=count=0
        for margin in map(sum,combinations(signs,small)):
            net=margin if m==small else b-a-margin
            count+=1
            strict+=net<0
            tied+=net==0
        require(count==comb(n,m) and F(strict,count)==F(r["p_L"]) and
                F(strict+tied,count)==F(r["p_L_tieL"]),"exhaustive probability")
        for suffix,num in (("",strict),("_tieL",strict+tied)):
            avg_loss=F(num*r["legacy"]+(count-num)*r["compact"],count)
            require(avg_loss==F(r["reference"+suffix]),"exhaustive risk")
        totals[r["scope"]]+=count
    return dict(totals)


def model_results(all_projects):
    summary=[]
    membership={}
    for scope,records in all_projects.items():
        for matched in (False,True):
            selected={k:v for k,v in records.items() if (v["matched"] if matched else v["eligible"])}
            unit="paired" if matched else "payload"
            denom="n" if matched else "unique"
            data=columns(selected,matched)
            for rule in RULES:
                group=partition(selected,rule)
                for i,g in enumerate(group,1):
                    for name in g:
                        membership[scope,unit,rule,name]=(i,len(g))
                largest=max(group,key=len)
                focus=[selected[k] for k in largest]
                for label,values in sample(data,group):
                    summary.append(dict(scope=scope,unit=unit,rule=rule,comparison=label,
                            direction="error increase" if label in TERMS else "gain",
                            cases=sum(v["stats"][denom] for v in selected.values()),
                            largest_index=group.index(largest)+1,
                            largest_cases=sum(v["stats"][denom] for v in focus),
                            largest_added=sum(v["stats"]["increased"] for v in focus) if matched else "",
                            largest_corrected=sum(v["stats"]["reduced"] for v in focus) if matched else "",
                            **values))
    return summary,membership


def aggregates(scopes):
    result=[]
    for scope,items in scopes.items():
        for segment in ("all","interim","continuation"):
            selected=[v for v in items.values() if v["matched"] and
                      (segment=="all" or (v["meta"].slot<=373)==(segment=="interim"))]
            pairs=[r for v in selected for r in v["matched"]]
            for ties in ("C","L"):
                suffix="" if ties=="C" else "_tieL"
                for weighting in ("repository","case"):
                    def calc(k):
                        if not pairs:
                            return None
                        if weighting=="case":
                            return avg(r[k+suffix] for r in pairs)
                        return avg(avg(r[k+suffix] for r in v["matched"]) for v in selected)
                    estimates={k:calc(k) for k in ("payload","reference","file",*TERMS)}
                    if pairs:
                        require(estimates["total"]==estimates["size"]+estimates["composition"]
                                ==estimates["file"]-estimates["payload"],"scope decomposition")
                    result.append(dict(scope=scope,segment=segment,tie=ties,weighting=weighting,
                              projects=len(selected),cases=len(pairs),
                              smaller=sum(x["train_P"]>x["train_F"] for x in pairs),
                              introduced=sum(x["total"+suffix]>0 for x in pairs),
                              corrected=sum(x["total"+suffix]<0 for x in pairs),
                              **{k+"_pp":pct(x) for k,x in estimates.items()}))
    return result


def archived(z,scopes,shared,groups,summary):
    """Read archived comparisons here only, after fitting and resampling."""
    checked=Counter()

    def table(name):
        for row in rows(z,"results/"+name+".csv"):
            if name.startswith("A_") and (row["frame"]!="E" or row["split"] not in ("payload","file","noncopied")):
                continue
            checked[name]+=1
            yield row

    copies={(d,r) for d,names in shared.items() for r in names}
    for row in table("shared_test_blobs"):
        copies.remove((row["sha256"],row["repo"]))
    require(not copies,"unlisted shared file")
    features={}
    projects={}
    for scope,records in scopes.items():
        for name,r in records.items():
            label="payload" if scope=="full" else "noncopied"
            for k,x in r["base"].items():
                features[name,label,"",k]=x
            projects[name,label]=(r["eligible"],list(r["base"].values()))
            if scope=="full":
                projects[name,"file"]=(bool(r["matched"]),[x["fit"] for x in r["matched"]])
                for case in r["matched"]:
                    k=(name,"file",case["path"],case["key"])
                    require(k not in features,"duplicate path–fixture")
                    features[k]=dict(**case["fit"],eligible=True)
    for row in table("A_fixtures"):
        x=features.pop((row["repo"],row["split"],row["path"],row["fixture"]))
        expect(row,**x)
    for row in table("A_projects"):
        eligible,entries=projects.pop((row["repo"],row["split"]))
        expect(row,eligible=eligible,n=len(entries),groups=len({x["payload"] for x in entries}),
               **{k+"_errors":sum(v[k] for v in entries) for k in ("C","L","adaptive","tie_L","oracle")})
        if row["split"]=="file":
            p=scopes["full"][row["repo"]]["meta"]
            possible=sum(len(set(x)) for x in p.paths.values())
            expect(row,paths=len(p.paths),possible=possible,skipped=possible-len(entries))
    require(not features and not projects,"missing A scores")
    original={k:r for k,r in scopes["full"].items() if r["matched"]}
    paired={k:{j:v for j,v in r["stats"].items() if j not in ("C","unique","adaptive")} for k,r in original.items()}
    for row in table("matched_file_projects"):
        expect(row,**paired.pop(row["repo"]))
    require(not paired,"missing matched project")
    unlinked=list(sample({k:v for k,v in columns(original,True).items() if k in GAINS},
                          [(k,) for k in sorted(original)]))
    contrast=dict(unlinked)
    for row in table("matched_file"):
        label=row["left"]+"_vs_"+row["right"]
        item=contrast.pop(label)
        def rate(role):
            return 100*avg(F(x["stats"][role],x["stats"]["n"]) for x in original.values())
        expect(row,projects=len(original),cases=sum(x["stats"]["n"] for x in original.values()),
               left_pct=rate(row["left"]),right_pct=rate(row["right"]),
               gain_pp=100*item["delta_pp"],low_pp=100*item["low_pp"],high_pp=100*item["high_pp"],
               improved=item["improved"],worse=item["worse"],tied=item["tied"])
    require(not contrast,"missing matched comparison")
    details={(s,k):v["stats"] for s,records in scopes.items() for k,v in records.items() if v["eligible"]}
    for row in table("shared_projects"):
        expect(row,**details.pop((row["scope"],row["repo"])))
    require(not details,"project sensitivity coverage")
    membership={(s,u,k):pair for (s,u,rule,k),pair in groups.items() if rule=="blob"}
    for row in table("shared_groups"):
        scope,k,label=row["scope"],row["repo"],row["unit"]
        u={"all_payload":"payload","compact_vs_file":"paired"}[label]
        i,size=membership.pop((scope,u,k))
        s=scopes[scope][k]["stats"]
        value=F(s["C"]-s["adaptive"],s["unique"]) if u=="payload" else F(s["compact"]-s["file"],s["n"])
        expect(row,group=i,size=size,change_pp=100*value)
    require(not membership,"component membership")
    older={(x["scope"],x["comparison"]):x for x in summary if x["rule"]=="blob" and x["comparison"] in GAINS}
    for row in table("shared_sensitivity"):
        x=older.pop((row["scope"],row["comparison"]))
        expect(row,**{k:100*x[k] if isinstance(x[k],F) else x[k] for k in row})
    require(not older,"missing archived contrast")
    return dict(checked)


def public(scopes,groups):
    for scope,records in scopes.items():
        for repo,r in records.items():
            meta=r["meta"]
            for row in r["matched"]:
                key=row["key"]
                group={rule:groups[scope,"paired",rule,repo][0] for rule in RULES}
                yield dict(scope=scope,slot=meta.slot,path_sha256=sha(row["path"].encode()),
                           file_sha256=meta.digests[row["path"]],fixture=key,
                           payload_sha256=meta.values[key]["payload"],compact=meta.values[key]["C"],
                           legacy=meta.values[key]["L"],**group,
                           **{k:str(v) for k,v in row.items() if k not in ("fit","path","key")})


def run(z):
    raw,shared=inputs(z)
    scopes={scope:{repo:assess(x if scope=="full" else x.exclude(shared)) for repo,x in raw.items()}
            for scope in SCOPES}
    summary,membership=model_results(scopes)
    aggregate=aggregates(scopes)
    checks=archived(z,scopes,shared,membership,summary)
    details=list(public(scopes,membership))
    require(len({(x["slot"],x["scope"],x["path_sha256"],x["fixture"]) for x in details})==len(details),
            "public path identity")
    normalized=[]
    for x in summary:
        # For a positive error increase, 'improved' in the old gain table
        # would point the wrong way. Use sign-neutral labels in the new one.
        fields={k:pct(v) if isinstance(v,F) else v for k,v in x.items()
                if k not in ("improved","worse","tied")}
        normalized.append(dict(**fields,positive=x["improved"],zero=x["tied"],negative=x["worse"]))
    meta=dict(scans=len(raw),shared_test_blobs=len(shared),validated_rows=checks,
              archived_rows=sum(checks.values()),public_pairs=len(details))
    return details,aggregate,normalized,meta


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    p.add_argument("--exhaustive",action="store_true",help="also enumerate every subset of every matched case")
    args=p.parse_args()
    with checked_archive(9) as z:
        details,aggregate,summary,meta=run(z)
    for name,raw in (("pairs.csv",tabulate(details)),("effect.csv",tabulate(aggregate)),
                     ("clusters.csv",tabulate(summary)),("checks.json",pretty(meta))):
        render(HERE/"results"/("file_"+name),raw,args.write)
    if args.exhaustive:
        print("Enumerated",exhaustive(details))
    print(meta)
    print("Historical S9 frame E only. Positive size and composition terms mean more errors.")


if __name__=="__main__":
    main()
