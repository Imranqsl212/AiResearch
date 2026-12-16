"""Receipt, budget and release checks shared by the last paired studies."""
from dataclasses import dataclass
import json
from pathlib import Path
from types import ModuleType

from .. import record
from ..migration_usage.audit import _sum
from ..usage import reader
from ..usage.reader import parse, regular, require, utc, digest
from . import audit as base
from .schedule import disposition


@dataclass(frozen=True)
class Series:
    design: ModuleType
    stem: str
    label: str
    anchor: str
    calls: int
    context: int
    previous: str
    prior_stem: str
    assigned_g: int
    assigned_t: int
    token_limit: int
    bound_name: str
    products: tuple[str,...]

    @property
    def folder(self):
        return self.design.HERE.name

    @property
    def names(self):
        return tuple(self.stem+"_"+p for p in "gt")

    @property
    def paths(self):
        return {self.folder+"/rosters.sha256"} | {
            f"{self.folder}/rosters/{k}/{f}" for k in self.names
            for f in ("freeze.json","plan.jsonl.gz")}

    def roster(self,pins):
        main = self.design.ROSTERS
        require(main.is_dir() and not main.is_symlink() and not main.parent.is_symlink() and
                {p.name for p in main.iterdir() if p.is_dir() or p.is_symlink()}==set(self.names),
                self.label+" folders")
        heads = {k:regular(main/k/"freeze.json").read_bytes() for k in self.names}
        text = "".join(digest(b)+"  "+k+"\n" for k,b in heads.items()).encode()
        require(digest(text)==self.anchor and regular(pins).read_bytes()==text,self.label+" pins")
        self.design.verify()
        waves = {}
        for k,h in heads.items():
            p = k[-1]
            folder = main/k
            require(folder.is_dir() and not folder.is_symlink(),self.label+" symlink")
            header = parse(h)
            require(header["wave"]==k and (header["model"],header["manifest"])==reader.PROFILES[p],
                    "wrong model")
            rows = [reader.assignment(row,header,p,i+1) for i,(row,_) in enumerate(
                reader.lines(regular(folder/"plan.jsonl.gz"),header["plan_sha256"]))]
            require(len(rows)==self.calls and all(
                    r.setting==("answer",self.context,32) for r in rows),self.label+" settings")
            waves[k] = reader.Wave(header,p,None,rows)
        return waves

    def plans(self,pins):
        w = self.roster(pins)
        return dict(rosters=len(w),assignments=sum(len(v.rows) for v in w.values()),
                    maximum_output_tokens=sum(v.header["maximum_output_tokens"] for v in w.values()),
                    pins_sha256=self.anchor)

    def audit_totals(self,prev,journals,stamp):
        when = utc(stamp)
        require(utc(prev["as_of_utc"])<=when,"future predecessor ledger")
        control = prev[self.previous]
        ready = None
        if control["status"]=="complete":
            ready = max(utc(control["profiles"][self.prior_stem+"_"+p]["last_record"]) for p in "gt")
        require(set(journals)==set(self.names),"wrong journal pair")
        require(all(not j.sealed or len(j.received)==len(j.wave.rows) for j in journals.values()),
                "incomplete seal")
        freeze = max(utc(j.wave.header["frozen_utc"]) for j in journals.values())
        require(freeze<=when and all(a>=freeze for j in journals.values() for a,_ in j.intervals()),
                "prior freeze")
        d = self.design
        blocks = [(name,i*d.N,(i+1)*d.N) for i,name in d.schedule()]
        study = disposition(self.folder,blocks,journals,d.START_BEFORE,d.STOP,ready,when)
        profiles = prev["combined_by_profile"].copy()
        for journal in journals.values():
            p = journal.wave.profile
            profiles[p] = _sum(profiles[p],journal.counts())
        total = _sum(prev["combined"],study["totals"])
        locked = dict(q=4576,g=self.assigned_g,t=self.assigned_t)
        require((total["assigned"],total["max_output_tokens"])==(sum(locked.values()),self.token_limit)
                and {k:v["assigned"] for k,v in profiles.items()}==locked,self.label+" budget")
        require(all(n==sum(v[k] for v in profiles.values()) for k,n in total.items()) and
                total["missing"]==total["unresolved"]+total["no_record"] and
                total["received"]+total["missing"]==total["assigned"],"total mismatch")
        out = dict(as_of_utc=stamp,combined=total,combined_by_profile=profiles,
                   sealed_rosters=prev["sealed_rosters"]+sum(j.sealed for j in journals.values()),
                   prerequisite_utc=None if ready is None else ready.isoformat(timespec="microseconds"))
        out[self.folder] = study
        return out

    def gate(self,pins,prior,verify_prior,bounds,write=False):
        here = self.design.HERE
        final = here/"final.json"
        if write:
            require(not final.exists() and not final.is_symlink(),"ledger already present")
            stamp = record.utc()
        else:
            stamp = parse(regular(final).read_bytes())["as_of_utc"]
        old = regular(prior).read_bytes()
        states,evidence = verify_prior()
        require(regular(prior).read_bytes()==old,"previous ledger drift")
        waves = self.roster(pins)
        journals = {}
        for name,wave in waves.items():
            folder = self.design.ROSTERS/name
            if base.sealed(folder):
                record.finished(folder)
                reader.archive(folder,wave)
            require({p.name for p in folder.iterdir() if p.name.endswith((".jsonl",".jsonl.gz"))}
                    <= {"plan.jsonl.gz","events.jsonl","events.jsonl.gz"},"unknown journal")
            journals[name] = base.journal(folder,wave,here/(name+".jsonl"),write)
        result = self.audit_totals(parse(old),journals,stamp)
        result.update(prior_sha256=digest(old),pins_sha256=self.anchor)
        status = result[self.folder]["status"]
        required = evidence | self.paths | {self.folder+"/final.json"}
        if status=="partial":
            result[self.bound_name] = {k:bounds(recover(self.design.ROSTERS/k,j)) for k,j in journals.items()}
        for rel in self.products:
            product = record.ROOT/rel
            if status=="complete":
                regular(product)
                required.add(rel)
            else:
                require(not product.exists() and not product.is_symlink(),"unverified product "+rel)
        snapshots = {}
        for name,j in journals.items():
            if j.sealed:
                required.update(f"{self.folder}/rosters/{name}/"+s for s in ("events.jsonl.gz","seal.json"))
            elif j.prefix:
                snapshots[here/(name+".jsonl")] = j.prefix
                required.add(self.folder+"/"+name+".jsonl")
        require(set(here.glob("*.jsonl*"))<=set(snapshots),"unknown recovery snapshot")
        body = (json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
        if write:
            for path,raw in snapshots.items():
                if not path.exists():
                    record.create(path,raw)
                require(regular(path).read_bytes()==raw,"changed prefix")
            record.create(final,body)
        require(regular(final).read_bytes()==body,self.label+" ledger drift")
        return {**states,self.folder:status},required


def recover(folder: Path, journal):
    if journal.sealed:
        return record.finished(folder)[1]
    _,rows = record.frozen(folder)
    events = journal.prefix.split(b"\n")
    return [(r,parse(events[2*i+1]) if i<len(journal.received) else None) for i,r in enumerate(rows)]
