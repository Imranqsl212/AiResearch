"""Independent audit of caller replication addresses, evidence chain and resulting comparisons."""
from collections import Counter
from datetime import datetime
from hashlib import sha256
from itertools import product
import csv
import gzip
import json
from pathlib import Path

from . import behavior, recount

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT/"replay"
RESULTS = ROOT/"results"
BASE = ROOT.parent/"astra_next"
LABELS = ("old", "old_patch", "new", "new_patch")


def require(truth, text):
    if not truth:
        raise ValueError(f"Replication audit failed at {text}")


def sign(row):
    return sha256(recount.canonical(row).encode("utf-8")).hexdigest()


def evidence(path):
    with gzip.open(path, "rb") as f:
        for line in f:
            record = json.loads(line)
            require(line == (recount.canonical(record)+"\n").encode("utf-8"), "canonical record")
            yield record


def original():
    config = json.loads((RUN/"design.json").read_bytes())
    for name, directory in (("sources",BASE),("replication",RUN)):
        for path, sha in config[name].items():
            require(sha256((directory/path).read_bytes()).hexdigest() == sha, path)
    cases = json.loads((BASE/"release_expansion"/"cases.json").read_bytes())[:60]
    logs = json.loads((BASE/"runtime_pairs"/"calls.json").read_bytes())
    require(logs["python"] == config["python"] and len(logs["records"]) == 12, "platform and frame")
    return config,{c["project"]:c for c in cases},logs["records"]


def verify(pairs, table, summary):
    config,cases,old = original()
    chain = sign(config)
    catalog = {}
    total = Counter()
    end = None
    addresses = list(product(sorted(old),LABELS,(0,1),(None,0,1)))
    require(len(addresses) == config["calls"] == 288, "population")
    require(0 < len(pairs) <= len(addresses), "observed calls")
    require(len(table) == sum(b is not None for _, b in pairs), "audit table extent")
    fresh = {}
    for i, (a,b) in enumerate(pairs):
        name, version, probe, value = addresses[i]
        case = cases[name]
        baseline = old[name][version]
        r = next(row for row in baseline["calls"] if row["choice"] == value and row["probe"] == probe)
        slot = baseline["calls"].index(r)
        first = datetime.fromisoformat(a["utc"])
        require(end is None or first >= end, "overlapping observations")
        t = a["task"]
        side = version.split("_")[0]
        require((t["case"],t["position"],t["project"],t["probe"],t["choice"],t["variant"],
                 t["slot"],t["side"],t["edit"]) == (case["id"],i+1,name,probe,value,version,
                 slot,side,version.endswith("_patch")), f"address {i+1}")
        require(t["target"] == baseline["target"] and t["tree"] == baseline["tree"], "source")
        request = dict(project=name, probe=probe, choice=value, parameter=case["parameter"],
                       function=case["function"], values=[case[k]["default"] for k in ("old","new")],
                       file=case["module"], def_line=case[side]["def_line"])
        require(a["request"] == sign(request) and a["previous"] == chain, "request chain")
        if b is None:
            require(i+1 == len(pairs), "unresolved dispatch")
            break
        end = datetime.fromisoformat(b["utc"])
        require(first < end and b["start"] == sign(a), "dispatch")
        chain = sign(b)
        seen = b["call"]
        require(all(seen[k] == r[k] for k in ("probe","choice")), "setting")
        fresh.setdefault(name,{}).setdefault(version,dict(baseline,calls=[]))["calls"].append(seen)
        identical = sign(seen) == sign(r)
        result = sign(seen["observation"]) == sign(r["observation"])
        trace = sign(seen["seen"]) == sign(r["seen"])
        require(identical == (result and trace), "joint result")
        behavior.check(table[i],position=i+1,project=name,case=case["id"],variant=version,probe=probe,
                       setting={0:"old",1:"new",None:"omit"}[value],reached=bool(seen["seen"]),
                       seen=len(seen["seen"]),kind=seen["observation"][0],trace_equal=trace,
                       result_equal=result,joint_equal=identical,old_digest=sign(r),new_digest=sign(seen))
        totals = catalog.setdefault(name,Counter())
        totals.update(completed=1, matched=identical, reached=bool(seen["seen"]),
                      observations=result, traces=trace)
        total.update(completed=1, exact=identical, same_trace=trace, same_result=result)

    n = len(table)
    require(n == 288, "the published comparison requires all planned cells")
    require(sign([a["task"] for a,b in pairs]) == config["schedule_sha256"], "schedule")
    for key in ("completed", "exact", "same_result", "same_trace"):
        require(total[key] == summary[key], key)
    require(total["exact"] == n, "changed call requires a new analysis of discrepancies")
    require(summary["bounds"] == [n,n] and summary["planned"] == n and
            not summary["unresolved"] and not summary["unstarted"], "bounded denominator")
    require(summary["design"] == sign(config) and summary["last_response"] == chain, "final anchor")
    require(summary["first"] == pairs[0][0]["utc"] and summary["last"] == pairs[-1][1]["utc"], "endpoints")
    usage = [b["usage"] for a,b in pairs]
    require(summary["peak_worker_kib"] == max(v["peak_kib"] for v in usage) < 128*1024 and
            round(sum(v["cpu"] for v in usage),4) == summary["cpu_with_monitor"], "recorded costs")
    require(all(v["cpu"] >= 0 and v["peak_kib"] > 0 and v["wall"] > 0 for v in usage), "measurement")
    receipts = json.loads((BASE/"source_patch"/"receipts.json").read_bytes())
    records,counts,outcomes = behavior.check_lookups(fresh,cases,receipts)
    previous = json.loads((RESULTS/"summary.json").read_bytes())
    for expected, key in ((counts,"local_totals"), (outcomes,"outcomes")):
        require(all(previous["callers"][key][k] == value for k,value in expected.items()), key)
    require(summary["complete_packages"] == summary["identical_packages"] == len(old)
            and not summary["changes"] and summary["compared_directions"] == len(records),
            "reclassified inputs")
    statuses = Counter()
    for name in catalog:
        row = catalog[name]
        require(row["completed"] == 24, "complete package")
        codes = [records[name,"old",p][0] for p in (0,1)]
        require(codes == [records[name,"new",p][0] for p in (0,1)], "direction")
        require(summary["per_package"][name] == dict(row,status=codes), name)
        statuses.update(codes)
    require(statuses == summary["input_status"] and set(catalog) == set(summary["per_package"]),
            "package coverage")
    behavior.check_decisions(recount.collect(),fresh,{c["id"]:name for name,c in cases.items()},
                             records,previous["joined"])
    return counts


def data():
    with (RESULTS/"fresh.csv").open(encoding="utf-8", newline="") as f:
        table = list(csv.DictReader(f))
    return list(evidence(RUN/"calls.jsonl.gz")),table,json.loads((RESULTS/"fresh.json").read_bytes())


if __name__ == "__main__":
    counts = verify(*data())
    print(counts["calls"], "calls reconciled by file and binding,", counts["events"],
          "function entries. All status and decision tables also agree.")
