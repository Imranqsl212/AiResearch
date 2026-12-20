"""Offline deterministic audit and paper tables from the immutable inputs and sealed receipts."""
from __future__ import annotations

import argparse
from collections import Counter,defaultdict
import csv
from fractions import Fraction as F
import gzip
import io
import json
from statistics import mean, median

from . import design as D, endpoints as E, extension, replication as R, impact, decomposition as extra
from .paired_check import check_scores
from .attainable import decomposition
from .execute import validated_calls, read_std
from .guard import check
from .ledger import audit
from .kaggle import audit as linux
from .transitions import paired
from .lock import verify
from .transport import file_hash
from .upstream import run as upstream

OUTPUT = D.HERE/"results"
HISTORICAL = ("pickrelease_t","pickrelease_m")


def rounded(v):
    if isinstance(v,dict):
        return {str(k):rounded(z) for k,z in v.items()}
    if isinstance(v,(list,tuple)):
        return [rounded(z) for z in v]
    if isinstance(v,F):
        return round(float(v),10)
    return v


def csv_content(rows):
    keys = list(dict.fromkeys(k for row in rows for k in row))
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf,fieldnames=keys,lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k:int(v) if type(v) is bool else rounded(v) for k,v in r.items()})
    return buf.getvalue().encode()


def js(obj):
    return (json.dumps(rounded(obj),ensure_ascii=False,indent=2,allow_nan=False,sort_keys=True)+"\n").encode()


def callers(table,label,tables):
    stats,checks = impact.fidelity(table)
    base,directions,items = impact.policy(table)
    grid = extra.selection_grid(impact.panels(table))
    entry, = [row for row in grid if row["panel"]=="selected" and row["rate"]==F(9,10)]
    check(all(entry[k]==base[k] for k in ("fixed","informed","gain")),"policy decomposition")
    for file,rows in (("directions",directions),("individual",items),("consistency",checks)):
        tables["caller_"+file].extend(dict(panel=label,**r) for r in rows)
    for row in grid:
        fields = dict(row)
        selection = fields.pop("panel")
        tables["caller_sensitivity"].append(dict(panel=label,calibration_panel=selection,**fields))
    return dict(trace=stats,policies=base)


def bridge(data,label,panels,tables,received=None):
    out = {}
    for test,table in panels.items():
        estimates = impact.bridge(data,table,received)
        decomposition,rows = extra.r_summary(data,impact.panels(table))
        if len(rows)==14:
            check(mean(r["loss"] for r in rows)==estimates["penalized"]["model"],"rate decomposition")
        tables["bridge"].extend(dict(profile=label,panel=test,**r) for r in rows)
        out[test] = dict(**estimates,identity=decomposition)
    return out


def recount(profile,raw,summary):
    questions = [(x.meta["case"],x.message) for x in D.releases()]
    parameters = {k:v["parameter"] for k,v in D.projects().items()}
    return check_scores(questions,raw,parameters,profile,summary)


def historical(tabs,panels):
    old = {}
    for name in HISTORICAL:
        model,data = R.anchor(name)
        scores,rows = R.summarize(data,{x.uid for x,k in data})
        from paper.astra_next.record import finished
        _,events = finished(D.PLAN.parents[1]/name)
        raw = {"R-"+row["prompt_sha256"][:24]:dict(reply=end["response"],finish=end["finish"])
               for row,end in events}
        tabs["paired_checks"].extend(recount(name,raw,scores))
        tabs["release"].extend(dict(profile=name,**r) for r in rows)
        values = bridge(data,name,panels,tabs)
        old[name] = dict(name=model,release=scores,bridge=values)
    return old


