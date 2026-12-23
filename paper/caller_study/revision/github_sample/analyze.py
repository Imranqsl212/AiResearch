"""Offline reconstruction from the locked roster, per-project facts and choices."""
from __future__ import annotations
import argparse
from collections import Counter,defaultdict
from fractions import Fraction as F
import csv
import json
from pathlib import Path
import sys
import tempfile

from . import acquire, choices, extract, layout as ab, compatible as sp, transport_scores as cd
from .maccontrol import ready


FRAMES="RET"
SUMMARY_KEYS=("files","source_bytes","files_oversize","parse_failures","A_candidates","A_excluded",
              "A_occurrences","B_candidates","B_excluded","B_occurrences","wildcard_files",
              "resolved","literal_calls","json_resolved","json_unusable","json_settings",
              "C_occurrences","D_occurrences")
SITE_FIELDS=("frame","repo","subset","panel","path","file_sha256","line","col","kind","key")
ISSUE_FIELDS=("frame","repo","subset","path","file_sha256","reason")


def table(out,name,records,fields=()):
    columns=list(dict.fromkeys([*fields,*(k for r in records for k in r)]))
    if not columns:
        raise ValueError("No table columns "+name)
    sp.write_csv(out/(name+".csv"),records,columns)


def locator(path):
    """A relative prefix makes leading punctuation in unusual paths unambiguous."""
    return "./"+path if path.startswith(("=","+","-","@","\t","\n","\r")) else path


def prefix(folder,roster):
    marker=folder/"cutoff.json"
    if not marker.exists():
        return roster
    meta=json.loads(marker.read_bytes())
    n=meta["recorded_prefix"]
    if (meta["roster_sha256"]!=extract.file_hash(folder/"roster.csv") or len(roster)!=meta["selected"]
            or not 0<n<len(roster) or roster[n-1]["repo_id"]!=meta["last_id"]
            or roster[n]["repo_id"]!=meta["next_id"]
            or any(sum(r["frame"]==k for r in roster[:n])!=meta["recorded_by_frame"][k] for k in FRAMES)):
        raise ValueError("cutoff mismatch")
    return roster[:n]


def records(folder,roster):
    allowed={r["repo_id"] for r in prefix(folder,sp.load_roster(folder/"roster.csv"))}
    for row in roster:
        if row["repo_id"] not in allowed:
            yield row,dict(status="not_attempted",started="",finished="",attempts=[])
            continue
        record=acquire.read_record(folder/"facts"/(row["repo_id"]+".json.gz"))
        if "adapter_sha256" in record and record["adapter_sha256"]!=extract.file_hash(acquire.HERE/"retry_once.py"):
            raise ValueError("Recovery adapter")
        if (row!=record["row"] or record["ref"]!="HEAD" or
                (record["status"]=="ok")!=("facts" in record)):
            raise ValueError("roster to snapshot join")
        yield row,record


def verify_source(s):
    roster=sp.load_roster(s/"roster.csv")
    lock=json.loads((s/"extraction.json").read_bytes())
    if (s/"operational.json").exists() and (json.loads((s/"operational.json").read_bytes())["sha256"]
            !=extract.file_hash(acquire.HERE/"pause_on_disk.py")):
        raise ValueError("Operational adapter")
    if (s/"transport.json").exists() and (json.loads((s/"transport.json").read_bytes())["sha256"]
            !=extract.file_hash(acquire.HERE/"resume.py")):
        raise ValueError("Transport adapter")
    if (lock["sha256"]["roster.csv"]!=extract.file_hash(s/"roster.csv") or
            lock["sha256"]["PROTOCOL.md"]!=sp.PLAN_ID or lock["projects"]!=len(roster)):
        raise ValueError("acquisition lock")
    for k,digest in lock["sha256"].items():
        if k!="roster.csv" and (k not in acquire.LOCKED or extract.file_hash(acquire.HERE/k)!=digest):
            raise ValueError("source digest "+k)
    with tempfile.TemporaryDirectory() as dest:
        sp.export(s/"pages",Path(dest))
        for name in ("roster","selection","search"):
            filename=name+".csv"
            if (Path(dest)/filename).read_bytes()!=(s/filename).read_bytes():
                raise ValueError("selection mismatch "+filename)
    if {p.name for p in (s/"facts").glob("*.json.gz")}!={r["repo_id"]+".json.gz" for r in prefix(s,roster)}:
        raise ValueError("incomplete selection")
    return roster


