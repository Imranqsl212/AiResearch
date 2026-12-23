"""Check links between the original and later studies, without extraction.

Pass a folder containing one journal's ZIP files, or use --local for a
manuscript workspace output/Intent folder. Uses no submitted Python code or
model content. This is a consistency check, not proof of origin or timing.
"""
from __future__ import annotations
import argparse
from contextlib import ExitStack
import csv
from hashlib import sha256
from io import BytesIO,StringIO,TextIOWrapper
import json
from pathlib import Path
from zipfile import ZipFile

BASE="paper/caller_study/"


def require(x,why):
    if not x:
        raise ValueError(why)


def files(root,local=False,split=False):
    def locate(n):
        if not local:
            return root
        if split and n in (2,3,10,11,12):
            return root/"PLOS_ONE"/"Supporting"
        return {1:root.parent,2:root.parent/"Combined",3:root.parent/"Combined",
                4:root.parent/"Combined",5:root.parent/"Extended",
                6:root.parent/"Expanded"}.get(n,root)
    keys=[1,2,3,4,5,6,8,9]
    if split or (not local and any((root/f"S{n}_File.zip").exists() for n in (10,11,12))):
        keys.extend([10,11,12])
    return {n:locate(n)/f"S{n}_File.zip" for n in keys}


def checked_zip(stack,path):
    z=stack.enter_context(ZipFile(path))
    names=z.namelist()
    require(len(set(names))==len(names) and len(names)<4000,"duplicate or excessive archive entries")
    require(all(x.file_size<=40_000_000 for x in z.infolist()),"oversized archive member")
    return z


def fingerprint(z,name):
    h=sha256()
    with z.open(name) as f:
        while chunk:=f.read(131072):
            h.update(chunk)
    return h.hexdigest()


def tables(z,name):
    return list(csv.DictReader(StringIO(z.read(name).decode('utf8'))))


def original(z,stack):
    ledger={}
    for n in (2,3,10,11,12):
        if n not in z:
            continue
        for name in z[n].namelist():
            if name.startswith("followup-data/"):
                require(name not in ledger,"duplicate follow-up file")
                ledger[name]=z[n]
    totals=[0,0,0]
    streams=set()
    for x in tables(z[4],"coverage.csv"):
        a,b,c=[int(x[k]) for k in ("assigned","received","missing")]
        require(a==b+c and b==sum(int(x[k]) for k in ("valid","length","other_invalid")),
                "coverage accounting")
        totals=[y+v for y,v in zip(totals,(a,b,c))]
        if x['group']=="original":
            continue
        base="followup-data/"+x["group"]+"/"
        name=base+x["model"]+".jsonl.gz"
        require(name not in streams and name in ledger,"profile coverage")
        streams.add(name)
        require(fingerprint(ledger[name],name)==x["archive"],"compressed response hash")
        job=base+"outcome.json"
        details=json.loads(ledger[job].read(job))
        require(details["study"]==x["study"] and details["lanes"][x["model"]]["responses"]==b,
                "recorded group or response count")
    require(streams=={x for x in ledger if x.endswith(".jsonl.gz")},"unlisted response stream")
    require(totals==[544920,535505,9415],"response total")
    source=json.loads(z[5].read("S5/inputs/origins.json"))
    require(fingerprint(z[1],BASE+"results/summary.json")==source['S1_summary_sha256'] and
            fingerprint(z[4],"verified.json")==source['S4_verified_sha256'],"S5 input projection")
    for name in ("records/new_calls.jsonl.gz","records/source_calls.jsonl.gz",
                 "results/fresh_calls.csv","results/source_calls.csv"):
        require(fingerprint(z[1],BASE+name)==fingerprint(z[8],BASE+name),"S1 to S8 "+name)
    for name in ("coverage.csv","profiles.csv","row_order.csv","aid.csv"):
        require(fingerprint(z[4],name)==fingerprint(z[8],BASE+"output/Combined/Statistics/"+name),
                "S4 to S8 "+name)
    for name in ("patch.csv","sources.csv"):
        require(fingerprint(z[5],"S5/Statistics/case/"+name)==fingerprint(z[8],"Inputs/Starlette/"+name),
                "S5 to S8 "+name)
    w=checked_zip(stack,BytesIO(z[8].read("Inputs/witness-source.zip")))
    expect={"followup-data/prior-seven/"+p+ext for p in ("a7","c7")
            for ext in (".json",".jsonl.gz")}
    require(set(w.namelist())==expect,"example inputs")
    for name in expect:
        require(fingerprint(ledger[name],name)==fingerprint(w,name),"S3 to S8 "+name)
    print(len(streams),"compressed response streams matched S4. Received",totals[1],"unlaunched",totals[2])
    print("S5 input hashes and S8 copies of S1, S3, S4 and S5 data matched.")


