"""Add the final conditional cube experiment to the verified 33-roster ledger."""
from argparse import ArgumentParser
import json

from .. import record
from ..disposition import audit as base
from ..disposition.schedule import disposition
from ..migration_usage import audit as earlier
from ..usage import reader
from ..usage.reader import parse,regular,require,utc,digest
from . import design
from .score import bounds

HERE=design.HERE
PINS=HERE/"rosters.sha256"
FINAL=HERE/"final.json"
ANCHOR="ed272b89d122b33f0688234d184008f82fe33cc1af4ddd79d26580ab0614af3f"
NAMES=("pivot_g","pivot_t")
PATHS={"pivots/rosters.sha256"}|{f"pivots/rosters/{k}/{f}" for k in NAMES
                               for f in ("freeze.json","plan.jsonl.gz")}


def roster():
    main=design.ROSTERS
    require(main.is_dir() and not main.is_symlink() and not main.parent.is_symlink() and
            {p.name for p in main.iterdir() if p.is_dir() or p.is_symlink()}==set(NAMES),"cube folders")
    heads={k:regular(main/k/"freeze.json").read_bytes() for k in NAMES}
    text="".join(digest(b)+"  "+k+"\n" for k,b in heads.items()).encode()
    require(digest(text)==ANCHOR and regular(PINS).read_bytes()==text,"cube pins")
    design.verify()
    waves={}
    for k,h in heads.items():
        p=k[-1]
        folder=main/k
        require(folder.is_dir() and not folder.is_symlink(),"cube symlink")
        header=parse(h)
        require(header["wave"]==k and (header["model"],header["manifest"])==reader.PROFILES[p],
                "wrong model")
        rows=[reader.assignment(row,header,p,i+1) for i,(row,_) in enumerate(
            reader.lines(regular(folder/"plan.jsonl.gz"),header["plan_sha256"]))]
        require(len(rows)==960 and all(r.setting==("answer",4096,32) for r in rows),"cube settings")
        waves[k]=reader.Wave(header,p,None,rows)
    return waves


def plans():
    w=roster()
    return dict(rosters=len(w),assignments=sum(len(v.rows) for v in w.values()),
                maximum_output_tokens=sum(v.header["maximum_output_tokens"] for v in w.values()),
                pins_sha256=ANCHOR)


def audit_totals(prev,journals,stamp):
    when=utc(stamp)
    require(utc(prev["as_of_utc"])<=when,"future migration ledger")
    control=prev["migrations"]
    ready=None
    if control["status"]=="complete":
        ready=max(utc(control["profiles"]["migrate_"+p]["last_record"]) for p in "gt")
    require(all(not j.sealed or len(j.received)==len(j.wave.rows) for j in journals.values()),'incomplete seal')
    freeze=max(utc(j.wave.header["frozen_utc"]) for j in journals.values())
    require(freeze<=when and all(a>=freeze for j in journals.values() for a,_ in j.intervals()),"prior freeze")
    blocks=[(name,i*design.N,(i+1)*design.N) for i,name in design.schedule()]
    study=disposition("pivots",blocks,journals,design.START_BEFORE,design.STOP,ready,when)
    profiles=prev["combined_by_profile"].copy()
    for journal in journals.values():
        p=journal.wave.profile
        profiles[p]=earlier._sum(profiles[p],journal.counts())
    total=earlier._sum(prev["combined"],study["totals"])
    require((total["assigned"],total["max_output_tokens"])==(37414,3734144) and
            {k:v["assigned"] for k,v in profiles.items()}==dict(q=4576,g=16454,t=16384),"cube budget")
    require(all(n==sum(v[k] for v in profiles.values()) for k,n in total.items()) and
            total["missing"]==total["unresolved"]+total["no_record"] and
            total["received"]+total["missing"]==total["assigned"],"total mismatch")
    return dict(as_of_utc=stamp,combined=total,combined_by_profile=profiles,pivots=study,
                sealed_rosters=prev["sealed_rosters"]+sum(j.sealed for j in journals.values()),
                prerequisite_utc=None if ready is None else ready.isoformat(timespec="microseconds"))


def interrupted(folder,journal):
    if journal.sealed:
        pairs=record.finished(folder)[1]
    else:
        _,rows=record.frozen(folder)
        events=journal.prefix.split(b"\n")
        pairs=[(r,parse(events[2*i+1]) if i<len(journal.received) else None) for i,r in enumerate(rows)]
    return bounds(pairs)


def gate(write=False):
    if write:
        require(not FINAL.exists() and not FINAL.is_symlink(),"ledger already present")
        stamp=record.utc()
    else:
        stamp=parse(regular(FINAL).read_bytes())["as_of_utc"]
    old=regular(earlier.FINAL).read_bytes()
    states,evidence=earlier._check()
    require(regular(earlier.FINAL).read_bytes()==old,"previous ledger drift")
    waves=roster()
    journals={}
    for name,wave in waves.items():
        folder=design.ROSTERS/name
        if base.sealed(folder):
            record.finished(folder)
            reader.archive(folder,wave)
        require({p.name for p in folder.iterdir() if p.name.endswith((".jsonl",".jsonl.gz"))}<=
                {"plan.jsonl.gz","events.jsonl","events.jsonl.gz"},"unknown journal")
        journals[name]=base.journal(folder,wave,HERE/(name+".jsonl"),write)
    final=audit_totals(parse(old),journals,stamp)
    final.update(prior_sha256=digest(old),pins_sha256=ANCHOR)
    status=final["pivots"]["status"]
    required=evidence|PATHS|{"pivots/final.json"}
    if status=="partial":
        final["perfect_16_bounds"]={k:interrupted(design.ROSTERS/k,j) for k,j in journals.items()}
    product=HERE/"results.json"
    if status=="complete":
        regular(product)
        required.add("pivots/results.json")
    else:
        require(not product.exists() and not product.is_symlink(),"unverified cube product")
    snapshots={}
    for name,j in journals.items():
        if j.sealed:
            required.update("pivots/rosters/"+name+"/"+s for s in ("events.jsonl.gz","seal.json"))
        elif j.prefix:
            snapshots[HERE/(name+".jsonl")]=j.prefix
            required.add("pivots/"+name+".jsonl")
    require(set(HERE.glob("*.jsonl*"))<=set(snapshots),"unknown cube snapshot")
    body=(json.dumps(final,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
    if write:
        for path,raw in snapshots.items():
            if not path.exists():
                record.create(path,raw)
            require(regular(path).read_bytes()==raw,"changed prefix")
        record.create(FINAL,body)
    require(regular(FINAL).read_bytes()==body,"pivot ledger drift")
    return dict(states,pivots=status),required


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group()
    mode.add_argument("--plans",action="store_true")
    mode.add_argument("--write",action="store_true")
    args=p.parse_args()
    print(record.dump(plans() if args.plans else gate(args.write)[0]))
