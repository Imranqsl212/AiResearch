"""Cross the static evidence of literal use with all complete release series."""
from argparse import ArgumentParser
from collections import Counter
import csv
import json
import re

from .scan import HERE, TAGS, checksum, frame, name, require, serialize
from ..analysis.archive import COMPLETE
from ..analysis.produce import csv_bytes, json_bytes

OUT = HERE.parent/"results"
LEDGER = "d78cdde61aef162129ce46786f49b869ece8a138a8936e5c9dafa45a6859dd42"


def checked():
    raw = (HERE/"locations.jsonl").read_bytes()
    require(checksum(raw)==LEDGER,"changed location ledger")
    entries = [json.loads(line) for line in raw.splitlines()]
    order = [(c,s) for c in frame() for s in TAGS]
    require(len(entries)==len(order)==120 and serialize(entries)==raw,"coverage")
    for item,(site,side) in zip(entries,order,strict=True):
        require(item["case"]==site["id"] and item["project"]==site["project"] and item["side"]==side,
                "wrong package")
        require(item["archive"]==site[side]["sha256"] and item["terminal"]==name(site) and
                item["keyword"]==site["parameter"],"wrong archive or keyword")
        counts = item["files"]
        require(counts["tests"]==counts["parsed"]+counts["unparsed"]+counts["no_keyword_bytes"] and
                counts["unparsed"]==len(item["failures"]) and counts["parsed"]>=len(item["records"]),
                "test count")
        known = set()
        for m in item["failures"]+item["records"]:
            require(bool(re.fullmatch(r"[0-9a-f]{64}",m["sha256"])) and m["member"] not in known,
                    "member identity")
            known.add(m["member"])
            locations = set()
            for c in m.get("calls",[]):
                where = tuple(c["keyword"][:2])
                require(where not in locations and c["choice"] in ("old","new","other"),"duplicate call")
                locations.add(where)
                require(c["call"][:2]<=c["function"][:2]<c["function"][2:]<=list(where)<
                        c["argument"][:2]<c["argument"][2:]<=c["keyword"][2:]<=c["call"][2:],
                        "invalid coordinates")
    return entries


def choices(items):
    return Counter(c["choice"] for item in items for r in item["records"] for c in r["calls"])


def sets(items):
    files = sum((Counter(e["files"]) for e in items),Counter())
    vals = choices(items)
    got = [choices([v for v in items if v["case"]==c["id"]]) for c in frame()]
    return dict(rows=len(items),releases_with_tests=sum(bool(e["files"]["tests"]) for e in items),
                tests=files["tests"],no_bytes=files["no_keyword_bytes"],parsed=files["parsed"],
                failed=files["unparsed"],matched_files=sum(len(e["records"]) for e in items),
                calls=vals.total(),typed_old=vals["old"],typed_new=vals["new"],other=vals["other"],
                matches=sum(v.total()>0 for v in got),either=sum(v["old"]+v["new"]>0 for v in got),
                old_only=sum(v["old"]>0 and not v["new"] for v in got),
                new_only=sum(v["new"]>0 and not v["old"] for v in got),
                both=sum(bool(v["old"] and v["new"]) for v in got))


def by_site(entries):
    for site,a,b in zip(frame(),entries[::2],entries[1::2],strict=True):
        counts = choices([a,b])
        first,last = choices([a]),choices([b])
        yield dict(case=site["id"],project=site["project"],terminal=name(site),keyword=site["parameter"],
                   tests_old=a["files"]["tests"],tests_new=b["files"]["tests"],
                   old_in_old=first["old"],new_in_old=first["new"],old_in_new=last["old"],
                   new_in_new=last["new"],other=counts["other"],either=bool(counts["old"]+counts["new"]),
                   both=bool(counts["old"] and counts["new"]),
                   same_release=bool((first["old"] and first["new"]) or (last["old"] and last["new"])))


def model_table(groups):
    with (OUT/"projects.csv").open(encoding="utf-8",newline="") as f:
        data = list(csv.DictReader(f))
    out = {}
    for group,ids in groups.items():
        out[group] = {}
        for model in COMPLETE:
            summary = {}
            for task in ("direct","evidence"):
                rows = [r for r in data if r["series"]==model and r["case"] in ids and
                        r["task"]==task and r["scoring"]=="primary"]
                require(len(rows)==len(ids) and {r["case"] for r in rows}==ids,"incomplete response panel")
                summary[task] = dict(installed=len(rows),passes=sum(int(r["passed"]) for r in rows),
                                    replies=4*len(rows),hits=sum(int(r["hits"]) for r in rows),
                                    pairs=2*len(rows),same=sum(int(r["exact"]) for r in rows))
            out[group][model] = summary
    return out


def analysis():
    data = checked()
    sites = list(by_site(data))
    groups = {k:{r["case"] for r in sites if k=="all" or r[k]} for k in ("all","either","both")}
    groups["neither"] = groups["all"]-groups["either"]
    details = {k:sets(data if k=="pooled" else [e for e in data if e["side"]==k])
               for k in ("pooled",*TAGS)}
    details["same_release"] = sum(r["same_release"] for r in sites)
    details["packages_with_tests"] = sum((r["tests_old"]+r["tests_new"])>0 for r in sites)
    details["packages_both_suites"] = sum(bool(r["tests_old"] and r["tests_new"]) for r in sites)
    details["selection"] = {k:sorted(v) for k,v in groups.items()}
    details["series"] = model_table(groups)
    with (OUT/"projects.csv").open(encoding="utf-8",newline="") as fp:
        qualified = {(r["series"],r["case"]) for r in csv.DictReader(fp)
                     if r["task"]=="direct" and r["scoring"]=="primary" and r["passed"]=="1"}
    for cohort in ("either","neither","both","all"):
        letters = {k for k in groups[cohort] if ("pickrelease_t",k) in qualified}
        literals = {k for k in groups[cohort] if ("release_t",k) in qualified}
        details.setdefault("qwen_concordance",{})[cohort] = dict(
            both=sorted(letters&literals),letter_only=sorted(letters-literals),
            literal_only=sorted(literals-letters),neither=sorted(groups[cohort]-letters-literals))
    return sites,details


def main():
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    args=cli.parse_args()
    sites,summary=analysis()
    for f,raw in (("test_usage.csv",csv_bytes(sites)),("test_usage.json",json_bytes(summary))):
        output = OUT/f
        if args.write:
            output.write_bytes(raw)
        require(output.read_bytes()==raw,"regenerate "+f)
    print("Checked distributed tests",summary["pooled"])


if __name__=="__main__":
    main()
