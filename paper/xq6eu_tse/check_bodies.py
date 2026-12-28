"""Independent S9/S8 body audit from site tables and archived run records.

No imports from the analysis, no network, no execution of target code.
"""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import file_digest, sha256
import io
from itertools import combinations, product
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent/"caller_study/output/Intent"
PINS = {8:"dd0b01e3c5d9f841803cf5bab230dd3d0186c1adb1d336a80b6a376565fdd023",
        9:"5091b426880e445850c788549dbffc9266faeab1027eb229bb37ba8c2087a6ed"}
WEB = "Statistics/PublicBodies/"
frames = ("all","R","T","E","E_early","E_late")
views = {"full":"payload","unshared":"noncopied"}


def ensure(value,why):
    if not value:
        raise ValueError(str(why))


def digest(b):
    return sha256(b).hexdigest()


def source(n):
    path = ROOT/f"S{n}_File.zip"
    with path.open("rb") as f:
        ensure(file_digest(f,"sha256").hexdigest()==PINS[n],"archive integrity")
    return ZipFile(path)


def rows(z,path):
    with io.TextIOWrapper(z.open(path+".csv"),encoding="utf8",newline="") as file:
        yield from csv.DictReader(file)


def data(name,fields):
    d = {}
    with (HERE/"results"/("body_"+name+".csv")).open(encoding="utf8",newline="") as f:
        for row in csv.DictReader(f):
            key = tuple(row[k] for k in fields.split())
            ensure(key not in d,(name,key))
            d[key] = row
    return d


def check(row,**values):
    for k,v in values.items():
        ensure(row[k]==("" if v is None else str(v)),(k,row[k],v))


def run_records(z):
    observed = {}
    for v in ("0.27.2","0.28.0"):
        x,y = [json.loads(z.read(WEB+f"{v}-{i}.json")) for i in (0,1)]
        ensure(x["rows"]==y["rows"][::-1],"nonrepeatable order")
        for tag,length,body,read in x["rows"]:
            ensure((v,tag) not in observed and length>0,"duplicate or missing bytes")
            observed[v,tag] = body,read
    pairs = {}
    for item in rows(z,WEB+"expected"):
        key = item["uid"]
        a,r = observed.pop(("0.27.2",key))
        b,s = observed.pop(("0.28.0",key))
        ensure(key not in pairs and r==s==b,"receiver or uid")
        check(item,legacy_sha256=a,input_sha256=b)
        if key.startswith("B"):
            ensure(key[5:]==b,"request argument")
        pairs[key] = (a,b,item["payload"])
    ensure(not observed,"unexpected run rows")
    return pairs


def identity(x):
    return x["repo"],x["path"],x["line"],x["col"],x.get("fixture",x.get("key"))