def continuation(before,after):
    previous=json.loads(before.read("inputs/cutoff.json"))
    require(previous==json.loads(after.read("inputs/interim-373.json")),"interim checkpoint")
    roster="inputs/roster.csv"
    require(fingerprint(before,roster)==fingerprint(after,roster)==previous["roster_sha256"],"roster")
    rows=tables(after,roster)
    ids=[r['repo_id'] for r in rows]
    require(len(rows)==700 and len(set(ids))==700 and ids[372]==previous["last_id"] and
            ids[373]==previous["next_id"],"repository boundary")
    require(ids==[r["repo_id"] for r in tables(after,"results/inventory.csv")],"inventory order")
    for group,count in [("facts",373),("pages",128),("choices",17)]:
        prefix="inputs/"+group+"/"
        a={k for k in before.namelist() if k.startswith(prefix)}
        b={k for k in after.namelist() if k.startswith(prefix)}
        require(len(a)==count and a<=b,group+" coverage")
        if group=="facts":
            planned=[prefix+i+".json.gz" for i in ids]
            require(a==set(planned[:373]) and b==set(planned),"facts outside roster")
        else:
            require(a==b,group+" membership")
        for k in sorted(a):
            require(fingerprint(before,k)==fingerprint(after,k),"different "+k)
    print("S6 and S9 matched on the 700 positions, 373 earlier records, 128 pages and 17 choice files.")


def bodies(panel,repos):
    root="Statistics/PublicBodies/"
    data=json.loads(panel.read(root+"sources.json"))
    require(set(data["s9"])=={"sites.csv","inventory.csv","A_fixtures.csv","B_fixtures.csv"},
            "input indexes")
    for name,h in data["s9"].items():
        require(h==fingerprint(repos,"results/"+name),"input index "+name)
    roster=tables(repos,"results/inventory.csv")
    expected=tables(panel,root+"expected.csv")
    for key in ("A","B"):
        ref={(r["repo"],r["fixture"]):r for r in tables(repos,"results/"+key+"_fixtures.csv")
             if key=="B" or (r["split"]=="payload" and r["eligible"]=="True")}
        keys=set()
        for r in expected:
            if r["panel"]!=key:
                continue
            pos=int(r["rank"])
            require(0<pos<=len(roster) and r["uid"].startswith(f"{key}{pos:03d}-"),"wrong position")
            project=roster[pos-1]
            idx=project["repo"],r["uid"][5:]
            require(idx not in keys and idx in ref and project["frame"]==r["frame"],"wrong project")
            keys.add(idx)
            b=ref[idx]
            require(r["payload"]==b["payload"] and
                    all(r["earlier_"+x]==b[x] for x in (("L","C") if key=="A" else ("byte_diff",))),
                    "mismatched expectation")
        if key=="A":
            require(keys==set(ref) and len(keys)==504,"all eligible expectations")
        else:
            require(len(keys)==79,"same-file requests")
    ranks={r["repo"]:i for i,r in enumerate(roster,1)}
    units={r["uid"] for r in expected}
    positions=set()
    included=set()
    requests=set()
    for panel_id in ("A","B"):
        with repos.open("results/sites.csv") as stream, TextIOWrapper(stream, encoding="utf8",newline="") as raw:
            for site in csv.DictReader(raw):
                if site["panel"]!=panel_id:
                    continue
                rank=ranks[site["repo"]]
                uid=f"{panel_id}{rank:03d}-"+site["key"]
                path_hash=sha256(site["path"].encode()).hexdigest()
                loc=rank,path_hash,site["file_sha256"]
                if panel_id=="A" and uid in units:
                    positions.add((uid,*loc[1:]))
                    included.add(loc)
                elif panel_id=="B" and loc in included:
                    requests.add(uid)
    locs=tables(panel,root+"locations.csv")
    observed={(r["uid"],r["path_sha256"],r["file_sha256"]) for r in locs}
    require(positions==observed and len(positions)==len(locs)==584,"assertion file map")
    require(requests=={u for u in units if u.startswith("B")},"requests in the same files")
    print("Matched S8 measurements to four S9 tables, 584 locations, 504 expectations and 79 requests.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("--local",action="store_true")
    parser.add_argument("--split",action="store_true")
    args=parser.parse_args()
    with ExitStack() as stack:
        z={n:checked_zip(stack,p) for n,p in files(args.folder,args.local,args.split).items()}
        original(z,stack)
        continuation(z[6],z[9])
        bodies(z[8],z[9])

if __name__=='__main__':
    main()
