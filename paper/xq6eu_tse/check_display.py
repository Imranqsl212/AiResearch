"""Audit display-order lookups from S8 without importing the analysis.

Read the study's frozen ledger, journal pairs and archived calls. Use finite
enumeration of requests, calibration settings and row randomizers, with no
executable dependency on the original or revised scorer. Standard library only.
"""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
import gzip
from hashlib import file_digest, sha256
import io
from itertools import product
import json
from pathlib import Path
from random import Random
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
RESULTS = HERE/"results"
ARCHIVE = HERE.parent/"caller_study/output/Intent/S8_File.zip"
PIN = "dd0b01e3c5d9f841803cf5bab230dd3d0186c1adb1d336a80b6a376565fdd023"
ALL = [f"P{x:02}" for x in range(1,31)]
FEW = "P01 P05 P07 P17 P23 P30".split()
NAMES = ("rnj","olmo","gemma")
PROFILES = NAMES+("panel",)
SETS = {"main": ALL, "subset": FEW, "repeat": FEW, "table": ALL}
JOBS = {"main": ("c22m2","c22m1"), "table": ("c22u3t","c22u1t"),
        "repeat": ("c22u3r","c22u1r")}
B = (0,1)
BASE = ("hidden","stated","posterior")
N = 320  # 2 requests x 2 rates x 10 runner tickets x 2 assignments x 2 menus x 2 orders
POLICIES = (*BASE, "low","high","rule","file0","file1","letterA","letterB","menu","reverse")
FIELDS = ("wrong0","wrong1","loss","pass","false","file_change","call_change")
KINDS = ("first","second","stable_modal","stable_nonmodal","tie_stable","tie_first","tie_second")


def check(test, msg):
    if not test:
        raise ValueError(str(msg))


def average(vals):
    a = list(vals)
    return Q(sum(a),len(a))


def table(name, columns, folder=RESULTS):
    mapping = {}
    with (folder/(name+".csv")).open(encoding="utf8",newline="") as buf:
        reader = csv.DictReader(buf)
        check(len(reader.fieldnames)==len(set(reader.fieldnames)), name+" columns")
        for entry in reader:
            key = tuple(entry[k] for k in columns.split())
            check(key not in mapping and None not in entry and None not in entry.values(),
                  (name,key,"duplicate or malformed row"))
            mapping[key] = entry
    return mapping


def expect(row, **cells):
    for k,v in cells.items():
        check(row[k] == ("" if v is None else str(v)), (k,row[k],v))


def percent(row, **cells):
    for k,v in cells.items():
        check(abs(Q(row[k])-v*100) <= Q(1,10**10), (k,row[k],v))


def digest(data):
    return sha256(data).hexdigest()


def read_calls(z):
    calls = {}
    for pid in ALL:
        left,right = (json.loads(z.read(f"Inputs/Executions/{pid}-{i}.json")) for i in B)
        check(left["pid"] == right["pid"] == pid and
              json.dumps(left["calls"]) == json.dumps(right["calls"]), "typed repeat "+pid)
        calls[pid] = []
        for i,row in enumerate(left["calls"]):
            check(i == row["index"] and len(row["explicit"]) == 2 and
                  json.dumps(row["selected"]) == json.dumps(row["explicit"]), "references "+pid)
            # Preserve type tag, value, digest, exceptional status and dictionary order.
            calls[pid].append(tuple(json.dumps(v,ensure_ascii=True) for v in row["selected"]))
        check(len(calls[pid]) == 10,"call count")
    return calls


def expected_grid(ids, calls):
    grid = set()
    for pid in ids:
        shared = len(set(calls[pid][0])) == 1
        for a,m in product(B,B):
            for answer,kind in product(B,("copy","named")):
                grid.add((pid,kind,a,m,-1,-1,-1,answer))
            for seen in ([2] if shared else B):
                grid.add((pid,"hidden",a,m,seen,-1,-1,-1))
                for rate in (1,9):
                    grid.add((pid,"stated",a,m,seen,rate,-1,-1))
                    for row in B:
                        grid.add((pid,"posterior",a,m,seen,rate,row,-1))
    def rank(k):
        return tuple(digest(("20261222|"+s).encode()) for s in (k[0],".".join(map(str,k))))
    return sorted(grid,key=rank)


