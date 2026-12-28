"""Historical S9 assertion audit and S8 request projection. Read-only data.

No repository, model or package is fetched, imported, or executed. No project
from a prospective sample is touched. No S9 quantity contributes to XQ6EU.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as Q
import gzip
from itertools import combinations
from pathlib import Path
import re
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from applications import four_runs, link_public
from estimands import mean, percent
from history import checked_archive, rows
from records import HERE, Source, decode, members, pin, render, require, sha, tabulate
from selection import s9_bytes

OUT = HERE/"results"
HEX = re.compile("[a-f0-9]{64}")
FRAMES = ("R","E","T","E_early","E_late","all")
ENCODERS = ("C","L")
SCOPES = ("full","unshared")


def belongs(slot,frame,level):
    return level in (frame,"all") or (frame=="E" and level==("E_early" if slot<=373 else "E_late"))


def uid(slot,digest,kind="A"):
    require(1<=slot<=700 and HEX.fullmatch(digest) and kind in ("A","B"),"rank or digest")
    return f"{kind}{slot:03}-{digest}"


def public_path(path):
    # A leading field with punctuation received a protective prefix in S9.
    return sha((("./" if path[0] in "=+-@\t\n\r" else "")+path).encode())


@dataclass(frozen=True)
class Site:
    slot: int
    frame: str
    path: str
    blob: str
    line: int
    column: int
    kind: str
    target: str
    canonical: str
    legacy: int  # one indicates a mismatch
    compact: int
    mode: str = ""
    method: str = ""
    origin_line: int | None = None
    origin_column: int | None = None
    request: str | None = None
    normalized_request: str | None = None

    @property
    def name(self):
        return uid(self.slot,self.target)


def sites_for(slot,frame,data):
    for f in data["files"]:
        links = {}
        for line,col,digest,mode,method,origin,offset,key in f["links"]:
            identity = (line,col,digest)
            require(identity not in links and mode in ("inline","assigned") and
                    method in ("get","post","put","delete","request","options","head","patch"),
                    "ambiguous occurrence")
            if key is not None:
                # The B location is the keyword value. A multiline call may
                # place it after the line on which the method starts.
                offsets = [(i,j) for panel,i,j,op,value in f["sites"]
                           if panel=="B" and op==method and value==key]
                require(key in data["B"] and any((origin,offset)<pos and
                        (mode=="inline" or pos<(line,col)) for pos in offsets),
                        "no recorded literal at linked method")
            links[identity] = dict(mode=mode,method=method,origin_line=origin,origin_column=offset,
                                   request=key,normalized_request=data["B"][key]["payload"] if key else None)
        for panel,line,col,kind,digest in f["sites"]:
            if panel!="A":
                continue
            require(f["subset"]=="tests" and digest in data["A"],"A occurrence")
            a = data["A"][digest]
            require(HEX.fullmatch(f["sha256"]) and HEX.fullmatch(a["payload"]) and
                    {a["C"],a["L"]}<={0,1},"layout facts")
            yield Site(slot,frame,public_path(f["path"]),f["sha256"],line,col,kind,digest,
                       a["payload"],a["L"],a["C"],**links.pop((line,col,digest),{}))
        require(not links,"link without an expectation")


def load_sites(z):
    members(z,"SHA256SUMS")
    roster = list(rows(z,"inputs/roster.csv"))
    require(len(roster)==len({r["repo_id"] for r in roster})==700,"source roster")
    sources = defaultdict(set)
    sites = []
    scanned = {}
    for slot,r in enumerate(roster,1):
        path = "inputs/facts/"+r["repo_id"]+".json.gz"
        snapshot = decode(gzip.decompress(z.read(path)))
        require(snapshot["row"]==r and (snapshot["status"]=="ok")==("facts" in snapshot),
                "snapshot binding")
        if "facts" not in snapshot:
            continue
        data = snapshot["facts"]
        pin(s9_bytes(data),snapshot["facts_sha256"],"S9 facts")
        require(snapshot["commit"]==data["commit"],"revision")
        scanned[slot] = r["frame"]
        for f in data["files"]:
            if f["subset"]=="tests":
                sources[f["sha256"]].add(slot)
        observations = list(sites_for(slot,r["frame"],data))
        require({s.target for s in observations}==set(data["A"]),"target inventory")
        sites.extend(observations)
    require(len(scanned)==523 and
            len({(s.slot,s.path,s.line,s.column,s.target) for s in sites})==len(sites),
            "duplicate or missing site")
    return sites, {k for k,v in sources.items() if len(v)>1}, scanned


def eligible(sites):
    groups = defaultdict(set)
    for s in sites:
        groups[s.slot].add(s.canonical)
    return {slot for slot,v in groups.items() if len(v)>=2}


def make_ledger(sites,shared,index,locations,runs):
    full = eligible(sites)
    kept = eligible([s for s in sites if s.blob not in shared])
    require(kept<=full and {s.name for s in sites if s.slot in full}==
            {u for u in index if u.startswith("A")},"reconstructed membership")
    require({(s.name,s.path,s.blob) for s in sites if s.slot in full}==locations,
            "reconstructed location mapping")
    for s in sorted(sites,key=lambda a:(a.slot,a.path,a.line,a.column,a.target)):
        included = s.slot in full
        a = index.get(s.name)
        b = uid(s.slot,s.request,"B") if s.request else None
        older = newer = changed = read = None
        if included:
            require(a["payload"]==s.canonical and a["frame"]==s.frame and
                    (int(a["earlier_C"]),int(a["earlier_L"]))==(s.compact,s.legacy),
                    "mismatched reconstructed target")
        if b and included:
            require(b in index and index[b]["payload"]==s.normalized_request and
                    index[b]["input_sha256"]==s.request, "missing request receipt")
            x,y = (runs[v,b] for v in ("0.27.2","0.28.0"))
            require(x[1]==index[b]["legacy_sha256"] and y[1]==s.request and
                    x[2]==y[2]==s.request, "linked bytes or decoded echo")
            older,newer = int(x[1]==s.target),int(y[1]==s.target)
            changed,read = int(x[1]!=y[1]),int(x[2]!=y[2])
        same = int(s.normalized_request==s.canonical) if b else None
        ordered = int(s.request==a["input_sha256"]) if b and included else None
        require(not ordered or same,"compact agreement requires canonical agreement")
        yield dict(slot=s.slot,frame=s.frame,uid=s.name,path_sha256=s.path,file_sha256=s.blob,
                   line=s.line,column=s.column,kind=s.kind,payload=s.canonical,
                   mode=s.mode,method=s.method,origin_line=s.origin_line,origin_column=s.origin_column,
                   literal=b,linked=int(bool(s.mode)),request=int(bool(b)),same_sorted=same,
                   same_compact=ordered,older_matches=older,newer_matches=newer,
                   body_changed=changed,read_changed=read,shared=int(s.blob in shared),
                   full=int(included),unshared=int(s.slot in kept and s.blob not in shared))


def funnels(ledger,scanned):
    for frame in FRAMES:
        base = [r for r in ledger if belongs(r["slot"],r["frame"],frame)]
        for scope in ("scanned",*SCOPES):
            use = [r for r in base if scope=="scanned" or r[scope]]
            n = (sum(belongs(s,f,frame) for s,f in scanned.items())
                 if scope=="scanned" else len({r["slot"] for r in use}))
            for stage,field in (("all",""),("linked","linked"),("literal","request"),
                                ("same_sorted","same_sorted"),("order_observed","same_compact"),
                                ("same_compact","same_compact"),("older_matches","older_matches"),
                                ("newer_matches","newer_matches")):
                chosen = [r for r in use if not field or
                          (r[field] is not None if stage=="order_observed" else r[field])]
                yield dict(frame=frame,scope=scope,stage=stage,base_repos=n,base_sites=len(use),
                           base_strings=len({r["uid"] for r in use}),sites=len(chosen),
                           strings=len({r["uid"] for r in chosen}),
                           paths=len({(r["slot"],r["path_sha256"]) for r in chosen}),
                           files=len({r["file_sha256"] for r in chosen}),
                           repositories=len({r["slot"] for r in chosen}),
                           literal_inputs=len({r["literal"] for r in chosen if r["literal"]}),
                           distinct_arguments=len({r["literal"][5:] for r in chosen if r["literal"]}),
                           distinct_targets=len({r["uid"][5:] for r in chosen}))


@dataclass(frozen=True)
class Expected:
    name: str
    sorted_key: str
    ordered_key: str
    legacy: str
    paths: frozenset

    def error(self,encoder):
        require(encoder in ENCODERS,"encoder")
        return int(self.name[5:] != (self.legacy if encoder=="L" else self.ordered_key))


def candidates(index,runs,project):
    paths = defaultdict(set)
    for r in project:
        paths[r["uid"]].add(r["path_sha256"])
    entries = []
    for name in sorted(paths):
        saved = index[name]
        x,y = (runs[v,name] for v in ("0.27.2","0.28.0"))
        require(saved["legacy_sha256"]==x[1] and x[2]==y[2]==y[1]==saved["input_sha256"],
                "reconstructed encoder receipts")
        obj = Expected(name,saved["payload"],y[1],x[1],frozenset(paths[name]))
        require(all(obj.error(k)==int(saved["earlier_"+k]) for k in ENCODERS), "prediction labels")
        entries.append(obj)
    return entries


def errors(entries):
    return tuple(sum(obj.error(k) for obj in entries) for k in ENCODERS)


def cost_by_key(entries,key):
    groups = defaultdict(list)
    for e in entries:
        groups[getattr(e,key)].append(e)
    total = arbitrary = opposing = collisions = 0
    for group in groups.values():
        choices = errors(group)
        forced = sum(e.error("C")*e.error("L") for e in group)
        total += min(choices)
        opposing += int(min(choices)>forced)
        arbitrary += len(group)-1
        collisions += int(len(group)>1)
        if key=="ordered_key":
            require(len({(e.legacy,e.sorted_key) for e in group})==1,"encoding not deterministic")
    return len(groups),total,arbitrary,opposing,collisions


def options(e):
    return {k for k in ENCODERS if not e.error(k)}


def project_counts(entries):
    require(len({e.name for e in entries})==len(entries),"duplicate project target")
    profile = Counter(tuple(sorted(options(e))) for e in entries)
    older = profile[("L",)]
    newer = profile[("C",)]
    neither,both = profile[()], profile[("C","L")]
    c,l = errors(entries)
    single = min(c,l)
    require(len(entries)==older+newer+neither+both and c==older+neither and l==newer+neither,
            "exclusive and forced errors")
    g,sorted_two,sorted_any,sorted_opposing,sorted_repeat = cost_by_key(entries,"sorted_key")
    u,ordered_two,ordered_any,ordered_opposing,ordered_repeat = cost_by_key(entries,"ordered_key")
    require(g>=2 and neither<=ordered_two<=sorted_two<=single and ordered_any<=ordered_two,
            "two-candidate floors")
    adaptive = 0
    for v in entries:
        train = [r for r in entries if r.sorted_key!=v.sorted_key]
        loss_c,loss_l = errors(train)
        adaptive += v.error("C" if loss_c<=loss_l else "L")
    # The whole-project minimizer wins any group on which dropping that
    # group changes the chosen encoder. This is a hindsight comparison.
    require(adaptive>=single,"violated grouped comparison")
    conflicts = [(a,b) for a,b in combinations(entries,2) if
                 {tuple(sorted(options(a))),tuple(sorted(options(b)))}=={("L",),("C",)}]
    return dict(strings=len(entries),groups_sorted=g,groups_ordered=u,older_only=older,
                newer_only=newer,both=both,neither=neither,compact=c,legacy=l,adaptive=adaptive,
                one=single,sorted_two=sorted_two,ordered_two=ordered_two,per_string=neither,
                sorted_any=sorted_any,ordered_any=ordered_any,sorted_repeat=sorted_repeat,
                ordered_repeat=ordered_repeat,sorted_opposing=sorted_opposing,
                ordered_opposing=ordered_opposing,opposing=int(bool(conflicts)),
                same_path=int(any(a.paths & b.paths for a,b in conflicts)),
                across_groups=single-sorted_two,inside_groups=sorted_two-neither,
                order_gain=sorted_two-ordered_two,adaptive_excess=adaptive-sorted_two,
                refit_gap=adaptive-single)


def repeats(items):
    for a,b in combinations(items,2):
        if a.sorted_key!=b.sorted_key:
            continue
        yield dict(uid_a=a.name,uid_b=b.name,same_compact=int(a.ordered_key==b.ordered_key),
                   same_path=int(bool(a.paths&b.paths)),label_a="".join(sorted(options(a))) or "neither",
                   label_b="".join(sorted(options(b))) or "neither",
                   opposed=int(bool(options(a) and options(b) and not options(a)&options(b))))


def aggregate(projects):
    for frame in FRAMES:
        for scope in SCOPES:
            use = [r for r in projects if r["scope"]==scope and belongs(r["slot"],r["frame"],frame)]
            first = projects[0]
            counts = {key:sum(r[key] for r in use) for key in first if key not in ("frame","scope","slot")}
            rates = {}
            for field in ("compact","legacy","adaptive","one","sorted_two","ordered_two",
                          "per_string","sorted_any","ordered_any","across_groups","inside_groups",
                          "order_gain","adaptive_excess","refit_gap"):
                v = mean(Q(x[field],x["strings"]) for x in use) if use else None
                rates[field+"_avg"] = v
                rates[field+"_pct"] = percent(v)
            def count(field):
                return sum(r[field]>0 for r in use)
            yield dict(frame=frame,scope=scope,repositories=len(use),
                       without_exact_match=count("neither"),multitarget_projects=count("ordered_repeat"),
                       ordered_opposing_projects=count("ordered_opposing"),
                       no_single_encoder=count("one"),refit_worse=count("refit_gap"),**counts,**rates)


def audit(s8,z):
    sites,shared,scanned = load_sites(z)
    index,locations,_ = link_public(s8,z)
    runs = four_runs(s8,index)
    ledger = list(make_ledger(sites,shared,index,locations,runs))
    results,conflicts = [],[]
    for scope in SCOPES:
        by_repo = defaultdict(list)
        for item in ledger:
            if item[scope]:
                by_repo[item["slot"]].append(item)
        for slot,raw in sorted(by_repo.items()):
            items = candidates(index,runs,raw)
            key = dict(scope=scope,frame=scanned[slot],slot=slot)
            results.append(dict(**key,**project_counts(items)))
            for pair in repeats(items):
                conflicts.append(dict(**key,**pair))
    # Reconcile both matched rosters to the old scores, without looking
    # there first for eligibility or any of the encoder results.
    inv = {r["repo"]:k for k,r in enumerate(rows(z,"inputs/roster.csv"),1)}
    old = defaultdict(Counter)
    links = decode(z.read("results/summary.json"))["frames"]
    for frame in "RET":
        subset = [r for r in ledger if r["frame"]==frame]
        for attr,k in (("linked","linked"),("request","request"),("same","same_sorted")):
            require(sum(r[k] or 0 for r in subset)==links[frame]["A"]["links"][attr],"link reconciliation")
    for r in rows(z,"results/A_fixtures.csv"):
        if r["split"] not in ("payload","noncopied") or r["eligible"]!="True":
            continue
        key = ("full" if r["split"]=="payload" else "unshared",inv[r["repo"]])
        old[key].update(dict(strings=1,legacy=int(r["L"]),compact=int(r["C"]),adaptive=int(r["adaptive"])))
    for r in results:
        archived = old.pop((r["scope"],r["slot"]))
        require(all(r[k]==v for k,v in archived.items()),"historic eligibility or score")
    require(not old,"unrecovered groups")
    return dict(body_sites=ledger,body_funnel=list(funnels(ledger,scanned)),body_projects=results,
                body_collisions=conflicts,body_totals=list(aggregate(results)))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write",action="store_true")
    options = ap.parse_args()
    with Source() as s,checked_archive(9) as z:
        outputs = audit(s,z)
    for name,data in outputs.items():
        render(OUT/(name+".csv"),tabulate(data),options.write)
    print("Historical S9 syntax and S8 request reconciliation:",{k:len(v) for k,v in outputs.items()})


if __name__=="__main__":
    main()
