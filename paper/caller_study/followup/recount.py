"""Offline verification and scoring for the preplanned GPU and follow-up groups.

Read each launch and terminal record in order. Do not repair a missing launch,
replay it or count an incomplete block as an independent trial.
"""
from collections import Counter
import argparse
import json
from pathlib import Path

from ..guard import check
from ..kaggle import audit
from ..ledger import read_lines
from ..transport import encode, file_hash, sha
from . import batches, bridge, gpu, pack, panel_results, placebo, recovery


def parse(result,alphabet):
    if result is None or result["finish"]!="stop":
        return None
    try:
        reply=json.loads(result["reply"])
    except (ValueError,RecursionError):
        return None
    return reply if reply in tuple(alphabet) else None


def parse_item(uid, result, alphabet):
    """Honor the specified response contract, also in the coverage report."""
    if uid.startswith("recovery-"):
        arm = uid.split("-", 2)[1]
        check(arm in recovery.LIMITS and alphabet == "AB", "recovery contract")
        return recovery._parse(result, arm)[1]
    return parse(result, alphabet)


def original(root,key):
    folder=root/key
    if not (folder/"outcome.json").exists():
        folder=root/"budget"/"outputs"/key
        if (folder/"choice").is_dir():
            folder=folder/"choice"
    return folder


def design(root,key):
    if key in ("seven","large"):
        spec=pack.manifest(key)
    else:
        record=json.loads((root/"budget"/"queue.json").read_text())["jobs"][key]
        seconds=record["seconds"]
        spec=(pack.manifest(key,seconds) if key in pack.GROUPS else batches.config(key,seconds))
        check(record["digest"]==sha(encode(spec)),"submitted inputs")
    if key in pack.GROUPS:
        ids=[uid for uid,_ in pack.assignments(spec["kind"])]
    else:
        _,kind,start,end,_=batches.JOBS[key]
        ids=batches.trials(kind)[0][start:end]
    check(sha(encode(ids))==spec["index"] and len(ids)==len(spec["inputs"]),"item order")
    return spec,ids


def verify_lane(folder,spec,ids,entry,machine,status):
    family=entry["family"]
    info=status["lanes"][family]
    meta=audit.read(folder/(family+".json"))
    check(meta["study"]==status["study"],"lane digest")
    profile=meta["profile"]
    audit.check_profile(entry,profile)
    check(profile["device"]==spec["assets"].index(entry)%min(len(machine["devices"]),2),"GPU")
    for j,(q,r) in enumerate(zip(spec["preflight"],meta["preflight"],strict=True)):
        audit.check_result(r["result"],profile,16)
        check(r["request"]==audit.request_hash(profile["reported"],q,"AB",
               (1043+j,0 if j%2==0 else .6,16)) and parse(r["result"],"AB") is not None,"warmup")
    prev=sha(encode(meta))
    data=folder/(family+".jsonl.gz")
    check(info["digest"]==file_hash(data) and info["starts"]==info["ends"]<=len(ids)
          and not info["offset"],"coverage or unknown start")
    stream=iter(read_lines(data))
    t=audit.date(machine["started"])
    answers={}
    raw={}
    counts=Counter()
    for n in range(1,info["starts"]+1):
        uid,r=ids[n-1],spec["inputs"][n-1]
        a,b=next(stream,None),next(stream,None)
        check(a and b,"incomplete launch")
        check(a==dict(i=n,utc=a["utc"],previous=prev,
            request=sha(encode(gpu.body(profile["reported"],r)))),"launch")
        result=b["result"]
        check(b==dict(start=sha(encode(a)),utc=b["utc"],result=result,error=b["error"]),"terminal")
        check(t<=audit.date(a["utc"])<=audit.date(b["utc"])<=audit.date(status["finished"]),"time")
        t=audit.date(b["utc"])
        prev=sha(encode(b))
        letter=parse_item(uid,result,r[1])
        answers[uid]=letter
        if uid.startswith(("format-","recovery-")):
            # Keep only the fields used for unconstrained scoring after auditing.
            raw[uid]=None if result is None else {k:result[k] for k in ("reply","finish")}
        if result is None:
            check(b["error"] and n==info["starts"],"transport failure")
            counts["failed"]+=1
        else:
            check(b["error"] is None,"result conflict")
            audit.check_result(result,profile,r[-1])
            prefix="fixed" if r[2] else "free"
            status_code="valid" if letter else "length" if result["finish"]=="length" else "invalid"
            counts[prefix+"_"+status_code]+=1
    check(next(stream,None) is None and len(answers)-counts["failed"]==info["responses"],"tally")
    counts["unattempted"]=len(ids)-len(answers)
    return answers,raw,dict(counts)


