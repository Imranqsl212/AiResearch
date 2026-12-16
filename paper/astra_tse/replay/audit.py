"""Package and verify process-isolated call receipts without loading distribution code."""
from argparse import ArgumentParser
from collections import Counter
from datetime import datetime
from gzip import GzipFile
import gzip
from io import BytesIO
import json
from pathlib import Path

from paper.astra_next.record import check, dump, obj_hash
from ..analysis.produce import json_bytes, csv_bytes
from ..analysis import callers
from .collect import entries, read, request
from .plan import HERE, PANEL, SIDES, expected

RESULTS = HERE.parent/"results"
SAVED = HERE/"calls.jsonl.gz"
DETAIL = RESULTS/"fresh.csv"
TOTALS = RESULTS/"fresh.json"


def raw_pairs(folder, rows):
    pairs = []
    for pos in range(1,len(rows)+1):
        a,b = entries(folder,pos)
        if not a.exists():
            check(not b.exists(), "finish without start")
            break
        pairs.append([read(a), read(b) if b.exists() else None])
        if not b.exists():
            break
    check(len(list(folder.glob("*-start.json"))) == len(pairs) and
          len(list(folder.glob("*-end.json"))) == sum(bool(b) for _,b in pairs), "noncontiguous calls")
    return pairs


def pack(pairs):
    out = BytesIO()
    raw = "".join(dump(v)+"\n" for v in pairs).encode("utf-8")
    with GzipFile(mode="wb", fileobj=out, filename="", mtime=0) as handle:
        handle.write(raw)
    return out.getvalue()


def load(path=SAVED):
    raw = gzip.decompress(path.read_bytes())
    rows = [json.loads(line) for line in raw.splitlines()]
    check("".join(dump(v)+"\n" for v in rows).encode("utf-8") == raw, "saved call encoding")
    return rows


def compare(pairs):
    design, plan = expected()
    check(0 < len(pairs) <= len(plan), "attempts")
    cases, files, _, before = callers.inputs()
    link = obj_hash(design)
    previous = None
    details = []
    after = {}
    for index, (a,b) in enumerate(pairs):
        t = plan[index]
        package, variant = t["project"], t["variant"]
        now = datetime.fromisoformat(a["utc"])
        check(a == dict(task=t, previous=link, utc=a["utc"], request=obj_hash(request(cases[package],t))),
              "changed design")
        check(now.utcoffset().total_seconds() == 0 and (not previous or now >= previous),
              "overlapping dispatch")
        if not b:
            check(index == len(pairs)-1 and b is None, "last start")
            break
        previous = datetime.fromisoformat(b["utc"])
        check(now < previous and previous.utcoffset().total_seconds() == 0 and
              b["start"] == obj_hash(a), "receipt mismatch")
        metrics = b["usage"]
        check(set(metrics) == {"cpu","wall","peak_kib"} and 0 < metrics["peak_kib"] < 128*1024 and
              0 <= metrics["cpu"] and metrics["wall"] > 0, "resource record")
        link = obj_hash(b)
        old = before[package][variant]["calls"][t["slot"]]
        call = b["call"]
        check(set(call) == set(old) and
              all(dump(t[k]) == dump(call[k]) for k in ("probe","choice")), "observation address")
        entry = after.setdefault(package,{}).setdefault(variant, dict(
            tree=t["tree"], target=t["target"], calls=[]))
        check(len(entry["calls"]) == t["slot"], "call order")
        entry["calls"].append(call)
        typed = dump(call["seen"]) == dump(old["seen"])
        obs = dump(call["observation"]) == dump(old["observation"])
        same = dump(call) == dump(old)
        check(same == (typed and obs), "reproduction endpoint")
        details.append(dict(position=index+1, project=package, case=t["case"], variant=variant,
            probe=t["probe"], setting="omit" if t["choice"] is None else SIDES[t["choice"]],
            reached=bool(call["seen"]), seen=len(call["seen"]), kind=call["observation"][0],
            trace_equal=typed, result_equal=obs, joint_equal=same,
            old_digest=obj_hash(old), new_digest=obj_hash(call)))

    packages, changes = {}, []
    for name in PANEL:
        observed = [d for d in details if d["project"] == name]
        values = dict(completed=len(observed), matched=sum(d["joint_equal"] for d in observed),
                      reached=sum(d["reached"] for d in observed),
                      observations=sum(d["result_equal"] for d in observed),
                      traces=sum(d["trace_equal"] for d in observed))
        if len(observed) == 24:
            old = callers.verify_calls(cases[name], files[name], before[name])
            fresh = callers.verify_calls(cases[name], files[name], after[name])
            status = []
            for probe in (0,1):
                for side in (0,1):
                    earlier = callers.classify(old,probe,name,side)
                    later = callers.classify(fresh,probe,name,side)
                    if dump(earlier) != dump(later):
                        changes.append(dict(earlier=earlier, later=later))
                    if side == 0:
                        status.append(later["status"])
            values["status"] = status
        packages[name] = values
    completed = len(details)
    matched = sum(r["joint_equal"] for r in details)
    groups = [row for row in packages.values() if row["completed"] == 24]
    metrics = [b["usage"] for a,b in pairs if b]
    result = dict(design=obj_hash(design), planned=len(plan), completed=completed,
                  unresolved=len(pairs)-completed, unstarted=len(plan)-len(pairs),
                  first=pairs[0][0]["utc"], last=pairs[-1][1]["utc"] if pairs[-1][1] else pairs[-1][0]["utc"],
                  last_response=link, exact=matched, bounds=[matched,matched+len(plan)-completed],
                  same_result=sum(r["result_equal"] for r in details),
                  same_trace=sum(r["trace_equal"] for r in details),
                  per_package=packages, complete_packages=len(groups),
                  identical_packages=sum(v["matched"] == 24 for v in groups),
                  input_status=dict(Counter(key for v in groups for key in v["status"])),
                  compared_directions=len(groups)*4, changes=changes,
                  cpu_with_monitor=round(sum(v["cpu"] for v in metrics),4),
                  peak_worker_kib=max((v["peak_kib"] for v in metrics),default=0))
    return result, details


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--folder",type=Path, help="directory with the original process logs")
    p.add_argument("--seal",action="store_true",help="create the delivery files once")
    args = p.parse_args()
    if args.seal and args.folder is None:
        p.error("--seal needs a directory of receipts")
    pairs = raw_pairs(args.folder,expected()[1]) if args.folder else load()
    summary, rows = compare(pairs)
    compiled = {TOTALS:json_bytes(summary), DETAIL:csv_bytes(rows)}
    if args.seal:
        from paper.astra_next.record import create
        check(not any(x.exists() for x in (SAVED,*compiled)), "delivery files already exist")
        create(SAVED, pack(pairs))
        for path,data in compiled.items():
            create(path,data)
    if args.seal or not args.folder:
        check(pairs == load() and all(k.read_bytes() == b for k,b in compiled.items()),
              "delivery files disagree")
    keys = ("completed","unresolved","unstarted","exact","same_result","same_trace","bounds",
            "identical_packages","input_status","cpu_with_monitor","peak_worker_kib")
    print(json.dumps({k:summary[k] for k in keys}, sort_keys=True))
    print(summary["compared_directions"], "directions assessed for changes, including failures.",
          len(summary["changes"]), "differences.")


if __name__ == "__main__":
    main()
