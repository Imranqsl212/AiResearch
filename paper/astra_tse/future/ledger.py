"""Validate plans and append-only single-attempt records. No transport or automatic retry."""
from collections import Counter
from datetime import datetime, timezone
import json
import re

from .schedule import OPTIONS, canonical, digest, rank, require, roster
from .grade import decode, score

VERSION = "caller-pilot-1"
STATUSES = ("returned","failed","unknown")
ERRORS = ("transport","host_limit","timeout","context","refused","provider","interrupted","invalid_envelope")
PROFILE_KEYS = {"family","requested_model","weights_sha256","runner_version","template_sha256",
                "tokenizer_sha256","effort"}
RECORD_KEYS = {"attempt_id","trial_id","profile_sha256","status","started_utc","ended_utc",
               "input_tokens","output_tokens","reply","reply_sha256","request_sha256",
               "prompt_sha256","returned_model","error","retry","source","version"}


def duplicates(pairs):
    result = {}
    for k,v in pairs:
        require(k not in result,"duplicate JSON field")
        result[k] = v
    return result


def strict(text):
    return json.loads(text,object_pairs_hook=duplicates,
                      parse_constant=lambda x:require(False,"non-finite number"))


def report_time(value):
    require(type(value) is str and value.endswith("Z") and "T" in value,"UTC timestamp required")
    stamp = datetime.fromisoformat(value)
    require(stamp.tzinfo==timezone.utc,"UTC offset")
    return stamp


def name(value):
    return type(value) is str and re.fullmatch(r"[A-Za-z0-9.][A-Za-z0-9._:@+/-]{0,159}",value)


def configure(obj):
    require(type(obj) is dict and set(obj)=={"profiles","source"},"profile plan fields")
    require(obj["source"] in ("observed","simulated"),"unknown data source")
    profiles = obj["profiles"]
    require(type(profiles) is list and len(profiles)==2,"two profiles required")
    for p in profiles:
        require(type(p) is dict and set(p)==PROFILE_KEYS and all(map(name,p.values())),"profile fields")
        for key in ("weights_sha256","template_sha256","tokenizer_sha256"):
            require(re.fullmatch("[0-9a-f]{64}",p[key]) is not None,"profile digest")
    for key in ("family","weights_sha256"):
        require(len({p[key].casefold() for p in profiles})==2,"use two distinct "+key)
    if obj["source"]=="observed":
        require(all(not p["family"].startswith("fixture-") and not p["runner_version"].startswith("example-")
                    and all(len(set(v))>=8 for k,v in p.items() if k.endswith("sha256")) for p in profiles),
                "simulated profile in observed plan")
    return {digest(canonical(p)):p for p in profiles}


def issue(public,profile_hash,source):
    request = {k:public[k] for k in ("prompt","options","schema")}
    request_hash = digest(canonical(request))
    trial = public["trial_id"]
    attempt = rank(VERSION,source,profile_hash,trial,request_hash)[:32]
    return dict(version=VERSION,trial_id=trial,attempt_id=attempt,profile_sha256=profile_hash,
                prompt_sha256=public["prompt_sha256"],request_sha256=request_hash,
                source=source,retry=False,request=request)


def jobs(obj):
    hashes = sorted(configure(obj))
    for _,_,packet in roster():
        order = sorted(hashes,key=lambda p:rank("profiles",p,packet["trial_id"]))
        for h in order:
            yield issue(packet,h,obj["source"])


def validate(row,job):
    require(type(row) is dict and set(row)==RECORD_KEYS,"record schema")
    require(row["retry"] is False and row["status"] in STATUSES,"unexpected status or retry")
    for key in job:
        if key!="request":
            require(row[key]==job[key],"identity or request mismatch at "+key)
    require(report_time(row["started_utc"])<=report_time(row["ended_utc"]),"negative latency")
    model = row["returned_model"]
    require(model is None or name(model),"returned model format")
    for field in ("input_tokens","output_tokens"):
        value = row[field]
        require(value is None or (type(value) is int and 0<=value<=10**8),"usage format")
    reply = row["reply"]
    if row["status"]=="returned":
        require(row["error"] is None and type(reply) is str and len(reply.encode())<=8192,
                "raw reply required")
        require(digest(reply)==row["reply_sha256"],"corrupt reply")
    else:
        require(reply is None and row["reply_sha256"] is None and row["error"] in ERRORS,
                "failed or unresolved request must record one reason")


def recount(obj,rows):
    profiles = configure(obj)
    expected = {j["attempt_id"]:(i,j) for i,j in enumerate(jobs(obj))}
    require(len(expected)==5936,"job count")
    seen = set()
    spans = []
    actual = {p:{} for p in profiles}
    counts = {p:Counter() for p in profiles}
    versions = {p:Counter() for p in profiles}
    for row in rows:
        require(type(row) is dict and type(row.get("attempt_id")) is str,"missing attempt")
        aid = row["attempt_id"]
        require(aid in expected and aid not in seen,"duplicate or unassigned attempt")
        seen.add(aid)
        i,job = expected[aid]
        validate(row,job)
        start,stop = map(report_time,(row["started_utc"],row["ended_utc"]))
        spans.append((start,i,stop))
        h = row["profile_sha256"]
        stats = counts[h]
        stats[row["status"]] += 1
        stats["total_wall_ms"] += round((stop-start).total_seconds()*1000)
        for key in ("input_tokens","output_tokens"):
            if row[key] is None:
                stats["unknown_"+key] += 1
            else:
                stats[key] += row[key]
        n,m = row["input_tokens"],row["output_tokens"]
        if ((m is not None and m>OPTIONS["num_predict"]) or
            (n is not None and n+OPTIONS["num_predict"]>OPTIONS["num_ctx"])):
            stats["out_of_budget"] += 1
        if row["status"]=="returned":
            stats["unmatched_model"] += int(row["returned_model"]!=profiles[h]["requested_model"])
            versions[h][row["returned_model"] or "(not reported)"] += 1
            choices = job["request"]["schema"]["enum"]
            stats["invalid"] += int(decode(row["reply"],choices) is None)
            actual[h][row["trial_id"]] = row["reply"]
    spans.sort()
    order = all(i==idx and (idx==0 or spans[idx-1][2]<=start)
                for idx,(start,i,end) in enumerate(spans))
    report = {}
    for h in profiles:
        v = counts[h]
        stats = {k:v[k] for k in (*STATUSES,"invalid","out_of_budget","unmatched_model","total_wall_ms","input_tokens",
                                    "output_tokens","unknown_input_tokens","unknown_output_tokens")}
        stats["no_record"] = 2968 - sum(v[k] for k in STATUSES)
        report[h] = dict(profile=profiles[h],reported_model_ids=dict(versions[h]),
                         status=stats,results=score(actual[h]))
    complete = len(seen)==len(expected)
    control = all(r["results"]["passes_all_four_margins"] for r in report.values())
    valid = all(r["status"]["out_of_budget"]==r["status"]["unmatched_model"]==0
                and r["status"]["returned"]==2968
                and r["status"]["unknown_input_tokens"]==r["status"]["unknown_output_tokens"]==0
                for r in report.values())
    return dict(version=VERSION,source=obj["source"],records=len(seen),planned=len(expected),
                all_attempts_recorded=complete,serial_prefix=order,both_pass_controls=control,
                eligible_for_descriptive_comparison=(obj["source"]=="observed" and complete
                                                     and order and valid and control),
                profiles=report)