def inventory(folder,out,roster):
    """Check coverage and track all cross-repository copies before any scoring."""
    inventory=[]
    attrition=[]
    issues=[]
    attempts=[]
    commits={}
    contributors=defaultdict(set)
    with (out/"sites.csv").open("w",newline="",encoding="utf8") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(SITE_FIELDS)
        for row,entry in records(folder,roster):
            status=entry["status"]
            repo,frame=row["repo"],row["frame"]
            item=dict(frame=frame,repo=repo,repo_id=row["repo_id"],status=status,
                      at_byte_cap=int(status=="compressed_limit" or (status=="transient" and all(
                          e["http"]==200 and e["code"]==56 and e["bytes"]==acquire.LIMIT
                          for e in entry["attempts"]))),
                      duplicate_of=entry.get("duplicate_of",""),attempts=len(entry["attempts"]),
                      started=entry["started"],finished=entry["finished"],
                      last_bytes=entry["attempts"][-1]["bytes"] if entry["attempts"] else "",commit=entry.get("commit",""),
                      archive_sha256=entry.get("archive_sha256",""),
                      facts_sha256=entry.get("facts_sha256",""))
            inventory.append(item)
            for i,event in enumerate(entry["attempts"],1):
                attempts.append(dict(frame=frame,repo=repo,attempt=i,**event))
            if status=="duplicate_commit" and commits[item["commit"]]!=entry["duplicate_of"]:
                raise ValueError("unverified duplicate")
            if status!="ok":
                continue
            facts=entry["facts"]
            if (facts["commit"]!=item["commit"] or facts["commit"] in commits
                    or not sp.SHA.fullmatch(facts["commit"])):
                raise ValueError("invalid or duplicate commit")
            commits[facts["commit"]]=row["repo_id"]
            if len({f["path"] for f in facts["files"]})!=len(facts["files"]):
                raise ValueError("duplicate source path")
            for f in facts["files"]:
                if f["subset"]=="tests":
                    contributors[f["sha256"]].add(repo)
                for panel,line,col,kind,key in f["sites"]:
                    if panel in "AB" and f["subset"]!="tests":
                        raise ValueError("test paths")
                    writer.writerow([frame,repo,f["subset"],panel,locator(f["path"]),
                                     f["sha256"],line,col,kind,key])
            for path,digest,error in facts["issues"]:
                subset="tests" if ab.first.file_ok(path) else "other"
                issues.append(dict(frame=frame,repo=repo,subset=subset,path=locator(path),
                                   file_sha256=digest,reason=error))
            counts=Counter()
            for subset,summary in facts["coverage"].items():
                item[subset+"_omitted"]=int(summary["omitted"])
                if summary["omitted"]:
                    if subset!="other":
                        raise ValueError("test subset omitted")
                    continue
                item[subset+"_sha256"]=summary["sha256"]
                for k in SUMMARY_KEYS:
                    item[subset+"_"+k]=summary.get(k,0)
                    counts[k]+=summary.get(k,0)
                for k,num in summary.items():
                    if k.startswith("exclude_"):
                        counts[k]+=num
                        attrition.append(dict(frame=frame,repo=repo,subset=subset,reason=k,number=num))
            extract.verify_facts(dict(facts,coverage=counts))
            if counts["parse_failures"]!=len(facts["issues"]):
                raise ValueError("parse accounting")
            for panel in "ABC":
                item[panel+"_unique"]=len(facts[panel])
    table(out,"inventory",inventory)
    table(out,"attempts",attempts)
    table(out,"parse_failures",issues,ISSUE_FIELDS)
    table(out,"literal_exclusions",attrition,("frame","repo","subset","reason","number"))
    copies={d:sorted(names) for d,names in contributors.items() if len(names)>1}
    table(out,"shared_test_blobs",[dict(sha256=d,repo=repo) for d in sorted(copies)
                                  for repo in copies[d]],("sha256","repo"))
    return inventory,set(copies)


