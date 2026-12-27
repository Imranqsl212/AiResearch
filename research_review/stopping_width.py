"""SYNTHETIC DATA. Joint interruption and capacity arithmetic for A-KG.

No study codes, records, targets or host credentials. No prediction of throughput.
By default read only the local plans. --here reads available bytes once.
"""
import argparse
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/"v2"))
import frame
sys.path.pop(0)
TAG="SYNTHETIC DATA"
GIB=2**30
EXAMPLES=((240,180),(225,180),(225,240),(234,235),(237,235),(238,235),
          (240,235),(234,236),(240,236),(240,240))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def limits():
    design=json.loads((HERE/"v2/design.json").read_bytes())
    profile=design["profile_target"]
    cap=design["ceilings"]
    release=json.loads((HERE.parent/"paper/xq6eu_tse/evidence/ollama_source.json").read_bytes())["release"]
    asset=release["asset"]
    require(release["tag"]=="v"+profile["profile"]["version"] and
            asset["digest"]=="sha256:"+profile["linux_amd64_archive_sha256"],"engine")
    parts=profile["model_parts"]
    require([x["digest"] for x in parts]==profile["profile"]["layers"]
            and len(set(x["digest"] for x in parts))==len(parts),"model parts")
    require(len(design["roster"])==cap["selected"]==len(frame.FRAME)==30 and
            8*cap["selected"]==cap["requests"]==cap["test_invocations"],"schedule")
    require(frame.protocol.oracles.ORDER==("previous","merged","merged","previous"),"repeat order")
    return cap,sum(x["size"] for x in parts),asset["size"]


def cost(cap,model,archive,*,free=None):
    require(free is None or type(free) is int and free>=0,"free bytes")
    source=cap["retained_source_gib"]*GIB
    tests=cap["retained_test_gib"]*GIB
    total=source+tests+model+archive
    record=dict(model_layers=model,compressed_engine=archive,source_limit=source,
                test_limit=tests,coexisting_scenario=total,
                source_mean_at_full_attempts=F(source,cap["http_requests"]),
                test_mean_at_full_schedule=F(tests,cap["test_invocations"]))
    if free is not None:
        record.update(available_now=free,margin_before_extras=free-total)
    return record


def prior_average(total_seconds, reserve, slot, planned):
    """Average for the first planned-1 positions if the last slot is reserved."""
    require(all(type(x) is int and x>=0 for x in (total_seconds,reserve,slot,planned))
            and slot>0 and planned>1,"time inputs")
    return F(total_seconds-reserve-slot,planned-1) if total_seconds>=reserve+slot else None


def units(a,b,verdicts):
    """Worst width for one repository, measured in quarters of unit loss."""
    require(type(a) is int and 0<=a<=4 and type(b) is int and 0<=b<=4 and
            type(verdicts) is int and 0<=verdicts<=2,"counts")
    return (8,8-min(a,b),8-a-b)[verdicts]


def groups(secondary, executions):
    require(type(secondary) is tuple and len(secondary)<=30 and
            all(type(v) is bool for v in secondary),"fixed structural pattern")
    require(type(executions) is int and 0<=executions<=4*(len(secondary)+sum(secondary)),
            "test prefix")
    counts=[0,0,0]
    for flag in secondary:
        counts[2 if executions>=4 else int(executions==3)]+=1
        executions-=4+4*flag
    return tuple(counts)


def envelope(secondary,answers,executions):
    """Minimum and maximum worst width across orders satisfying pair adjacency."""
    none,one,both=groups(secondary,executions)
    n=none+one+both
    require(type(answers) is int and 0<=answers<=8*n,"model prefix")
    if not n:
        return None
    most=min(answers,8*both)+min(8*one,max(0,answers-8*both))//2
    rest=max(0,answers-8*none)
    least=min(8*one,rest)//2+max(0,rest-8*one)
    return F(25*(8*n-most),n),F(25*(8*n-least),n)


@lru_cache(maxsize=4)
def synthetic_schedule(secondary):
    """Arbitrary fabricated codes fixed by the index. No search over seeds."""
    groups(secondary,0)
    codes={repo:(sha256(f"{TAG}|A-KG|position {i}".encode()).hexdigest()[:32],flag)
           for i,(repo,flag) in enumerate(zip(frame.FRAME,secondary))}
    model,tests=frame.schedule(codes)
    return tuple(v[0] for v in codes.values()),tuple(model),tuple(tests)


def fixed(secondary,answers,executions):
    """Independently count the actual ordered slots in the synthetic schedule."""
    bounds=envelope(secondary,answers,executions)
    if bounds is None:
        return None
    codes,model,tests=synthetic_schedule(secondary)
    arms=Counter(uid.rsplit(".",1)[0] for uid in model[:answers])
    visits=Counter(uid.split(".")[0] for uid in tests[:executions] if ".primary." in uid)
    value=0
    for code in codes:
        a,b=arms[code+".withheld"],arms[code+".shown"]
        require(abs(a-b)<=1,"unpaired prefix")
        value+=units(a,b,(0,0,0,1,2)[visits[code]])
    result=F(25*value,len(codes))
    require(bounds[0]<=result<=bounds[1],"order envelope")
    return result


def report(here=False):
    cap,model,archive=limits()
    budget=cap["accelerator_hours"]*3600
    per=cap["seconds_per_request"]
    n=cap["selected"]
    secondary=(True,)*n
    reserve=15*60
    times=dict(model_seconds=budget,illustrative_reserve=reserve,max_seconds=per,
               slots_if_each_at_cap=(budget-reserve)//per,
               full_mean_seconds=F(budget-reserve,cap["requests"]),
               preceding_mean_seconds=prior_average(budget,reserve,per,cap["requests"]),
               test_extra_per_slot=F(cap["test_hours"]*3600,cap["test_invocations"])-cap["seconds_per_test"])
    rows=[]
    for q,t in EXAMPLES:
        lo,hi=envelope(secondary,q,t)
        none,one,both=groups(secondary,t)
        rows.append(dict(answers=q,tests=t,both=both,one=one,neither=none,
                         smallest_max_pp=lo,fixture_max_pp=fixed(secondary,q,t),largest_max_pp=hi))
    return dict(domain=TAG,planning_only=True,storage_bytes=cost(cap,model,archive,
                free=shutil.disk_usage(HERE).free if here else None),times=times,examples=rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--here",action="store_true",help="read current project volume space, never reserve or delete")
    print(json.dumps(report(parser.parse_args().here),default=str,sort_keys=True,indent=2))