def site_trace(z,pairs):
    inv = {r["repo"]:(i,r) for i,r in enumerate(rows(z,"results/inventory"),1)}
    ranks = {name:f"{i:03}" for name,(i,_) in inv.items()}
    scanned = {i:r["frame"] for i,r in inv.values() if r["status"]=="ok"}
    ensure(len(ranks)==700 and len(scanned)==523,"roster")
    eligible = {s:set() for s in views}
    facts = {}
    for r in rows(z,"results/A_fixtures"):
        f = r["split"]
        if f not in views.values():
            continue
        a = "A"+ranks[r["repo"]]+"-"+r["fixture"]
        ensure((a,f) not in facts,"duplicate fixture")
        facts[a,f] = r
        if r["eligible"]=="True":
            eligible["full" if f=="payload" else "unshared"].add(a)
    ensure(eligible["full"]=={v for v in pairs if v[0]=="A"},"replay population")
    requests = {"B"+ranks[r["repo"]]+"-"+r["fixture"]:r["payload"]
                for r in rows(z,"results/B_fixtures")}
    linked = {}
    for r in rows(z,"results/A_links"):
        key = identity(r)
        ensure(key not in linked,"duplicate link")
        linked[key] = r
    owners = defaultdict(set)
    sites = []
    for r in rows(z,"results/sites"):
        if r["subset"]=="tests":
            owners[r["file_sha256"]].add(r["repo"])
        if r["panel"]=="A":
            sites.append(r)
    ledger = data("sites","slot path_sha256 line column uid")
    verified = []
    for r in sites:
        repo = r["repo"]
        i,rec = inv[repo]
        a = "A"+ranks[repo]+"-"+r["key"]
        path = digest(r["path"].encode())
        fact = facts[a,"payload"]
        blob = r["file_sha256"]
        row = ledger.pop((str(i),path,r["line"],r["col"],a))
        is_shared = len(owners[blob])>1
        check(row,frame=rec["frame"],kind=r["kind"],file_sha256=blob,payload=fact["payload"],
              full=int(a in eligible["full"]),shared=int(is_shared),
              unshared=int(a in eligible["unshared"] and not is_shared))
        link = linked.pop(identity(r),{})
        literal = "B"+ranks[repo]+"-"+link["request"] if link.get("request") else None
        check(row,mode=link.get("mode"),method=link.get("method"),origin_line=link.get("origin_line"),
              origin_column=link.get("origin_col"),literal=literal,linked=int(bool(link)),
              request=int(bool(literal)))
        same = int(requests[literal]==fact["payload"]) if literal else None
        if link:
            check(link,same=same or 0)
        check(row,same_sorted=same)
        if literal and a in eligible["full"]:
            x,y,g = pairs[literal]
            ensure(g==requests[literal] and pairs[a][2]==fact["payload"],"request value")
            check(row,same_compact=int(pairs[a][1]==y),older_matches=int(x==r["key"]),
                  newer_matches=int(y==r["key"]),body_changed=int(x!=y),read_changed=0)
        else:
            check(row,same_compact=None,older_matches=None,newer_matches=None,body_changed=None,read_changed=None)
        verified.append(row)
    ensure(not ledger and not linked,"missing historical observation")
    return scanned,verified,facts


def includes(frame,i,tag):
    return frame=="all" or frame==tag or (tag=="E" and
                (frame=="E_early" and int(i)<=373 or frame=="E_late" and int(i)>373))


def verify_filters(scanned,verified):
    saved = data("funnel","frame scope stage")
    for f,s in product(frames,["scanned",*views]):
        scope = [r for r in verified if includes(f,r["slot"],r["frame"]) and
                 (s=="scanned" or r[s]=="1")]
        base = (sum(includes(f,i,g) for i,g in scanned.items()) if s=="scanned" else
                len({row["slot"] for row in scope}))
        for k in ("all","linked","literal","same_sorted","same_compact","order_observed",
                  "older_matches","newer_matches"):
            def keep(r):
                if k=="all":
                    return True
                if k=="linked":
                    return bool(r["mode"])
                if k=="literal":
                    return bool(r["literal"])
                if k=="order_observed":
                    return r["same_compact"] in ("0","1")
                return r[k]=="1"
            items = list(filter(keep,scope))
            check(saved.pop((f,s,k)),base_repos=base,base_sites=len(scope),
                  base_strings=len({r["uid"] for r in scope}),sites=len(items),
                  strings=len({r["uid"] for r in items}),paths=len({(r["slot"],r["path_sha256"]) for r in items}),
                  files=len({r["file_sha256"] for r in items}),repositories=len({r["slot"] for r in items}),
                  literal_inputs=len({r["literal"] for r in items if r["literal"]}),
                  distinct_arguments=len({r["literal"][5:] for r in items if r["literal"]}),
                  distinct_targets=len({r["uid"][5:] for r in items}))
    ensure(not saved,"funnel inventory")


def grouped_floor(domain,targets,pairs):
    """Try both possible encoders, and every possible target string in a group."""
    groups = defaultdict(list)
    for uid in targets:
        groups[pairs[uid][domain]].append(uid)
    two = arbitrary = opposite = repeated = 0
    for group in groups.values():
        loss = min(sum(pairs[v][t]!=v[5:] for v in group) for t in (0,1))
        two += loss
        arbitrary += min(sum(v[5:]!=u[5:] for v in group) for u in group)
        opposite += int(any(pairs[u][0]==u[5:]!=pairs[u][1] for u in group) and
                        any(pairs[u][1]==u[5:]!=pairs[u][0] for u in group))
        repeated += int(len(group)>1)
    return len(groups),two,arbitrary,opposite,repeated


