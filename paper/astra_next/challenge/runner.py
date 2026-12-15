"""One new private draw at a time. Replay saved scores without a model."""
import secrets
from pathlib import Path

from .. import panel
from ..interfaces import parse
from ..lab.adapter import read_object, request_id
from ..record import append, check, create, digest, dump, obj_hash
from .design import TABLE, path, rule

WORDS = tuple(f"{word:010b}" for word in range(1024) if word.bit_count() in (4,6))


def context(task,start,producer):
    check(task in panel.TASKS and all(type(x) is int and x in (0,1) for x in (start,producer)),
          "unknown task, start or producer")
    return panel.context(panel.TASKS.index(task),start,producer)


def question(ctx,index):
    check(type(index) is int and 0<=index<len(WORDS),"private draw index")
    raw = panel.render(ctx,"both","raw",WORDS[index],5,None)
    return {k:raw[k] for k in ("prompt","schema","options")}


def target(ctx,index):
    producer = ctx["producer"]
    wanted = producer if WORDS[index].count("1")==6 else 1-producer
    return ctx["labels"][wanted]


def manifest(revision,depth,task,start,producer,kind):
    check(type(revision) is str and revision.strip() and kind in {"adapter","illustration"},
          "identify the tested rule and revision")
    n,k,s = rule(depth)
    ctx = context(task,start,producer)
    catalog = [(request_id(question(ctx,i)),target(ctx,i)) for i in range(len(WORDS))]
    check(len(set(item[0] for item in catalog))==len(WORDS)==420,"distinct histories")
    return dict(format="private-history-v1",kind=kind,revision=revision,
                depth=depth,n=n,k=k,s=s,task=task,start=start,producer=producer,
                catalog_sha256=obj_hash(catalog),bounds_sha256=digest(TABLE.read_bytes()))


def begin(previous,i,index,request):
    return dict(status="started",previous=previous,trial=i,draw=index,
                request_sha256=request_id(request))


def receive(start,response,finish):
    check(type(response) is str and finish in ("length","stop"),"invalid transport")
    return dict(status="received",previous=obj_hash(start),trial=start["trial"],
                response=response,finish=finish)


def mark(ctx,index,end):
    return parse(end)==target(ctx,index)


def seal(h,events,scores):
    outcome = path(scores,rule(h["depth"]))
    check(outcome!="continue","incomplete challenge")
    return dict(header=obj_hash(h),events_sha256=digest(events),
                count=len(scores),hits=sum(scores),outcome=outcome)


def collect(directory,revision,predict,*,depth=8,task="totals",start=0,producer=0):
    """The trusted adapter gets only the public prompt, schema and options."""
    return _collect(directory,revision,predict,depth,task,start,producer,"adapter")


def _collect(directory,revision,predict,depth,task,start,producer,kind):
    h = manifest(revision,depth,task,start,producer,kind)
    dest = Path(directory)
    dest.mkdir(mode=0o700,parents=True,exist_ok=False)
    create(dest/"plan.json",dump(h)+"\n")
    previous = obj_hash(h)
    log = dest/"events.jsonl"
    create(log,"")
    scores = []
    ctx = context(task,start,producer)
    while path(scores,rule(depth))=="continue":
        index = secrets.randbelow(len(WORDS))
        request = question(ctx,index)
        first = begin(previous,len(scores)+1,index,request)
        append(log,first)
        result = predict(request["prompt"],request["schema"],request["options"])
        check(isinstance(result,tuple) and len(result)==2,"expected (response, finish)")
        last = receive(first,*result)
        append(log,last)
        scores.append(mark(ctx,index,last))
        previous = obj_hash(last)
    report = seal(h,log.read_bytes(),scores)
    create(dest/"result.json",dump(report)+"\n")
    return replay(dest)


def replay(directory):
    dest = Path(directory)
    raw = (dest/"plan.json").read_bytes()
    meta = read_object(raw)
    h = manifest(*(meta[key] for key in ("revision","depth","task","start","producer","kind")))
    check(raw==(dump(h)+"\n").encode(),"altered plan")
    ctx = context(h["task"],h["start"],h["producer"])
    previous = obj_hash(h)
    scores = []
    events = (dest/"events.jsonl").read_bytes()
    lines = events.splitlines(keepends=True)
    check(0<len(lines)<=2*h["n"] and len(lines)%2==0,"incomplete history or excess calls")
    for a,b in zip(lines[::2],lines[1::2],strict=True):
        first,last = read_object(a),read_object(b)
        index = first["draw"]
        wanted = begin(previous,len(scores)+1,index,question(ctx,index))
        check(a==(dump(wanted)+"\n").encode(),"changed question or sequence")
        answer = receive(first,last["response"],last["finish"])
        check(b==(dump(answer)+"\n").encode(),"changed receipt or sequence")
        scores.append(mark(ctx,index,answer))
        previous = obj_hash(answer)
    report = seal(h,events,scores)
    check((dest/"result.json").read_bytes()==(dump(report)+"\n").encode(),"changed report")
    return dict(kind=h["kind"],revision=h["revision"],depth=h["depth"],**report)


def example(directory,depth=8):
    """Worked example for one fixed context. Reads the entire active log."""
    def full(prompt,schema,options):
        check("Today Iris executed" in prompt and "true output was [0,2,1]" in prompt,
              "default illustration context")
        def row(part):
            return prompt.split("\nIris "+part+":",1)[1].splitlines()[0].split()
        matches = sum(a==b for a,b in zip(row("requested"),row("executed"),strict=True))
        return dump({"answer":"A" if matches==6 else "B"}),"stop"
    return _collect(directory,"literal ten-column demonstration",full,depth,"totals",0,0,"illustration")
