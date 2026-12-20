"""Deterministic extra batches. Prepare files only. No network or scores."""
import argparse
from functools import lru_cache
from pathlib import Path

from ..guard import check
from ..transport import encode,sha
from ..preflight import texts
from . import gpu,pack,placebo,recovery

# Values: model IDs in GPU assignment order, task, start/end, wall time limit in seconds.
# The old group IDs are only used for their original rosters. A profile never receives the
# same follow-up item twice. Only the time budget can shrink.
JOBS={
    "other": (("m7","gr8"),"extended",0,20848,19000),
    "cross": (("mn","p4"),"extended",0,20848,24500),
    "prior-seven": (("a7","c7"),"prior",0,9600,8400),
    "prior-large": (("a14","c14"),"prior",0,9600,11200),
    "length-seven": (("a7","c7"),"length",0,5760,30500),
    "length-large-first": (("a14","c14"),"length",0,2880,23500),
    "length-large-second": (("a14","c14"),"length",2880,5760,23500),
}
EXTRA={"matched": ("a15","q"), "tiny": ("a05","c05"), "diverse": ("m7","gr8"),
       "twelve": ("mn","p4"), "compact": ("s","g","gr2")}
for tag,profiles in EXTRA.items():
    JOBS["prior-"+tag]=(profiles,"prior",0,9600,10800)
    JOBS["length-"+tag]=(profiles,"length",0,5760,29000)

@lru_cache(1)
def trials(kind):
    check(kind in ("extended","prior","length"),"unknown comparison")
    stream={"prior":placebo.jobs,"length":recovery.jobs,
            "extended":lambda:pack.assignments("extended")}[kind]()
    ids,rows=zip(*stream)
    check(len(ids)==len(set(ids))=={"extended":20848,"prior":9600,"length":5760}[kind],
          "duplicate id or coverage")
    for row in rows:
        check(not pack.REJECT.search(row[0]),"private text")
        gpu.body("model",row)
    return ids,rows

def config(key,seconds):
    profiles,kind,start,end,limit=JOBS[key]
    check(0<seconds<limit,"internal cap")
    if kind=="extended":
        return pack.manifest(key,seconds)
    ids,rows=trials(kind)
    models=pack.catalog()
    return dict(group=key,kind=kind,assets=[models[k] for k in profiles],inputs=rows[start:end],
                index=sha(encode(ids[start:end])),engine=pack.pack.ENGINE,binary=pack.audit.ENGINE,
                seconds=seconds,offsets=dict.fromkeys(profiles,0),preflight=list(texts()))

def prepare(key,seconds,user,folder):
    spec=config(key,seconds)
    print("Batch",key,len(spec["assets"]),"profiles of",len(spec["inputs"]),"index",spec["index"])
    pack.save(Path(folder),user,pack.runtime(),spec,"python-choices-"+key+"-b31d")
    return sha(encode(spec))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("key",choices=JOBS)
    p.add_argument("seconds",type=int)
    p.add_argument("user")
    p.add_argument("folder")
    args=p.parse_args()
    prepare(**vars(args))
