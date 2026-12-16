"""Draw a reproducible, independent owner sample from reviewed disjoint pools.

No network, random generator, provider or dispatch code. The custodian supplies
the exact byte streams from an independent source and committed input digests.
"""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
import hashlib
import io
import json
from pathlib import Path
import re

FIELDS = ("task","account","lineage","links","pool","status","reason","record_sha256")
ARMS = ("raw1","raw4","raw5","raw6","raw9","masked")
ROSTER = ("pool","owner","lineage","task","layout")


def require(ok,message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def label(s):
    return bool(re.fullmatch("[a-z0-9][a-z0-9-]{0,63}",s))


def parse(raw):
    rows = list(csv.reader(io.StringIO(raw.decode("ascii"),newline=""),strict=True))
    require(len(rows)>1 and tuple(rows[0])==FIELDS,"missing frame or wrong fields")
    records = []
    for cells in rows[1:]:
        row = dict(zip(FIELDS,cells,strict=True))
        for k in ("task","account","lineage","reason"):
            require(label(row[k]),"invalid "+k)
        links = row["links"].split(" ") if row["links"] else []
        require(all(map(label,links)) and links==sorted(set(links)),"links must be sorted unique ids")
        require(row["status"] in ("eligible","excluded","prior","unresolved"),"invalid status")
        require(label(row["pool"]) if row["status"]=="eligible" else row["pool"]=="",
                "pool only for eligible row")
        require(bool(re.fullmatch("[0-9a-f]{64}",row["record_sha256"])),"record hash")
        records.append(dict(row,links=links))
    for k in ("task","record_sha256"):
        require(len(set(r[k] for r in records))==len(records),"reused "+k)
    return sorted(records,key=lambda r:r["task"])


def components(records):
    """Unions include rows excluded from sampling. They can still connect two roots."""
    parent = {}
    def root(i):
        while parent[i]!=i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    seen = {}
    for i,r in enumerate(records):
        parent[i] = i
        keys = [("account",r["account"]),("lineage",r["lineage"])]
        keys += [("extra",k) for k in r["links"]]
        for k in keys:
            if k in seen:
                a,b = root(i),root(seen[k])
                parent[max(a,b)] = min(a,b)
            else:
                seen[k] = i
    groups = defaultdict(list)
    for i,r in enumerate(records):
        groups[root(i)].append(r)
    return {min(r["account"] for r in group):group for group in groups.values()}


def screen(raw):
    records = parse(raw)
    groups = components(records)
    graph,eligible = {},{}
    counts = Counter(r["status"] for r in records)
    for name,group in sorted(groups.items()):
        members = [r["task"] for r in group]
        bans = [r["task"] for r in group if r["status"] in ("prior","unresolved")]
        pick = [r for r in group if r["status"]=="eligible"]
        require(not (pick and bans),"eligible row linked to a prior or unresolved task in "+name)
        pools = {r["pool"] for r in pick}
        require(len(pools)<=1,"component crosses pools "+name)
        graph[name] = dict(members=members,blocking_tasks=bans)
        for r in pick:
            pool = eligible.setdefault(r["pool"],{})
            pool.setdefault(name,{}).setdefault(r["lineage"],[]).append(r["task"])
    denominators = {}
    for pool in eligible.values():
        total = F(0)
        for owner in pool.values():
            for tasks in owner.values():
                for task in tasks:
                    d = len(pool)*len(owner)*len(tasks)
                    denominators[task] = d
                    total += F(1,d)
        require(total==1,"probabilities")
    return dict(frame_sha256=digest(raw),rows=len(records),status=dict(counts),
                components=graph,pools=eligible,inverse_probabilities=denominators)


class Tape:
    def __init__(self,data):
        self.data = data
        self.cursor = 0
        self.trace = []

    def index(self,n):
        require(type(n) is int and n>=1,"empty selection")
        if n==1:
            return 0
        w = ((n-1).bit_length()+7)//8
        top = 1<<(8*w)
        threshold = top-top%n
        start = self.cursor
        while True:
            require(self.cursor+w<=len(self.data),"entropy exhausted, retain the original prefix")
            v = int.from_bytes(self.data[self.cursor:self.cursor+w],"big")
            self.cursor += w
            if v<threshold:
                self.trace.append([start,self.cursor,n,v%n])
                return v%n

    def one(self,items):
        labels = sorted(items)
        return labels[self.index(len(labels))]

    def permute(self,items):
        ys = list(items)
        for i in range(len(ys)-1,0,-1):
            j = self.index(i+1)
            ys[i],ys[j] = ys[j],ys[i]
        return ys


def layouts(j,tape):
    bits = []
    for k in range(0,j//2,8):
        for a in tape.permute(range(8))[:min(j//2-k,8)]:
            bits.extend([f"{a:04b}",f"{15-a:04b}"])
    return tape.permute(bits)


def deck(tape):
    """One exchangeable orientation, random order of interior ranks."""
    order = tape.one(["AB","BA"])*5
    ranks = [0,*tape.permute(range(1,9)),9]
    return "".join(order[k] for k in ranks),ranks


def display(task,words):
    phase,pool,_,_,_,bits,s,_,view = task
    swap,reverse,current,place = map(int,bits)
    labels = "BA" if swap else "AB"
    active = ("Iris","Opal")[current]
    fields = [labels,"BA" if reverse else "AB",labels[s],active]
    for i in (current^place,current^place^1):
        req,rank = words[pool][i]
        n = int(view[3:]) if i==current and view in ARMS[:-1] else 5
        mask = i==current and view=="masked"
        done = "".join("?" if mask else y if k<n else ("A" if y=="B" else "B")
                       for y,k in zip(req,rank,strict=True))
        fields.extend([("Iris","Opal")[i],req,done])
    fields.append(labels[s^int(view=="confirm_change")] if phase=="confirmation" else "?")
    return fields


def primary_orders(roster,tape):
    """Balance ordinal position separately from sampled owner identity. See ORDER.md."""
    cells = defaultdict(list)
    for pool,_,_,_,bits in roster:
        cells[bits].append(pool)
    n = len(roster)//2
    require(n and all(sum(len(v) for k,v in cells.items() if int(k[0])==b)==n for b in (0,1)),
            "unequal label-swap groups")
    shared = tape.permute(range(6))
    result = {}
    for distinct in (0,1):
        wheel = ("masked", *(ARMS[4::-1] if distinct else ARMS[:5]))
        for s in (0,1):
            for b in (0,1):
                # Four contiguous intervals. Choose the parity of the last two
                # so that displayed labels are balanced as well as indices.
                interval = 4*distinct+2*s+(b ^ int(s==1 and n%6 in (2,4)))
                offset = interval*n
                for k in sorted(key for key in cells if int(key[0])==b):
                    pools = tape.permute(sorted(cells[k]))
                    full = len(pools)//6*6
                    for i,pool in enumerate(pools):
                        if i%6==0:
                            columns = tape.permute(range(6)) if i<full else shared
                        order = tuple(wheel[(x-offset-i)%6] for x in columns)
                        result[pool,s,s^distinct] = order
                    offset += len(pools)
    return result


def assignments(roster,tape):
    orders = primary_orders(roster,tape)
    for arm,presentations in [("primary",ARMS),("confirmation",("confirm_keep","confirm_change"))]:
        for pool,g,root,t,layout in tape.permute(roster):
            for s,z in tape.permute([(a,b) for a in range(2) for b in range(2)]):
                order = orders[pool,s,z] if arm=="primary" else tape.permute(presentations)
                for view in order:
                    yield (arm,pool,g,root,t,layout,s,z,view)


def csv_bytes(header,rows):
    f = io.StringIO(newline="")
    writer = csv.writer(f,lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return f.getvalue().encode("ascii")


def draw(frame,entropy,j,frame_sha,tape_sha):
    require(digest(frame)==frame_sha and digest(entropy)==tape_sha,"input digest changed")
    summary = screen(frame)
    names = sorted(summary["pools"])
    require(type(j) is int and j>=2 and j%2==0 and len(names)==j,"need J nonempty pools and even J")
    tape = Tape(entropy)
    labels = layouts(j,tape)
    words = {key:[deck(tape),deck(tape)] for key in names}
    boundaries = [tape.cursor]
    schedule = []
    for name,bits in zip(names,labels,strict=True):
        owners = summary["pools"][name]
        group = tape.one(owners)
        root = tape.one(owners[group])
        task = tape.one(owners[group][root])
        schedule.append((name,group,root,task,bits))
    boundaries.append(tape.cursor)
    roster = csv_bytes(ROSTER,schedule)
    jobs = list(assignments(schedule,tape))
    require(len(jobs)==len(set(jobs))==32*j,"schedule coverage")
    header = ("position","stage",*ROSTER,"start","producer","view")
    order = csv_bytes(header,((i+1,*v) for i,v in enumerate(jobs)))
    fields = ("position","mode_labels","mode_order","installed","active","runner1","request1",
              "execution1","runner2","request2","execution2","confirmation")
    prompts = csv_bytes(fields,((i+1,*display(t,words)) for i,t in enumerate(jobs)))
    summary.update(histories_sha256=digest(prompts),owners=j,calls=len(jobs),output_cap=len(jobs)*1152,
                   entropy_sha256=tape_sha,consumption=boundaries+[tape.cursor],
                   sampler_sha256=digest(Path(__file__).read_bytes()),trace=tape.trace,
                   roster_sha256=digest(roster),order_sha256=digest(order))
    proof = (json.dumps(summary,indent=2,sort_keys=True)+"\n").encode("ascii")
    return {"roster.csv":roster,"order.csv":order,"histories.csv":prompts,"draw.json":proof}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("frame",type=Path)
    cli.add_argument("--tape",type=Path)
    cli.add_argument("--owners",type=int)
    cli.add_argument("--frame-sha256")
    cli.add_argument("--tape-sha256")
    action = cli.add_mutually_exclusive_group()
    action.add_argument("--write",type=Path)
    action.add_argument("--check",type=Path)
    args = cli.parse_args()
    raw = args.frame.read_bytes()
    values = (args.tape,args.owners,args.frame_sha256,args.tape_sha256)
    if args.write is None and args.check is None:
        require(all(v is None for v in values),"screen takes only the frame")
        print(json.dumps(screen(raw),indent=2,sort_keys=True))
        return
    require(all(v is not None for v in values),"provide counts, tape and both digests")
    files = draw(raw,args.tape.read_bytes(),*values[1:])
    root = args.write or args.check
    if args.write:
        root.mkdir(parents=True,exist_ok=False)
        for file,data in files.items():
            with (root/file).open("xb") as f:
                f.write(data)
    require(set(files)=={p.name for p in root.iterdir()},"unexpected or missing draw file")
    for file,data in files.items():
        path = root/file
        require(not path.is_symlink() and path.is_file() and path.read_bytes()==data,
                "draw file changed "+file)
    print("Offline draw replayed.",args.owners,"pools.",digest(files["roster.csv"]))


if __name__=="__main__":
    main()