def local_receipts(source):
    """Response data indexed by planned id, separate from status and schedule."""
    outcomes = {}
    failed = {}
    profiles = {}
    timing = defaultdict(lambda:defaultdict(list))
    first = last = None
    sequence = {}
    for job,a,b in audit(source):
        first = first or a["utc"]
        last = b["utc"]
        f = job.family
        profiles[f] = a["profile"]
        sequence[job.key] = a["sequence"]
        if b["result"] is None:
            failed[job.key] = b["reason"]
        else:
            r = b["result"]
            outcomes[job.key] = r
            for key in ("ms","prompt_n","generated_n","vram_mib"):
                timing[f][key].append(r[key])
    check(len(outcomes)+len(failed)==len(sequence),"ledger volume")
    times = {f:{k:dict(n=len(l),min=min(l),median=median(l),max=max(l),total=sum(l))
                for k,l in val.items()} for f,val in timing.items()}
    meta = dict(first=first,last=last,launched=len(sequence),received=len(outcomes),profiles=profiles,
                errors=failed,statistics=times,sha256=file_hash(source))
    return outcomes,failed,meta


def assigned(results,failed,tables):
    groups = {f:defaultdict(list) for f in D.ABC}
    received = {f:defaultdict(set) for f in D.ABC}
    counts = defaultdict(Counter)
    for index,job in enumerate(D.schedule(),start=1):
        x,stage,f = job.item,job.stage,job.family
        res = results.get(job.key)
        k = E.reply(x,res)
        groups[f][stage].append((x,k))
        if res is not None:
            received[f][stage].add(x.uid)
        label = ("valid" if k is not None else "invalid" if res is not None
                 else failed.get(job.key,"unstarted"))
        counts[f,stage][label]+=1
        target,hit = E.classify(x,k)
        tables["decisions"].append(dict(sequence=index,stage=stage,part=job.part,family=f,
                   uid=x.uid,panel=x.panel,project=x.name,arm=x.arm,status=label,choice=k,target=target,
                   correct=hit,finish=res["finish"] if res else None))
    covered = []
    for stage,size in zip(D.STAGES,D.PER_PROFILE,strict=True):
        for f in D.ABC:
            c = counts[f,stage]
            check(sum(c.values())==size,"lost assignments")
            covered.append(dict(family=f,stage=stage,planned=size,valid=c["valid"],invalid=c["invalid"],
                                interrupted=c["interrupted"],resource=c["resource"],transport=c["transport"],
                                unstarted=c["unstarted"]))
    tables["coverage"] = covered
    return groups,received


def model(f,stages,received,tests,panels,tables):
    scores,rows = R.summarize(stages["release"],received["release"])
    tables["release"].extend(dict(profile=f,**r) for r in rows)
    result = dict(release=scores,stability=R.repeat_summary(stages,received))
    result["bridge"] = bridge(stages["release"],f,panels,tables,received["release"])
    for name,parts in (("first",("transfer1",)),("full",("transfer1","transfer2"))):
        coverage = set.union(*(received[s] for s in parts))
        subset = [i for s in parts for i in stages[s]]
        summary,rows = extension.transfer(subset,coverage,tests)
        if name=="full":
            summary["changes"],pairs = paired(subset,tests,summary)
            tables["transitions"].extend(dict(family=f,**r) for r in pairs)
        result["transfer_"+name] = summary
        tables["modules"].extend(dict(family=f,analysis=name,**r) for r in rows)
    parts = ("routing","other","diagnostic")
    data = [i for s in parts for i in stages[s]]
    covered = set.union(*(received[s] for s in parts))
    result["routing"] = {}
    for label,table in panels.items():
        b,rows = extension.routing(data,covered,impact.panels(table))
        result["routing"][label] = b
        tables["deployment"].extend(dict(family=f,panel=label,**r) for r in rows)
    return result


def local_summary(outcomes,tables):
    local,failed,meta = local_receipts(D.HERE/"records/checkpoint_127.jsonl.gz")
    check(meta["launched"]==meta["received"]==127 and not failed,"local prefix changed")
    lookup = {}
    for job in D.schedule():
        if job.key in local:
            check(job.stage=="release" and job.family=="s","unexpected CPU overlap")
            lookup[job.key] = job.item
    check(set(lookup)==set(local),"unmapped Mac launch")
    for key,x in lookup.items():
        a = E.reply(x,local[key])
        b = E.reply(x,outcomes.get(key))
        tables["platform_overlap"].append(dict(key=key,case=x.meta["case"],arm=x.arm,
             label_flip=x.meta["flip"],target=D.release_target(x.meta),cpu=a,gpu=b,
             gpu_received=key in outcomes,both_valid=a is not None and b is not None,
             exact_match=a is not None and a==b))
    cpu = {}
    for f in D.ABC:
        prefix = "release."+f+"."
        raw = {k[len(prefix):]:r for k,r in local.items() if k.startswith(prefix)}
        scores,_ = R.summarize([(x,E.reply(x,raw.get(x.uid))) for x in D.releases()],set(raw))
        recount(f,raw,scores)
        cpu[f]=scores
    matched = tables["platform_overlap"]
    counts = {k:sum(r[k] for r in matched) for k in ("gpu_received","both_valid","exact_match")}
    health = json.loads((D.HERE/"records/mac_health.json").read_bytes())
    check(health["checked"]==health["launches"]==127 and not health["flags"],"Mac monitoring")
    return dict(design="Mac-only CPU prefix",ledger=meta,health=health,overlap=counts,release=cpu,
                primary=R.conclusion(cpu.values()))


