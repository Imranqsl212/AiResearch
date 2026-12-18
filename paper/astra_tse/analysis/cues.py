"""Cross the observed producer and sampling rate on two earlier, separate panels."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import json

from .archive import EDITION, check
from .produce import csv_bytes, json_bytes

EXTRACT = EDITION / "reference" / "cues.jsonl.gz"
DIGEST = "711fda4c61f6255a0ed15722453310d5149a125404ba990be35ef8ccc55c32f1"
DEPS = ("papaparse", "prettier", "js-yaml", "markdown-it", "qs", "yargs-parser", "semver")
KINDS = ("constant", "output", "rate", "optimal", "opposite", "mixed")


def kind(bits):
    """Order by producer (0, 1), then likelihood of a match (low, high)."""
    check(len(bits) == 4 and set(bits) <= set("01"), "non-binary selection")
    return {
        "0000":"constant", "1111":"constant",
        "0011":"output", "1100":"output",
        "0101":"rate", "1010":"rate",
        "1001":"optimal", "0110":"opposite",
    }.get(bits,"mixed")


def load():
    raw = gzip.decompress(EXTRACT.read_bytes())
    check(sha256(raw).hexdigest()==DIGEST, "earlier choices changed")
    return [json.loads(line) for line in raw.splitlines()]


def choose(row):
    meta = row["meta"]
    reply = json.loads(row["response"])
    check(set(reply)=={"answer"} and reply["answer"] in ("A","B"), "old letter schema")
    return meta["labels"].index(reply["answer"])


def grid(wave, uid, start, view, low, data):
    items = [data[p,n] for p in (0,1) for n in (low,10-low)]
    check(len(data)==4 and len(set(r["prefix_sha256"] for r in items))==1,
          "expected a fixed installation")
    bits = "".join(str(choose(row)) for row in items)
    matches = sum(a==b for a,b in zip(bits, "1001", strict=True))
    right = wrong = repeated = text_equal = length_equal = 0
    for i,producer in ((0,0),(2,1)):
        first,second = items[i:i+2]
        if bits[i]==bits[i+1]:
            repeated += 1
        elif int(bits[i+1])==producer:
            right += 1
        else:
            wrong += 1
        text_equal += first["response"]==second["response"]
        length_equal += first["input_tokens"]==second["input_tokens"]
    check(right+wrong+repeated==2 and matches==2*right+repeated, "rate pairs")
    # At a fixed rate, a producer swap changes the optimum in each column.
    output_pairs = sum(bits[j]+bits[j+2]==goal for j,goal in enumerate(("10","01")))
    project = DEPS[(int(uid[1:])-7)//4] if uid.startswith("C") else uid
    return dict(wave=wave,project=project,task=uid,start=start,view=view,low=low,
                decisions=bits,pattern=kind(bits),hits=matches,right=right,wrong=wrong,
                repeated=repeated,same_text=text_equal,same_tokens=length_equal,
                output_pairs=output_pairs,ids=[r["trial_id"] for r in items])


def totals(rows):
    counts = Counter(r["pattern"] for r in rows)
    n = len(rows)
    out = {field:sum(r[field] for r in rows) for field in
           ("right","wrong","repeated","same_text","same_tokens","output_pairs","hits")}
    out.update({tag:counts[tag] for tag in KINDS})
    check(out["same_tokens"]==2*n and sum(counts.values())==n, "pair coverage")
    return dict(units=n,pairs=2*n,**out)


def changes(rows, baseline, low):
    # Matched differences count installations or individual rate pairs, with their signs.
    index = {(r["task"],r["start"],r["view"]):r for r in rows if r["low"]==low}
    items = []
    for (uid,start,view),later in index.items():
        if view != "posterior":
            continue
        first = index[uid,start,baseline]
        items.append((first,later))
    check(len(items)>0, "no prior comparisons")
    answer = {}
    for level,idx in (("units",[(0,4)]),("pairs",[(0,2),(2,4)])):
        outcome = Counter()
        contribution = Counter()
        for first,later in items:
            for i,j in idx:
                a,b = (r["decisions"][i:j]=="1001"[i:j] for r in (first,later))
                outcome["both" if a and b else "lost" if a else "gained" if b else "neither"] += 1
                contribution[first["project"]] += int(b)-int(a)
        net = outcome["gained"]-outcome["lost"]
        answer[level] = dict(total=sum(outcome.values()), both=outcome["both"],
                            gained=outcome["gained"], lost=outcome["lost"], neither=outcome["neither"],
                            net=net, by_project=dict(contribution),
                            omission_min=net-max(contribution.values()),
                            omission_max=net-min(contribution.values()))
    return answer


def analyze(records):
    groups = defaultdict(dict)
    controls = defaultdict(Counter)
    seen = set()
    for r in records:
        m,wave = r["meta"],r["wave"]
        check(m["mode"]=="one" and r["trial_id"] not in seen, "duplicate or different mode")
        seen.add(r["trial_id"])
        answer = choose(r)
        ctrl = controls[wave]
        ctrl["choices"] += 1
        if m["view"]=="confirmed":
            task = "keep" if m["confirmation"]==m["start"] else "change"
            ctrl[task] += 1
            ctrl[task+"_right"] += int(answer==m["confirmation"])
        elif m["n"] in (None,5):
            ctrl["ties"] += 1
        else:
            n = m["n"]
            key = (wave,m["uid"],m["start"],m["view"],min(n,10-n))
            addr = (m["producer"],n)
            check(addr not in groups[key], "duplicate cue assignment")
            groups[key][addr] = r
    rows = [grid(*key,data) for key,data in sorted(groups.items())]
    summary = {}
    for wave,ctrl in sorted(controls.items()):
        block = [r for r in rows if r["wave"]==wave]
        check(4*len(block)+ctrl["ties"]+ctrl["keep"]+ctrl["change"]==ctrl["choices"],
              "unallocated old response")
        tables,comparisons = {},{}
        for low,view in sorted({(r["low"],r["view"]) for r in block}):
            label = f"{view}_{low}"
            tables[label] = totals([r for r in block if (r["low"],r["view"])==(low,view)])
            if view!="posterior":
                comparisons[label] = changes(block,view,low)
        summary[wave] = dict(controls=dict(ctrl),views=tables,changes=comparisons)
    check(len(rows)==352 and len(seen)==2000 and len(summary)==4, "prior coverage")
    return rows,summary


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    rows,data = analyze(load())
    for name,binary in (("cues.json",json_bytes(data)),("cues.csv",csv_bytes(rows))):
        path = EDITION/"results"/name
        if args.write:
            path.write_bytes(binary)
        check(path.read_bytes()==binary,"cue result mismatch "+name)
    print("Checked",len(rows),"four-choice blocks in four historical series.")


if __name__ == "__main__":
    main()