def derive_frames(folder,roster,results,copies,profiles):
    all_rows=defaultdict(list)
    summary={}
    prior=list(choices.rows(folder/"prior_a.csv"))
    if len(prior)!=20:
        raise ValueError("Expected the 20 original distinct within-project expectations")
    prior_keys={r["fixture"] for r in prior}
    prior_groups={r["payload"] for r in prior}
    def add(name,items,**keys):
        all_rows[name].extend(dict(frame=frame,**keys,**v) for v in items)
    for frame in FRAMES:
        selection=[r for r in roster if r["frame"]==frame]
        examined=[r for r in results if r["frame"]==frame]
        flow=dict(selected=len(selection),status=dict(Counter(r["status"] for r in examined)),
                  attempted=sum(r["status"]!="not_attempted" for r in examined),
                  at_byte_cap=sum(r["at_byte_cap"] for r in examined),
                  scans=sum(r["status"]=="ok" for r in examined),
                  owners=len({r["repo"].lower().split("/")[0] for r in examined if r["status"]=="ok"}))
        for subset in ("tests","other"):
            flow[subset]={k:sum(x.get(subset+"_"+k,0) for x in examined)
                          for k in (*SUMMARY_KEYS,"omitted")}
            flow[subset]["nonempty"]=sum(x.get(subset+"_files",0)>0 for x in examined)
        if not flow["attempted"]:
            summary[frame]=dict(flow=flow)
            continue
        a_projects=[]
        requests={}
        inputs=[]
        settings=[]
        unique=defaultdict(dict)
        overlap=Counter()
        linked_n=Counter()
        for r,event in records(folder,selection):
            if event["status"]!="ok":
                continue
            repo=r["repo"]
            data=event["facts"]
            blobs={}
            paths=defaultdict(list)
            counts=Counter()
            linked=Counter()
            for f in data["files"]:
                path=locator(f["path"])
                blobs[path]=f["sha256"]
                for panel,_,_,_,key in f["sites"]:
                    if panel=="A":
                        paths[path].append(key)
                    if panel=="B":
                        counts[key]+=1
                    if panel=="C":
                        value=data["C"][key]["diff"]
                        for sub in (f["subset"],"all"):
                            if unique[sub,data["C"][key]["api"]].setdefault(key,value)!=value:
                                raise ValueError("inconsistent cross-project input")
                for line,col,key,mode,method,origin,offset,request in f["links"]:
                    linked[key]+=1
                    same=(request is not None and data["B"][request]["payload"]==data["A"][key]["payload"])
                    linked_n.update(dict(linked=1,request=int(request is not None),same=int(same)))
                    add("A_links",[dict(repo=repo,path=path,line=line,col=col,fixture=key,mode=mode,
                        method=method,origin_line=origin,origin_col=offset,request=request,same=int(same))])
            for summary_a,scores in ab.project_a(repo,data["A"],paths,blobs,copies):
                a_projects.append(summary_a)
                add("A_fixtures",scores)
            all_keys=Counter(k for keys in paths.values() for k in keys)
            fresh=Counter({k:v for k,v in all_keys.items() if data["A"][k]["payload"] not in prior_groups})
            overlap.update(dict(exact=sum(k in prior_keys for k in all_keys),normalized=len(all_keys)-len(fresh)))
            for split,keys in (("linked",linked),("new_payload",fresh)):
                scores,stats=ab.grouped(data["A"],keys)
                a_projects.append(dict(repo=repo,split=split,**stats))
                add("A_fixtures",scores,repo=repo,split=split,eligible=stats["eligible"])
            requests[repo]={key:dict(occurrences=counts[key],**f) for key,f in data["B"].items()}
            inputs.extend(cd.inputs(repo,data))
            d_files=cd.setting_files(repo,data)
            for f in d_files:
                f["path"]=locator(f["path"])
            settings.extend(d_files)
        add("A_projects",a_projects)
        a,deletions,global_rule=ab.frame_a(frame,a_projects)
        unknown=sum(r["status"] not in ("ok","duplicate_commit") for r in examined)
        bounds=ab.attrition(a_projects,unknown)
        add("A_attrition",bounds)
        a["attrition"]=bounds[-1]
        a["overlap"]={k:overlap[k] for k in ("exact","normalized")}
        a["links"]={k:linked_n[k] for k in ("linked","request","same")}
        for split in ("linked","new_payload"):
            a["sensitivity"][split]=ab.summarize([r for r in a_projects if r["split"]==split])
        add("A_deletion",deletions)
        add("A_other_projects",global_rule)
        b,b_rows,b_projects=ab.frame_b(requests)
        add("B_projects",b_projects)
        add("B_fixtures",b_rows)
        add("C_projects",inputs)
        add("D_files",settings)
        c_all,d_all={},{}
        for subset in cd.SUBSETS:
            distinct={k:F(sum(values.values()),len(values)) for (s,k),values in unique.items()
                      if s==subset and values}
            c,operations,scores,drops,details=cd.compare(profiles,[r for r in inputs if r["subset"]==subset],distinct)
            for op in operations:
                values=unique[subset,op["api"]]
                op.update(unique=len(values),unique_sensitive=sum(values.values()),
                          unique_pct=ab.pct(sum(values.values()),len(values)))
            c.update(unique=sum(x["unique"] for x in operations),
                     unique_sensitive=sum(x["unique_sensitive"] for x in operations))
            c_all[subset]=c
            add("C_operations",operations,subset=subset)
            add("C_profiles",scores,subset=subset)
            add("C_deletion",drops,subset=subset)
            add("C_by_operation",details,subset=subset)
            d_all[subset]={}
            files=[r for r in settings if subset=="all" or r["subset"]==subset]
            for name in ("explicit","including_omitted"):
                d,projects,folds=cd.setting_scores(files,name!="explicit")
                d_all[subset][name]=d
                add("D_projects",projects,subset=subset,analysis=name)
                add("D_folds",folds,subset=subset,analysis=name)
        if flow["scans"]!=len(requests) or sum(r["n"] for r in inputs if r["subset"]=="all")!=sum(
                r.get("C_unique",0) for r in examined):
            raise ValueError("frame coverage")
        summary[frame]=dict(flow=flow,A=a,B=b,C=c_all,D=d_all)
    return summary,all_rows