def verify_projects(rows_,facts,pairs):
    cross = data("collisions","scope slot uid_a uid_b")
    projects = data("projects","scope slot")
    totals = data("totals","scope frame")
    for scope,split in views.items():
        by_slot = defaultdict(lambda:defaultdict(set))
        for row in rows_:
            if row[scope]=="1":
                by_slot[row["slot"]][row["uid"]].add(row["path_sha256"])
        aggregate = defaultdict(list)
        for slot,paths in by_slot.items():
            names = sorted(paths)
            labels = {}
            for n in names:
                a,b,p = pairs[n]
                expect = n[5:]
                check(facts[n,split],payload=p,L=int(expect!=a),C=int(expect!=b))
                labels[n] = ("C" if expect==b else "") + ("L" if expect==a else "") or "neither"
            counts = Counter(labels.values())
            c = counts["L"]+counts["neither"]
            l = counts["C"]+counts["neither"]
            frame = facts[names[0],split]["frame"]
            same = False
            for u,v in combinations(names,2):
                contrary = {labels[u],labels[v]}=={"L","C"}
                local = bool(paths[u]&paths[v])
                if contrary and local:
                    same = True
                if pairs[u][2]==pairs[v][2]:
                    check(cross.pop((scope,slot,u,v)),frame=frame,same_compact=int(pairs[u][1]==pairs[v][1]),
                          same_path=int(local),label_a=labels[u],label_b=labels[v],opposed=int(contrary))
            g,a,ab,ao,ar = grouped_floor(2,names,pairs)
            h,b,bb,bo,br = grouped_floor(1,names,pairs)
            ad = 0
            for u in names:
                other = [v for v in names if pairs[v][2]!=pairs[u][2]]
                ensure(other, "missing training examples")
                # Legacy wins only if its exclusive matches outnumber compact's.
                votes = Counter(labels[v] for v in other)
                encoder = 0 if votes["L"]>votes["C"] else 1
                err = int(pairs[u][encoder]!=u[5:])
                check(facts[u,split],adaptive=err)
                ad += err
            ensure(ad>=min(c,l), "leave-group-out cannot beat the retrospective single fit")
            r = dict(strings=len(names),groups_sorted=g,groups_ordered=h,older_only=counts["L"],
                     newer_only=counts["C"],both=counts["CL"],neither=counts["neither"],compact=c,legacy=l,
                     adaptive=ad,one=min(c,l),sorted_two=a,ordered_two=b,per_string=counts["neither"],
                     sorted_any=ab,ordered_any=bb,sorted_repeat=ar,ordered_repeat=br,
                     sorted_opposing=ao,ordered_opposing=bo,opposing=int(bool(counts["L"]*counts["C"])),
                     same_path=int(same),across_groups=min(c,l)-a,inside_groups=a-counts["neither"],
                     order_gain=a-b,adaptive_excess=ad-a,refit_gap=ad-min(c,l))
            check(projects.pop((scope,slot)),frame=frame,**r)
            for period in frames:
                if includes(period,slot,frame):
                    aggregate[period].append(r)
        for period in frames:
            part = aggregate[period]
            def number(k):
                return sum(r[k]>0 for r in part)
            saved = totals.pop((scope,period))
            check(saved,repositories=len(part),without_exact_match=number("neither"),
                  multitarget_projects=number("ordered_repeat"),ordered_opposing_projects=number("ordered_opposing"),
                  no_single_encoder=number("one"),refit_worse=number("refit_gap"),
                  **{k:sum(r[k] for r in part) for k in aggregate["all"][0]})
            for col in saved:
                if col.endswith("_avg"):
                    name = col[:-4]
                    target = (sum(F(r[name],r["strings"]) for r in part)/len(part)) if part else None
                    check(saved,**{col:target,name+"_pct":None if target is None else round(float(100*target),10)})
    ensure(not any((cross,projects,totals)), "unverified aggregates or conflicts")


def main():
    with source(8) as s,source(9) as r:
        pairs = run_records(s)
        scanned,verified,facts = site_trace(r,pairs)
    verify_filters(scanned,verified)
    verify_projects(verified,facts,pairs)
    print(f"Independent public tables verified {len(verified)} sites, {len(pairs)} WSGI items, "
          "all historical links, floors, conflicts and aggregates.")


if __name__=="__main__":
    main()
