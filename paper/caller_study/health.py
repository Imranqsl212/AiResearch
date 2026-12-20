"""Local-only operational summary. This report is excluded from the research supplement."""
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
from .guard import check,critical,hold,short_critical,short_hold,single_capacity
from .transport import PRIVATE


def scan(files):
    by_type = {}
    for path in files:
        if not path.is_file():
            continue
        record = dict(n=0,start=None,stop=None,hold=Counter(),interrupted=None,
                      max_thermal=0,pressure_max=0,available_min=100,peak_model_rss_mib=0,
                      peak_own_cpu=0,peak_system_cpu=0,peak_paging_mib_s=0,
                      longest_green=0.0,last_green=0.0,emergencies=0,solo_eligible=0)
        single = 0
        for line in path.read_bytes().splitlines():
            s = json.loads(line)
            requested = short_hold(s) if s.get("short") else hold(s)
            check(set(requested).issubset(s["hold"]),"missing safety flag")
            single = single+1 if s.get("short") and single_capacity(s,s["hold"]) else 0
            if s.get("single"):
                check(single>=10 and path.name.startswith(("source-","isolated-")) and not s.get("abort"),
                      "insufficient reserve for a single call")
                record["solo_eligible"]+=1
            record["n"]+=1
            record["start"]=record["start"] or s["utc"]
            record["stop"]=s["utc"]
            record["hold"].update(s["hold"])
            record["max_thermal"]=max(record["max_thermal"],s["thermal"])
            record["pressure_max"]=max(record["pressure_max"],s["pressure"])
            record["available_min"]=min(record["available_min"],s["available_pct"])
            record["peak_model_rss_mib"]=max(record["peak_model_rss_mib"],s["own_rss_mib"])
            record["peak_own_cpu"]=max(record["peak_own_cpu"],s["own_cpu_pct"])
            record["peak_system_cpu"]=max(record["peak_system_cpu"],s["busy_pct"])
            record["peak_paging_mib_s"]=max(record["peak_paging_mib_s"],s["out_mib_s"])
            record["last_green"]=0 if s["hold"] or s.get("abort") else record["last_green"]+s["interval"]
            record["longest_green"]=max(record["last_green"],record["longest_green"])
            if critical(s) or s.get("short") and short_critical(s):
                record["emergencies"]+=1
            if s.get("abort"):
                record["interrupted"]=s["abort"]
        if record["n"]:
            by_type[path.name]=record
    return by_type


if __name__=="__main__":
    files = [*PRIVATE.glob("idle-*.jsonl"),*(PRIVATE/"checks").glob("*-health.jsonl"),
             *(PRIVATE/"preflight").glob("*-health.jsonl")]
    print(json.dumps(scan(sorted(files)),indent=2))