def run(folder,out,live=False):
    if sys.version_info[:2]!=(3,11):
        raise RuntimeError("Use CPython 3.11")
    if live:
        ready(folder,"analysis")
    out.mkdir(parents=True,exist_ok=True)
    roster=verify_source(folder)
    profiles=choices.recover(folder/"choices")
    table(out,"C_decisions",[dict(profile=p,api=k,**measurements)
                   for p,c in profiles.items() for k,measurements in sorted(c.items())])
    if live:
        ready(folder,"inventory",6)
    all_records,shared=inventory(folder,out,roster)
    if live:
        ready(folder,"scores",6)
    frames,tables=derive_frames(folder,roster,all_records,shared,profiles)
    for name,rows in sorted(tables.items()):
        table(out,name,rows,("frame",))
    status=Counter(x["status"] for x in all_records)
    summary=dict(frames=frames,roster=len(roster),status=dict(status),
                 at_byte_cap=sum(x["at_byte_cap"] for x in all_records),
                 shared_test_blobs=len(shared),profiles=len(profiles),decisions=len(profiles)*960)
    (out/"summary.json").write_text(json.dumps(summary,sort_keys=True,indent=2,allow_nan=False)+"\n")
    from .report import guide
    (out/"FINDINGS.md").write_text(guide(out),encoding="utf8")
    print("Analysis finished",len(roster),dict(status),flush=True)
    return summary


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--live",action="store_true",help="enable macOS checks between stages")
    a=p.parse_args()
    run(a.folder,a.out,a.live)