def verify(root,key):
    spec,ids=design(root,key)
    folder=original(root,key)
    result=audit.read(folder/"outcome.json")
    machine=audit.read(folder/"machine.json")
    check(sha(encode(spec))==machine["study"]==result["study"],"study identity")
    check(1<=len(machine["devices"])<=2 and machine["system"]=="Linux" and
          machine["architecture"]=="x86_64","hardware")
    check(set(result["lanes"])<=set(spec["offsets"]),"unknown model")
    complete=(set(result["lanes"])==set(spec["offsets"]) and not result["errors"] and
              all(i["responses"]==len(ids) for i in result["lanes"].values()))
    check(complete==result["complete"],"completion status")
    for entry in spec["assets"]:
        f=entry["family"]
        if f in result["lanes"]:
            yield f,verify_lane(folder,spec,ids,entry,machine,result)
        else:
            yield f,({},{},{"unattempted":len(ids)})


def analyze(root,keys,*,diagnostics=None):
    # Memory grows with the compact response subset, not the complete ledgers.
    baseline={}
    raw={}
    treatments={}
    unrestricted={}
    report={"models":{},"groups":{}}
    for key in keys:
        delivery=report["groups"][key]={}
        for family,(answers,outputs,counts) in verify(root,key):
            print(key,family,counts,flush=True)
            delivery[family]=counts
            model=report["models"].setdefault(family,{})
            if key in pack.GROUPS:
                check(family not in baseline,"duplicate profile")
                baseline[family]={uid:v for uid,v in answers.items() if uid.startswith("aid-")}
                raw[family]=outputs
                model["panels"]=panel_results.summarize(answers)
                if diagnostics is not None:
                    model["block_detail"]=diagnostics.block_diagnostics(baseline[family])
                if key!="repeat":
                    old={uid:v for uid,v in answers.items() if uid.startswith(("R-","C-","B-"))}
                    model["bridge"]=bridge.summarize(old)
            elif key.startswith("length-"):
                bucket=unrestricted.setdefault(family,{})
                check(bucket.keys().isdisjoint(outputs),"duplicate length arm")
                bucket.update(outputs)
            elif key.startswith("prior-"):
                check(family not in treatments,"duplicate probability arm")
                treatments[family]=answers
            else:
                raise ValueError("unknown batch")
    for f,answers in treatments.items():
        check(f in baseline,"missing matched baseline for "+f)
        report["models"][f]["prior"]=placebo.summarize(answers,baseline[f])
    for f,outputs in unrestricted.items():
        check(f in raw,"missing format baseline for "+f)
        report["models"][f]["length"]=recovery.analyze(outputs,raw[f])
        if diagnostics is not None:
            report["models"][f]["paired_format"]=diagnostics.recovery_diagnostics(outputs,raw[f])
    if "seven" in report["groups"]:
        p=[report["models"][f]["panels"]["primary"] for f in ("a7","c7")]
        report["prediction"]=("supported" if all(r["control_pass"] and r["min_net"]>0 for r in p)
            else "not met" if any(not r["control_possible"] or r["max_net"]<=0 for r in p)
            else "unresolved")
    return report


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("keys",nargs="*",choices=None)
    args=parser.parse_args()
    candidates=["seven","large","small","repeat",*batches.JOBS]
    keys=args.keys or [k for k in candidates if (original(args.root,k)/"outcome.json").is_file()]
    check(keys and set(keys)<=set(candidates) and len(keys)==len(set(keys)),"batch selection")
    report=analyze(args.root,keys)
    print("Follow-up comparison",report.get("prediction","not requested"))
    dest=args.root/"offline-results.json"
    dest.with_suffix(".tmp").write_bytes(encode(report)+b"\n")
    dest.with_suffix(".tmp").replace(dest)