def read_lane(records, ordered, data, meta):
    text = gzip.decompress(data)
    check(text.endswith(b"\n"), "truncated journal")
    lines = text.splitlines()
    check(len(lines) == len(records)*2 == len(ordered)*2,"incomplete lane")
    out = {}
    previous = digest(json.dumps(meta,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode())
    for pos, (entry,coord) in enumerate(zip(records,ordered,strict=True),1):
        pid,arm,a,m,seen,r,first,target = coord
        expect(entry,pid=pid,arm=arm,flip=a,menu=m,obs=seen,rate=r,first=first,target=target,
               state="valid",sequence=pos)
        start,terminal = lines[2*pos-2:2*pos]
        sent,received = json.loads(start), json.loads(terminal)
        check(sent["i"]==pos and sent["request"]==entry["request"] and
              received["start"]==digest(start) and received["error"] is None and
              previous==sent["previous"], "receipt chain")
        previous = digest(terminal)
        result = received["result"]
        check(result["model"] == meta["profile"]["reported"] and
              entry["finish"] == result["finish"] in ("length","stop"), "wrong model or stop")
        s = json.loads(received["result"]["reply"])
        check(type(s) is str and s.strip() in ("A","B"), "not a letter")
        file = (a,1-a)[s.strip()=="B"]
        expect(entry,letter=s.strip(),physical=file,launch=sent["utc"],terminal=received["utc"])
        check(coord not in out,"duplicate coordinate")
        out[coord] = (file,pos)
    return out


def evidence(path=ARCHIVE):
    with path.open("rb") as f:
        check(file_digest(f,"sha256").hexdigest()==PIN,"S8 SHA-256")
    lanes = {}
    with ZipFile(path) as z:
        calls = read_calls(z)
        for name,jobs in JOBS.items():
            data = z.read("Statistics/Prospective/"+name+"_ledger.csv")
            ledger = list(csv.DictReader(io.StringIO(data.decode("utf8"))))
            grid = expected_grid(SETS[name],calls)
            check(len(ledger)==3*len(grid),"ledger size")
            for profile in NAMES:
                rows = [row for row in ledger if row["profile"]==profile]
                run = jobs[profile!="rnj"]
                raw = z.read(f"Inputs/Runs/{run}/result/panel/{profile}.jsonl.gz")
                meta = json.loads(z.read(f"Inputs/Runs/{run}/result/panel/{profile}.json"))
                check(meta["mode"]==name and meta["offset"]==0, "mismatched scope")
                lanes[name,profile] = read_lane(rows,grid,raw,meta)
    return calls, lanes


def worlds(outputs):
    """Forward process. Keep counts conditioned on the same visible evidence."""
    state = Counter()
    for target,rate,ticket in product(B,(1,9),range(10)):
        runner = target if ticket<rate else 1-target
        observed = outputs[0][runner]
        producers = [a for a in B if outputs[0][a]==observed]
        obs = 2 if len(producers)==2 else producers[0]
        state[obs,rate,target] += 1
    return state


def replay(pid, outputs, lane):
    """Derive all risks and labels from raw emissions, in integer units."""
    state = worlds(outputs)
    totals, kinds = defaultdict(Counter), {}
    pair = Counter()
    for (obs,r),a,m in product(sorted({k[:2] for k in state}), B, B):
        span = (state[obs,r,0], state[obs,r,1])
        tie = span[0] == span[1]
        top = span.index(max(span))
        h, ih = lane[pid,"hidden",a,m,obs,-1,-1,-1]
        s, is_ = lane[pid,"stated",a,m,obs,r,-1,-1]
        x, ix = lane[pid,"posterior",a,m,obs,r,0,-1]
        y, iy = lane[pid,"posterior",a,m,obs,r,1,-1]
        # Index answers by the physical file put first in the probability table.
        by_file = {0:x,1:y}
        by_letter = {"A":by_file[a],"B":by_file[1-a]}
        changed = sum(u[x]!=u[y] for u in outputs[2:])
        if x == y:
            label = "tie_stable" if tie else "stable_modal" if x==top else "stable_nonmodal"
        else:
            label = ("tie_" if tie else "") + ("second" if x==1 else "first")
            pair[label+"_calls"] += changed
            pair["switched"] += 1
            if outputs[1][x]==outputs[1][y] and changed:
                pair["masked"] += 1
                pair["masked_calls"] += changed
        pair["pairs"] += 1
        pair["calls"] += 8
        pair["changed"] += changed
        pair[label] += 1
        kinds[a,m,obs,r] = dict(p0=Q(10*span[0],sum(span)), h=ih, s=is_,
                                p_first0=ix, p_first1=iy, choice_h=h, choice_s=s,
                                choice_first0=x, choice_first1=y, kind=label)
        for coin in B:
            menu = ("AB","BA")[m]
            actions = dict(hidden=h, stated=s, posterior=by_file[coin],
                           rule=top, file0=x, file1=y, letterA=by_letter["A"],
                           letterB=by_letter["B"], menu=by_letter[menu[0]],
                           reverse=by_letter[menu[-1]], high=by_file[coin if tie else top],
                           low=by_file[coin if tie else 1-top])
            for truth, mass in enumerate(span):
                for policy,action in actions.items():
                    v = totals[policy]
                    missed = [i for i,output in enumerate(outputs) if output[action]!=output[truth]]
                    escaped = 1 not in missed
                    later = sum(i>=2 for i in missed)
                    v["loss"] += mass*later
                    v["pass"] += mass*escaped
                    v["false"] += mass*(escaped and later>0)
                    v["wrong"+str(truth)] += mass*(action!=truth)
                    v["file_change"] += mass*(action!=s)
                    v["call_change"] += mass*sum(u[action]!=u[s] for u in outputs[2:])
                    v["n"] += mass
    check(all(row["n"]==N for row in totals.values()),"enumerated universe")
    return totals, pair, kinds


def direct(archive=ARCHIVE, with_tables=True):
    """Return per-profile integer numerators for use in a separate reader audit."""
    calls,lanes = evidence(archive)
    records = {}
    flows = defaultdict(Counter)
    events = {}
    if with_tables:
        links = table("sort_links","mode profile project flip menu obs rate")
        switches = table("sort_switches","scope profile project")
        shifts = table("sort_persistence","mode profile main_kind other_kind")
    for mode,ids in SETS.items():
        name = "main" if mode=="subset" else mode
        for profile,pid in product(NAMES,ids):
            raw,pair,groups = replay(pid,calls[pid],lanes[name,profile])
            for label,count in raw.items():
                records[mode,profile,pid,label] = count
            if not with_tables:
                continue
            for key in product((profile,"panel"),(pid,"all")):
                flows[mode,*key].update(pair)
            if mode=="subset":
                continue
            for coords,columns in groups.items():
                item = links.pop((name,profile,pid,*map(str,coords)))
                expect(item,**columns)
                events[name,profile,pid,*coords] = columns["kind"]
    if with_tables:
        check(not links and flows.keys()==switches.keys(), "link or switch coverage")
        for key,row in switches.items():
            expect(row,**{k:flows[key][k] for k in row if k not in {"scope","profile","project"}})
        for mode,profile in product(("repeat","table"),PROFILES):
            matrix = Counter((events["main",*key],kind) for (s,*key),kind in events.items()
                             if s==mode and (profile=="panel" or key[0]==profile))
            for a,b in product(KINDS,repeat=2):
                if a.startswith("tie_") == b.startswith("tie_"):
                    expect(shifts.pop((mode,profile,a,b)),pairs=matrix[a,b],denominator=sum(matrix.values()))
        check(not shifts,"transition coverage")
    return calls,records


def normalized(records):
    d = {}
    for scope,ids in SETS.items():
        for name,pid,policy in product(PROFILES,ids,POLICIES):
            rows = [records[scope,p,pid,policy] for p in NAMES if name in (p,"panel")]
            d[scope,name,pid,policy] = {
                column: Q(sum(v[column] for v in rows),len(rows)*N*(8 if column in ("loss","call_change") else 1))
                for column in FIELDS}
    return d


def compare(d):
    cells = table("sort_cells","scope profile project policy")
    check(cells.keys() == d.keys(),"cell inventory")
    for k,row in cells.items():
        expect(row,**d[k])
    risks = table("sort_risks","scope profile policy")
    mixtures = table("sort_mixtures","scope profile")
    for scope,ids in SETS.items():
        for name in PROFILES:
            project_profiles = 3 if name=="panel" else 1
            l = {}
            for policy in POLICIES:
                row = risks.pop((scope,name,policy))
                sums = {k: average(d[scope,name,pid,policy][k] for pid in ids) for k in FIELDS}
                l[policy] = sums["loss"]
                diffs = [d[scope,name,pid,"stated"]["loss"]-d[scope,name,pid,policy]["loss"]
                         for pid in ids]
                n = sum(8 if j in ("P05","P10","P25") else 16 for j in ids)*project_profiles
                expect(row,projects=len(ids),pairs=n,wins=sum(x>0 for x in diffs),ties=diffs.count(0),
                       losses=sum(x<0 for x in diffs),vs_stated=average(diffs), **sums)
                percent(row,loss_pct=l[policy],vs_stated_pp=average(diffs),pass_pct=sums["pass"],
                        false_pct=sums["false"],switch_from_stated_pct=sums["file_change"],
                        changed_from_stated_pct=sums["call_change"])
            mix = mixtures.pop((scope,name))
            diff = l["low"]-l["high"]
            expect(mix,projects=len(ids),slope=diff)
            percent(mix,slope_pp=diff)
            if not diff and l["stated"]==l["high"]:
                expect(mix,equality="all",p=None,pct=None)
            elif (l["low"]-l["stated"])*(l["high"]-l["stated"]) > 0:
                expect(mix,equality="none",p=None,pct=None)
            else:
                p = Q(mix["p"])
                check(0<=p<=1 and p*l["high"]+(1-p)*l["low"]==l["stated"],"incorrect crossing")
                expect(mix,equality="one")
                percent(mix,pct=p)
    check(not risks and not mixtures,"unexpected summary")


def percentiles(differences, linked):
    # Expand each component draw back to all of its projects. For linked draws
    # the denominator can differ from 30. Preserve that denominator per draw.
    blocks = [["P06","P07","P08","P21","P24"],["P09","P28"]] if linked else []
    blocks = sorted(blocks+[[p] for p in ALL if all(p not in g for g in blocks)])
    check(sorted(p for g in blocks for p in g)==ALL,"bootstrap groups")
    rng = Random(20261222)
    scale = 3*N*8
    tickets = {p:int(d*scale) for p,d in differences.items()}
    check(all(Q(tickets[p],scale)==v for p,v in differences.items()),"non-integral risk")
    samples = []
    for _ in range(10000):
        rows = [tickets[p] for _ in blocks for p in rng.choice(blocks)]
        samples.append(Q(sum(rows),scale*len(rows)))
    ranks = sorted(samples)
    return ranks[249],ranks[9749]


def check_intervals(d):
    intervals = table("sort_intervals","left right")
    for x,y in (("stated","high"),("stated","low"),("low","high")):
        diff = {p:d["main","panel",p,x]["loss"]-d["main","panel",p,y]["loss"] for p in ALL}
        lo,hi = percentiles(diff,False)
        a,b = percentiles(diff,True)
        cells = dict(delta=average(diff.values()),low=lo,high=hi,linked_low=a,linked_high=b)
        row = intervals.pop((x,y))
        expect(row,**cells)
        percent(row,**{k+"_pp":v for k,v in cells.items()})
    check(not intervals,"unexpected interval")


def main():
    import sys
    check(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,11),"use CPython 3.11")
    calls,records = direct()
    d = normalized(records)
    compare(d)
    check_intervals(d)
    print(f"S8 independent enumeration matched {len(d)} cells on {len(calls)} projects, "
          "all paired order transitions, summaries and both interval schemes.")


if __name__ == "__main__":
    main()
