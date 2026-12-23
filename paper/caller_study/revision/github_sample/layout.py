"""JSON layout prediction and byte comparisons, separately for each frozen frame."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from ..extension import external as first

pct=first.pct
METHODS=("L","C","adaptive","tie_L","oracle")
PAIR=("gained","lost","both_right","neither_right","both_candidates_fail",
      "train_ties","compact_selected","both_candidates_right","informative_fixtures")


def average(vals):
    vals=list(vals)
    return sum(vals,F(0))/len(vals) if vals else None


def percent(value):
    return pct(value) if value is not None else None


def count_errors(keys,features):
    return tuple(sum(features[k][method] for k in keys) for method in ("L","C"))


def paired_rows(rows,extra=None):
    n=len(rows)
    out=dict(n=n,groups=len({r["payload"] for r in rows}))
    out["eligible"]=out["groups"]>=2 if extra is None else bool(n)
    for method in METHODS:
        out[method+"_errors"]=sum(r[method] for r in rows)
        out[method+"_pct"]=pct(out[method+"_errors"],n)
    out.update(gained=sum(r["C"]>r["adaptive"] for r in rows),
               lost=sum(r["C"]<r["adaptive"] for r in rows),
               both_right=sum(r["C"]==r["adaptive"]==0 for r in rows),
               neither_right=sum(r["C"]==r["adaptive"]==1 for r in rows),
               both_candidates_fail=sum(r["L"]==r["C"]==1 for r in rows),
               train_ties=sum(r["tie"] for r in rows),
               compact_selected=sum(r["choice"]=="C" for r in rows),
               both_candidates_right=sum(r["L"]==r["C"]==0 for r in rows),
               informative_fixtures=sum(r["L"]!=r["C"] for r in rows))
    if out["gained"]-out["lost"]!=out["C_errors"]-out["adaptive_errors"]:
        raise ValueError("paired mismatch counts")
    out["reduction_pp"]=pct(out["gained"]-out["lost"],n) if out["eligible"] else None
    if extra is not None:
        out.update(extra)
    return out


def score(k,features,l,c,**fields):
    f=features[k]
    chosen="L" if l<c else "C"
    return dict(fixture=k,payload=f["payload"],L=f["L"],C=f["C"],**fields,
                train_L_errors=l,train_C_errors=c,tie=int(l==c),choice=chosen,
                adaptive=f[chosen],tie_L=f["L" if l<=c else "C"],oracle=min(f["C"],f["L"]))


def grouped(features,occurrences):
    groups=defaultdict(set)
    for k in occurrences:
        groups[features[k]["payload"]].add(k)
    a,b=count_errors(occurrences,features)
    totals={g:count_errors(keys,features) for g,keys in groups.items()}
    scores=[]
    for k in sorted(occurrences):
        g=features[k]["payload"]
        l,c=totals[g]
        scores.append(score(k,features,a-l,b-c,occurrences=occurrences[k],
                            training=len(occurrences)-len(groups[g])))
    return scores,paired_rows(scores)


def files_held_out(features,paths):
    """Use each distinct path/fixture once and remove its whole payload group."""
    files={path:set(keys) for path,keys in paths.items() if keys}
    possible=sum(map(len,files.values()))
    freq=Counter(k for keys in files.values() for k in keys)
    rows=[]
    for name,keys in sorted(files.items()):
        if len(files)<2:
            break
        rest={k for k,n in freq.items() if n>int(k in keys)}
        by_group=defaultdict(set)
        for k in rest:
            by_group[features[k]["payload"]].add(k)
        left,right=count_errors(rest,features)
        for k in sorted(keys):
            same=by_group[features[k]["payload"]]
            n=len(rest)-len(same)
            if n:
                l,c=count_errors(same,features)
                rows.append(score(k,features,left-l,right-c,path=name,training=n))
    return rows,paired_rows(rows,dict(paths=len(files),possible=possible,skipped=possible-len(rows)))


def project_a(repo,features,paths,blobs,copies):
    all_keys=Counter(k for keys in paths.values() for k in keys)
    if set(all_keys)!=set(features):
        raise ValueError("assertion identifiers")
    filtered=Counter(k for path,keys in paths.items() if blobs[path] not in copies for k in keys)
    rows,summary=grouped(features,all_keys)
    clean,summary_clean=grouped(features,filtered)
    by_file,summary_file=files_held_out(features,paths)
    output=[]
    for method,total,items in (("payload",summary,rows),("noncopied",summary_clean,clean),
                                ("file",summary_file,by_file)):
        out=dict(repo=repo,split=method,**total)
        details=[dict(repo=repo,split=method,eligible=out["eligible"],**r) for r in items]
        output.append((out,details))
    return output


def delta(r,base="C",method="adaptive"):
    return F(r[base+"_errors"]-r[method+"_errors"],r["n"])


def summarize(rows):
    good=[r for r in rows if r["eligible"]]
    mean=average(delta(r) for r in good)
    return dict(projects=len(good),fixtures=sum(r["n"] for r in good),reduction_pp=percent(mean),
                improved=sum(delta(r)>0 for r in good),worse=sum(delta(r)<0 for r in good),
                equal=sum(delta(r)==0 for r in good),
                **{method+"_pct":percent(average(F(r[method+"_errors"],r["n"]) for r in good))
                   for method in METHODS})


def other_projects(rows):
    # Estimate a single constant from *other* eligible projects.
    scores=[]
    if len(rows)>=2:
        total=sum(delta(x,"L","C") for x in rows)
        for x in rows:
            remaining=total-delta(x,"L","C")
            method="L" if remaining<0 else "C"
            scores.append(dict(repo=x["repo"],method=method,training_tie=int(remaining==0),
                n=x["n"],errors=x[method+"_errors"],adaptive_errors=x["adaptive_errors"],
                error_pct=pct(x[method+"_errors"],x["n"]),local_advantage_pp=pct(delta(x,method))))
    out=dict(projects=len(scores),legacy_selected=sum(r["method"]=="L" for r in scores),
        error_pct=percent(average(F(r["errors"],r["n"]) for r in scores)),
        local_advantage_pp=percent(average(F(r["errors"]-r["adaptive_errors"],r["n"]) for r in scores)))
    return scores,out


def attrition(projects,unseen):
    """Outer limits on a hypothetical enlarged sample, in percentage points."""
    if unseen < 0:
        raise ValueError("negative missing count")
    ds=[delta(p) for p in projects if p["split"]=="payload" and p["eligible"]]
    if any(abs(d)>1 for d in ds):
        raise ValueError("impossible project difference")
    n=len(ds)
    total=sum(ds,F())
    return [dict(observed=n,unscanned=unseen,extra_eligible=k,
                 lower_pp=pct(total-k,n+k),upper_pp=pct(total+k,n+k),
                 break_even_pp=pct(-total,k)) for k in range(unseen+1)]


def frame_a(frame,projects):
    raw=[r for r in projects if r["split"]=="payload"]
    good=sorted((r for r in raw if r["eligible"]),key=lambda r:r["repo"])
    main=first.aggregate_a(raw)
    change=summarize(good)
    if main["mean_reduction_pp"]!=change["reduction_pp"]:
        raise ValueError("legacy summary")
    n=len(good)
    directional=change["improved"]+change["worse"]
    owners=defaultdict(list)
    for r in good:
        owners[r["repo"].split("/")[0].lower()].append(delta(r))
    extra,global_summary=other_projects(good)
    removed=main.pop("deletion",{})
    main.update(frame=frame,primary=(frame=="E"),scanned=len(raw),
        empty=sum(r["n"]==0 for r in raw),single_group=sum(r["groups"]==1 for r in raw),
        with_any=sum(r["n"]>0 for r in raw),before_filter=sum(r["n"] for r in raw),
        sparse=(n<20 or directional<10),nonzero=directional,
        improved=change["improved"],worse=change["worse"],equal=change["equal"],
        ever_discordant=sum(r["gained"]+r["lost"]>0 for r in good),
        deletion_min=min(removed.values(),default=None),deletion_max=max(removed.values(),default=None),
        owners=len(owners),owner_pp=percent(average(average(v) for v in owners.values())),
        **{k:sum(r[k] for r in good) for k in PAIR})
    main["sensitivity"]={"five_groups":summarize([r for r in good if r["groups"]>=5]),
          "noncopied":summarize([r for r in projects if r["split"]=="noncopied"]),
          "file":summarize([r for r in projects if r["split"]=="file"]),
          "other_project_constant":global_summary}
    # An untrained replacement cannot exceed the fraction of C errors fixed by L.
    main["attainable_pp"]=percent(average(delta(r,"C","oracle") for r in good))
    main["gap_to_oracle_pp"]=percent(average(delta(r,"adaptive","oracle") for r in good))
    if n:
        main["legacy_minus_local_pp"]=percent(average(delta(r,"L") for r in good))
    deletions=[dict(repo=k,deletion_pp=v) for k,v in removed.items()]
    return main,deletions,extra


def request_rows(by_repository):
    """Rotation sorted by digests of canonical compact bytes, as in the first study."""
    deck=[]
    for repo,items in sorted(by_repository.items()):
        for rank,key in enumerate(sorted(items),1):
            deck.append((rank,repo,key))
    scores=[]
    for index,(rank,repo,key) in enumerate(sorted(deck),1):
        item=by_repository[repo][key]
        cause=("both" if item["escape_diff"] and item["space_diff"] else
               "escape" if item["escape_diff"] else "spaces" if item["space_diff"] else "neither")
        if item["byte_diff"]!=int(cause!="neither") or item["decoded_diff"]:
            raise ValueError("non-equivalent compact encoding")
        scores.append(dict(repo=repo,fixture=key,rotation=index,within=rank,selected=int(index<=200),
                           factor=cause,**item))
    return scores


def frame_b(by_repository):
    rows=request_rows(by_repository)
    projects=[]
    summary={}
    for arm,items in (("rotation",rows[:200]),("all",rows)):
        grouped=defaultdict(list)
        for v in items:
            grouped[v["repo"]].append(v)
        frame=first.aggregate_b(items)
        for repo in sorted(by_repository):
            projects.append(dict(arm=arm,repo=repo,**first.aggregate_b(grouped.get(repo,[]))))
        sizes=sorted(map(len,grouped.values()),reverse=True)
        frame.update(projects=len(grouped),scanned=len(by_repository),
                     largest=max(sizes,default=0),top5=sum(sizes[:5]),
                     largest_pct=pct(max(sizes,default=0),len(items)),top5_pct=pct(sum(sizes[:5]),len(items)),
                     unique_compact=len({x["fixture"] for x in items}),
                     **{k:sum(r["factor"]==k for r in items) for k in ("spaces","escape","both","neither")})
        for key in ("byte_diff","decoded_diff","space_diff","escape_diff"):
            frame["project_"+key+"_pct"]=percent(average(
                F(sum(x[key] for x in v),len(v)) for v in grouped.values()))
        for key in ("legacy","compact","space","escape"):
            avg=average(F(sum(x[key+"_bytes"] for x in v),len(v)) for v in grouped.values())
            frame["project_"+key+"_mean"]=float(avg) if avg is not None else None
        summary[arm]=frame
    return summary,rows,projects
