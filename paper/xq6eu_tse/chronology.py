"""Reconcile recorded clocks. These comparisons cannot date human access or establish a push time."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from pathlib import Path
import re
import subprocess
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))
from design import clients
from history import checked_archive, rows
from records import (ROOT,HERE,HEAD,LOCK,DEADLINE,REGISTERED,SRC,PANEL,Source,decode,instant,
                     pin,pretty,render,require,sha,tabulate,wire)

EXT = "paper/caller_study/revision/extension/PROTOCOL.md"
SAMPLE = "paper/caller_study/revision/github_sample/PROTOCOL.md"
NOTES = (("LOADER","15:15","Rnj equipment failure known. No panel results reported available."),
         ("CONSEQUENCES","15:41","Client and earlier readback results known. No local panel scoring reported."),
         ("REPEATS","16:22","Gemma and OLMo results known. Rnj main responses outstanding."),
         ("FORMATS","17:37","Main results known. Reasoning job startup observed."),
         ("FORMATS","18:03","Gemma and OLMo supplementary results known. Common comparison proposed."),
         ("KOMBU","18:12","Case study selected with previous results available."),
         ("SOURCE_CHECK","18:48","Some supplementary records known. Rnj retrieval reported pending."),
         ("HTTPX_PUBLIC","18:54","Previous HTTPX, repository and panel results known."),
         ("TOML_FIXTURES","19:49","Reader effect already seen when selecting the follow-up."))
MIRROR = {SRC+x:SRC+x for x in [*(s for s in LOCK if s!="panel.json"),
                               "publication.json","osf_answers.json"]}
MIRROR["paper/caller_study/output/Intent/"+PANEL] = PANEL


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT,timeout=20)


def revisions(data,s5,s9,check_git):
    evidence = decode((HERE/"evidence/revisions.json").read_bytes())
    e,g = (evidence["history"][k] for k in ("extension","github_sample"))
    start = evidence["local_first_addition"]
    head = evidence["baseline"]
    require(head["commit"]==HEAD and instant(DEADLINE)<instant(start["committed"])<=instant(head["committed"]),
            "git addition chronology")
    records = evidence["files"]
    specs = {**{k:HEAD for k in MIRROR},EXT:e["commit"],SAMPLE:g["commit"]}
    require(len(records)==len(specs) and {r["path"]:r["commit"] for r in records}==specs,
            "GitHub file frame")
    require(s9.read(EXT)==s5.read("S5/extension/PROTOCOL.md"),"S5 and S9 protocol copies")
    for r in records:
        path = r["path"]
        expected = data.raw(MIRROR[path]) if path in MIRROR else s9.read(path)
        pin(expected,r["sha256"],path)
        if check_git:
            require(git("show",r["commit"]+":"+path)==expected,"historical Git blob "+path)
            if path in MIRROR:
                added = git("log","-1","--diff-filter=A","--format=%H",HEAD,"--",path).decode().strip()
                require(added==start["commit"] and git("show",added+":"+path)==expected,"initial bytes "+path)
    for p,k in ((EXT,e),(SAMPLE,g)):
        require(k["paths"]==[p] and re.fullmatch("[a-f0-9]{40}",k["commit"]) and
                k["url"]=="https://github.com/Imranqsl212/AiResearch/commit/"+k["commit"],"GitHub metadata")
    if check_git:
        from datetime import datetime
        for k in (e,g,head,start):
            # Use an explicit offset captured by git, compare timestamps in UTC.
            gtime = datetime.fromisoformat(git("show","-s","--format=%cI",k["commit"]).decode().strip())
            require(gtime==instant(k.get("committed") or k["created_at"]),"git commit clock")
    return evidence


def inventory(seq,tag,utc):
    t = instant(utc)
    counts = Counter()
    for row in seq:
        a,b = map(instant,(row["started"],row["finished"]))
        require(a<=b,"invalid repository duration")
        if b<=t:
            counts["finished"]+=1
            if row["status"]=="ok":
                counts["ok"]+=1
        elif a<=t:
            counts["open"]+=1
        else:
            counts["future"]+=1
    require(counts["finished"]+counts["open"]+counts["future"]==len(seq),"coverage partition")
    return dict(event=tag,utc=utc,roster=len(seq),finished=counts["finished"],ok=counts["ok"],
                other_finished=counts["finished"]-counts["ok"],in_progress=counts["open"],
                future=counts["future"])


def short_time(s):
    return instant(s).isoformat().replace("+00:00","Z")


def timeline(data,s5,s9,check_git=False):
    events = []
    def mark(utc,study,label,source,kind,detail):
        events.append(dict(utc=short_time(utc),study=study,event=label,kind=kind,
                           detail=detail,source=source))
    ev = revisions(data,s5,s9,check_git)
    ext = ev["history"]["extension"]
    gh = ev["history"]["github_sample"]
    read = s5.read("S5/README.md").decode()
    require(ext["commit"] in read and sha(s5.read("S5/extension/PROTOCOL.md")) in read,"S5 protocol")
    times = [s.replace(" ","T")+"Z" for s in re.findall(r"\| (2026-12-22 \d\d:\d\d:\d\d) \|",read)]
    require(len(times)==3 and times==sorted(times) and ext["created_at"]==times[0],"S5 timing")
    for i,label in enumerate(("protocol_commit","collection_start","collection_end")):
        mark(times[i],"S5",label,"S5/README.md","Git commit" if i==0 else "local report",
             "Separate release formatting comparison.")
    if check_git:
        path = ROOT/".research-state/caller-extension/source"
        if path.exists():
            for label,expected in zip(("started","finished"),times[1:],strict=True):
                require((path/(label+".utc")).read_text().strip()==expected,"S5 collection log")
    inv = list(rows(s9,"results/inventory.csv"))
    t = decode(s9.read("results/timeline.json"))
    require(t["posted"]==gh["created_at"] and len(inv)==len({x["repo_id"] for x in inv})==700,
            "S9 posted or inventory")
    for label in ("local_plan","first_search_record","extraction_lock","first_attempt","posted",
                  "interim_stop","restart","last_attempt_finished"):
        mark(t[label],"S9",label,"S9/results/timeline.json","Git commit" if label=="posted" else "local report",
             "Separate repository frame.")
    pub = data.obj(SRC+"publication.json")
    form = data.obj(SRC+"osf_answers.json")["registration_responses"]
    api = decode((HERE/"evidence/registration.json").read_bytes())
    require(api["responses"]==len(form) and api["nonempty"]==sum(map(bool,form.values())) and
            pub["status_at_check"]=="Pending approval" and pub["revision_state"]=="approved"
            and pub["date_registered_osf"]+"Z"==api["registered"]==REGISTERED,"submission record")
    mark(REGISTERED,"XQ6EU","registered","evidence/registration.json","OSF",
         "Submitted research fields and five commitments.")
    mark(pub["checked_utc"],"XQ6EU","pending",SRC+"publication.json","local report",
         "Administrative approval pending at this check.")
    mark(pub["verified_public_utc"],"XQ6EU","verified_public",SRC+"publication.json","local report",
         "Public status observed by this time. Exact approval instant unknown.")
    collection = decode((HERE/"evidence/collection.json").read_bytes())
    for label,x in collection["local_times"].items():
        mark(x["modified"],"XQ6EU","modified_"+label,"evidence/collection.json","filesystem",
             "Mutable local mtime. "+("Hash committed to OSF." if label in LOCK else "No OSF hash for this file."))
    for rec in collection["notebooks"]:
        key = rec["id"]
        mark(rec["utc"],"XQ6EU","request_"+key,"evidence/collection.json","local marker",
             rec["status"]+". Schedule sizes "+str(sorted(rec["stages"].items()))+".")
        if rec["status"]=="accepted":
            file = "Inputs/Runs/"+key
            if file+"/local.json" in data.digests:
                mark(data.obj(file+"/local.json")["created"],"XQ6EU","notebook_"+key,file+"/local.json",
                     "local report","Creation timestamp of the retained input.")
            if file+"/submitted.json" in data.digests:
                mark(data.obj(file+"/submitted.json")["utc"],"XQ6EU","submitted_"+key,file+"/submitted.json",
                     "submission record","A job submission is distinct from the first study launch.")
    panel = clients(data)
    attempts = data.obj("Inputs/Executions/attempts.json")
    require(attempts==collection["attempts"],"previous failure record")
    for x in attempts:
        mark(x["utc"],"XQ6EU","client_attempt_"+x["pid"],"Inputs/Executions/attempts.json","local report",x["exception"])
    begin = min(min(instant(c.started) for c in panel.values()),min(instant(x["utc"]) for x in attempts))
    end = max(instant(c.ended) for c in panel.values())
    mark(end.isoformat(),"XQ6EU","execution_end","Inputs/Executions/*","client clock","Both execution orders completed.")
    with (HERE/"results/coverage.csv").open() as f:
        coverage = list(csv.DictReader(f))
    for r in coverage:
        for k in ("first","last"):
            detail = "Launch" if k=="first" else "Terminal"
            mark(r[k],"XQ6EU",r["mode"]+"_"+r["profile"]+"_"+k,"results/coverage.csv",
                 "worker clock",detail+" on this lane.")
    a = min(r["first"] for r in coverage if r["mode"]=="main")
    b = max(r["last"] for r in coverage if r["mode"]=="main")
    c = min(r["first"] for r in coverage if r["mode"]!="main")
    last = max(r["last"] for r in coverage)
    job = instant(data.obj("Inputs/Runs/c22m1/local.json")["created"])
    require(instant(REGISTERED)<instant(pub["checked_utc"])<begin<instant(pub["verified_public_utc"])
            <end<job<instant(a)<instant(b)<instant(c)<instant(last)<instant(DEADLINE),"order of clocks")
    for name,hm,note in NOTES:
        require(hm+" UTC" in data.raw(SRC+name+".md").decode(),"minute in archived note "+name)
        mark("2026-12-22T"+hm+":00Z","related note",name+"_"+hm,SRC+name+".md","self-report to minute",note)
    mark(DEADLINE,"XQ6EU","time_ceiling",SRC+"osf_answers.json 344-55","design","Other stopping rules also apply.")
    for field in ("local_first_addition","baseline"):
        g = ev[field]
        mark(g["committed"],"Git",field,"evidence/revisions.json","Git commit",g["commit"])
    cuts = [("S9 protocol commit",t["posted"]),("XQ6EU registration",REGISTERED),
            ("First main launch",a),("Last main terminal",b),("First supplementary launch",c),
            ("Last supplementary terminal",last)]
    counts = [inventory(inv,*x) for x in cuts]
    require(counts[0]["finished"]==373 and counts[-1]["finished"]==700 and counts[-1]["ok"]==523,"S9 cutoffs")
    ordered = sorted(events,key=lambda x:(instant(x["utc"]),x["event"]))
    require(len(set(x["event"] for x in ordered))==len(ordered),"event labels")
    return ordered,counts,dict(submitted=REGISTERED,api_nonempty=api["nonempty"],api_keys=len(form),
            string_answers=sum(isinstance(v,str) and bool(v) for v in form.values()),
            list_answers=sum(isinstance(v,list) and bool(v) for v in form.values()),
            legacy_text_count=pub["verified_text_fields"],fields_sha256=sha(wire(form)),first_attempt=short_time(begin.isoformat()),
            first_launch=a,last_terminal=b,first_extra=c,last_extra=last,files=len(ev["files"]),
            scheduled_deadline=DEADLINE,seconds_before_ceiling=(instant(DEADLINE)-instant(last)).total_seconds())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--git",action="store_true",help="also verify historical trees in the author checkout")
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    with Source() as data,checked_archive(5) as s5,checked_archive(9) as s9:
        events,counts,summary = timeline(data,s5,s9,args.git)
    for name,buf in (("timeline.csv",tabulate(events)),("parallel_work.csv",tabulate(counts)),
                     ("chronology.json",pretty(summary))):
        render(HERE/"results"/name,buf,args.write)
    print(len(events),"clock entries,",summary["files"],"historical file identities,",
          counts[1]["finished"],"S9 positions finished by XQ6EU registration")


if __name__=="__main__":
    main()