def build(source=linux.ARCHIVE):
    seal = verify()
    tabs = defaultdict(list)
    fresh,calls = validated_calls()
    std = read_std()
    tabs["fresh_calls"] = calls
    panels = {"archive":impact.earlier(),"fresh":calls}
    caller_data = {k:callers(t,k,tabs) for k,t in panels.items()}
    anchor = historical(tabs,panels)
    outcomes,failed,meta = linux.receipts(source)
    local = local_summary(outcomes,tabs)
    for k in ("manifest","layers","template","tokenizer","version","quant"):
        check(local["ledger"]["profiles"]["s"][k]==meta["profiles"]["s"][k],
              "SmolLM2 cross-platform mismatch in "+k)
    groups,received = assigned(outcomes,failed,tabs)
    profiles = {f:model(f,groups[f],received[f],std,panels,tabs) for f in D.ABC}
    for f,profile in profiles.items():
        prefix = "release."+f+"."
        raw = {k.removeprefix(prefix):r for k,r in outcomes.items() if k.startswith(prefix)}
        tabs["paired_checks"].extend(recount(f,raw,profile["release"]))
    for name,profile in {**anchor,**profiles}.items():
        profile["release"]["patterns"] = {
            task:dict(Counter(row["pattern"] for row in tabs["paired_checks"]
                              if row["profile"]==name and row["contrast"]==task))
            for task in ("orders","inference")}
    overall = R.conclusion([r["release"] for r in profiles.values()])
    summary = dict(lock=seal,ledger=meta,local=local,fresh=fresh,callers=caller_data,anchors=anchor,
                   profiles=profiles,primary=overall,stdlib=dict(operations=len(std),inputs=96,calls=192,
                   sensitive=sum(a!=b for pairs in std.values() for a,b in pairs)),
                   planned=sum(D.PER_PROFILE)*len(D.ABC))
    if upstream.SAVED.exists():
        summary["upstream"],tabs["source_values"],tabs["source_calls"] = upstream.read()
    summary["attainable"] = decomposition(panels,tabs,summary.get("upstream"))
    data = {"summary.json":js(summary)}
    for name,rows in tabs.items():
        raw = csv_content(rows)
        if name=="decisions":
            data[name+".csv.gz"] = gz_bytes(raw)
        else:
            data[name+".csv"] = raw
    return data,summary


def gz_bytes(raw):
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf,mode="wb",filename="",mtime=0,compresslevel=6) as handle:
        handle.write(raw)
    return buf.getvalue()


def persist(output,data,write):
    if write:
        output.mkdir(exist_ok=True,parents=True)
    for name,raw in sorted(data.items()):
        path = output/name
        if write:
            path.write_bytes(raw)
        stored = path.read_bytes()
        if name.endswith(".gz"):
            check(gzip.decompress(stored)==gzip.decompress(raw),"content changed "+name)
        else:
            check(stored==raw,"content changed "+name)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true",help="rebuild tables from the sealed new study")
    args = p.parse_args()
    data,s = build()
    persist(OUTPUT,data,args.write)
    print("Matched",len(data),"files.")
    print(s["primary"],s["ledger"]["received"],"of",s["planned"],"replies")
    print("Caller panel",s["fresh"]["received"],"calls. Transfer",s["stdlib"])


if __name__=="__main__":
    main()
