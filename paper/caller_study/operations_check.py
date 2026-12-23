"""Check launch conditions against private monitoring records before removing them.

Run locally after collection. Never publish the host telemetry. Only aggregated
counts are returned, with no identifiers or other applications' measurements.
"""
from collections import Counter, deque
from datetime import datetime as D
import json

from .guard import check, short_hold, short_critical
from .health import readings
from .ledger import LIVE, ARCHIVE, read_lines
from .transport import PRIVATE, COLD_FLOOR


def summarize(ledger, sessions, *, sealed=True):
    pending = deque()
    profiles, issues, stops = Counter(), Counter(), Counter()
    recent = deque(maxlen=10)
    last = last_reading = None
    gap_min,stale = None,0.
    for x in ledger:
        if x["event"]=="start":
            _,label,_ = x["key"].split(".",2)
            when = D.fromisoformat(x["utc"])
            if last:
                seconds = (when-last[0]).total_seconds()
                margin = seconds-last[1]
                if margin < -.005:
                    issues["rest"]+=1
                gap_min = min(gap_min,seconds) if gap_min is not None else seconds
            pending.append((when,label))
            profiles[label]+=1
            last = None
        elif x["result"] is not None:
            last = D.fromisoformat(x["utc"]),max(3,x["result"]["ms"]*.0015)
    started = len(pending)
    count = cold = sessions_read = peak = held = emergencies = 0
    disk = None
    def verify_prior():
        nonlocal stale,cold
        when, family = pending.popleft()
        if len(recent)<10:
            issues["insufficient_samples"]+=1
            return
        age = (when-recent[-1][0]).total_seconds()
        stale = max(stale,age)
        if age >= 3.25:
            issues["old_sample"]+=1
        if any(hold for t,hold,r in recent):
            issues["gate"]+=1
        if any(r["single"] for t,hold,r in recent):
            issues["single_call_mode"]+=1
        # Use a conservative cold-start definition for diagnostics. Last response
        # timing, runtime residency and loading checks also run in transport.py.
        if recent[-1][2]["own_rss_mib"]<100:
            cold+=1
            floor,pct = COLD_FLOOR[family]
            if any(r["free_inactive_mib"]<floor or r["available_pct"]<pct
                   for t,hold,r in list(recent)[-3:]):
                issues["cold_gate"]+=1
    for series in sessions:
        sessions_read+=1
        recent.clear()
        for row in series:
            t = D.fromisoformat(row["utc"])
            if last_reading is not None:
                check(t>=last_reading,"overlapping or reordered sessions")
            last_reading = t
            while pending and pending[0][0]<t:
                verify_prior()
            count+=1
            check(row["short"],"missing short mode")
            flags = set(row["hold"])
            check(set(short_hold(row))<=flags,"missing safety hold")
            if row["abort"]:
                stops[row["abort"].split("/")[0]]+=1
            if short_critical(row):
                emergencies+=1
                check(row["abort"],"critical state without stop")
            held+=int(bool(flags))
            peak=max(peak,row["own_rss_mib"])
            disk=min(disk,row["disk_free_mib"]) if disk is not None else row["disk_free_mib"]
            recent.append((t,flags or row["abort"],row))
        # The last event can fall just after the final sample of a terminated session.
        while pending and recent and (pending[0][0]-recent[-1][0]).total_seconds()<3.25:
            verify_prior()
    if sealed:
        check(not pending and count,"launch missing monitoring records")
    return dict(launches=started,profiles=dict(profiles),checked=started-len(pending),
                longest_sample_age_sec=round(stale,3),shortest_gap_sec=gap_min,
                sessions=sessions_read,samples=count,samples_on_hold=held,stops=dict(stops),
                critical_samples=emergencies,approximate_cold_starts=cold,
                minimum_disk_mib=disk,peak_server_group_rss_mib=peak,flags=dict(issues))


def check_current():
    files = sorted((PRIVATE/"checks").glob("response-*-health.jsonl"))
    source = ARCHIVE if ARCHIVE.exists() else LIVE
    return summarize(read_lines(source),(readings(f) for f in files),sealed=source==ARCHIVE)


if __name__=="__main__":
    report = check_current()
    print(json.dumps(report,indent=2,sort_keys=True))
    if report["flags"]:
        raise SystemExit("Read the monitoring flags before interpreting this report.")
