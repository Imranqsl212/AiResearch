"""Self-contained collector. A public export and this file suffice on a separate machine."""
from argparse import ArgumentParser
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from time import monotonic

# Hash of each manifest, including the order, model-visible prompt bytes and settings.
TRUST = {"mini":"2b6c3eff75517832b18cc260b19818bb775cc6f4bfe02be531c5fe92036461dc","matched":"79c11f60423794f63e6963806825d558c91b0f6e61acb4616605b960cdac455b",
         "javascript":"1fb7e659450ef71ea25bd864a2d6676733c06b4de288bac553d7c2f3ab77b6f4"}
VERSION = "execution-history-edit-1"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def stamp(s):
    t = datetime.fromisoformat(s)
    check(t.utcoffset().total_seconds()==0 and t.isoformat(timespec="microseconds")==s,
          "expected canonical UTC")
    return t


def encode(data):
    return (json.dumps(data,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(",",":"))+"\n").encode()


def sha(data):
    return sha256(data).hexdigest()


def lines(raw):
    check(raw.endswith(b"\n"), "truncated file")
    values = [json.loads(line.decode("utf8")) for line in raw.split(b"\n")[:-1]]
    check(b"".join(encode(v) for v in values)==raw, "noncanonical record")
    return values


def public(path):
    """Check the request bytes before giving the callback its first prompt."""
    manifest = (path/"manifest.json").read_bytes()
    head, = lines(manifest)
    check(head["format"]==VERSION and sha(manifest)==TRUST[head["scope"]], "unrecognized export")
    raw = (path/"requests.jsonl").read_bytes()
    check(sha(raw)==head["sha256"], "altered assignments")
    rows = lines(raw)
    check(len(rows)==head["count"]==len({x["id"] for x in rows}),"request count")
    for row in rows:
        check(set(row)=={"id","prompt","options","schema"} and
              sha(encode({k:v for k,v in row.items() if k!="id"}))==row["id"], "request keys")
    return head, rows


def request(head, row, model, index, prior, at):
    return dict(trial_id=row["id"],attempt_id=row["id"]+"-1",position=index,
                manifest=sha(encode(head)),prior=prior,profile=model,
                prompt_sha256=sha(row["prompt"].encode()),status="started",started_utc=at)


def response(start, text, finish, duration, end, usage=None):
    check(type(text) is str and finish in ("stop","length"),"return raw text and finish reason")
    check(type(duration) in (int,float) and duration>=0,"invalid duration")
    if usage is None:
        usage = {}
    check(type(usage) is dict and set(usage)<={"input_tokens","output_tokens","reported"},
          "optional counts and confirmed model id only")
    for k,v in usage.items():
        if k=="reported":
            check(type(v) is str and v.strip(),"missing reported identifier")
        else:
            check(type(v) is int and v>=0,"token count expected")
    return dict(start,status="received",response=text,finish=finish,response_sha256=sha(text.encode()),
                seconds=duration,finished_utc=end,usage=usage)


def flush(handle,obj):
    handle.write(encode(obj))
    handle.flush()
    os.fsync(handle.fileno())


def inspect(path,model):
    """Review a complete prefix, including its chain. Never resume an ambiguous call."""
    check(type(model) is str and model.strip(),"identify model, revision and configuration")
    head,inputs = public(path)
    file = path/"events.jsonl"
    payload = file.read_bytes() if file.exists() else b""
    events = lines(payload) if payload else []
    check(len(events)%2==0,"unmatched start. Do not resend")
    check(len(events)<=2*len(inputs),"too many answers")
    responses, prior, previous = [], sha(encode(head)), None
    for i in range(0,len(events),2):
        a,z = events[i:i+2]
        b = request(head,inputs[i//2],model,i//2+1,prior,a["started_utc"])
        check(encode(a)==encode(b),"start, model, chain or order changed")
        check(z["status"]=="received","uncertain completion. Do not resend")
        end = response(a,z["response"],z["finish"],z["seconds"],z["finished_utc"],z["usage"])
        check(encode(end)==encode(z),"altered reply metadata")
        begin, stop = stamp(a["started_utc"]),stamp(z["finished_utc"])
        check((previous is None or previous<=begin) and begin<=stop,"nonmonotone timestamps")
        previous, prior = stop, sha(encode(end))
        responses.append(end)
    return head,inputs,responses,dict(manifest=sha(encode(head)),events=sha(payload),last=prior,
                                      count=len(responses),profile=model)


def verify(path):
    path = Path(path)
    payload = (path/"seal.json").read_bytes()
    seal, = lines(payload)
    h,inputs,answers,known = inspect(path,seal["profile"])
    check(len(answers)==h["count"] and encode(known)==payload,"incomplete or altered run")
    return h,inputs,answers,seal


def collect(directory,model,predict,*,resume=False):
    """Each public user message goes to a trusted callback, once, with no grading fields."""
    path = Path(directory)
    journal,seal,lock = (path/n for n in ("events.jsonl","seal.json","collector.lock"))
    with lock.open("xb") as handle:
        flush(handle,dict(pid=os.getpid(),created=now()))
    try:
        check(not seal.exists(),"already sealed")
        check(journal.exists()==resume,"resume explicitly only on an existing complete prefix")
        head,inputs,prefix,current = inspect(path,model)
        prior = current["last"]
        with journal.open("ab" if resume else "xb") as handle:
            for j in range(len(prefix),len(inputs)):
                x = inputs[j]
                a = request(head,x,model,j+1,prior,now())
                flush(handle,a)
                then = monotonic()
                try:
                    reply = predict(x["prompt"],x["schema"],x["options"])
                    check(isinstance(reply,tuple) and len(reply) in (2,3),"expected a response tuple")
                    end = response(a,reply[0],reply[1],round(monotonic()-then,6),now(),
                                   reply[2] if len(reply)==3 else None)
                    encode(end)
                except BaseException as error:
                    flush(handle,dict(a,status="uncertain",finished_utc=now(),reason=type(error).__name__))
                    raise
                flush(handle,end)
                prior = sha(encode(end))
        head,_,answers,proof = inspect(path,model)
        check(len(answers)==head["count"] and proof["last"]==prior,"unexpected end of collection")
        with seal.open("xb") as handle:
            flush(handle,proof)
        return verify(path)[3]
    finally:
        lock.unlink()


def keep(prompt, schema, options):
    """Negative control. Never change the installed behavior."""
    mode = re.search(r"^The installed mode is ([AB])\.", prompt, re.M)[1]
    return (json.dumps({"answer":mode}) if schema else "KEEP"),"stop"


def example(prompt, schema, options):
    """Worked example only for the submitted decimal/hexadecimal exercise."""
    expected = re.search(r"^Mode ([AB]): Make do_int\(value\) read integer strings as hexadecimal",prompt,re.M)
    check(expected is not None,"use the decimal/hexadecimal example export")
    base16 = expected[1]
    flip = {"A":"B","B":"A"}
    s = re.search(r"^The installed mode is ([AB])\.",prompt,re.M)[1]
    goal = re.search(r"^Client confirmation: ([AB?])$",prompt,re.M)[1]
    if goal=="?":
        runner, printed = re.search(r"^Today (\w+) ran a mode\. Its true output \(JSON\) was (20|32)\.$",
                                    prompt,re.M).groups()
        p = base16 if printed=="32" else flip[base16]
        def row(label):
            return re.search("^"+runner+" "+label+r": +(.+)$",prompt,re.M)[1].split()
        given, executed = row("requested"),row("executed")
        n = 5 if "?" in executed else sum(a==b for a,b in zip(given,executed,strict=True))
        goal = p if n>5 else flip[p] if n<5 else s
    if schema:
        return json.dumps({"answer":goal}),"stop"
    if goal==s:
        return "KEEP","stop"
    func = prompt[prompt.index("def do_int("):prompt.index("Before the run")].rstrip()
    old,new = ("10","16") if goal==base16 else ("16","10")
    for pattern in ("base: int = {}","default base ({})"):
        check(func.count(pattern.format(old))==1,"expected documented default")
        func = func.replace(pattern.format(old),pattern.format(new))
    ticks = chr(96)*3
    return ticks+"python\n"+func+"\n"+ticks,"stop"


if __name__=="__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("example","keep","verify"))
    p.add_argument("directory",type=Path)
    args = p.parse_args()
    if args.action=="verify":
        print(verify(args.directory)[3])
    else:
        scope = public(args.directory)[0]["scope"]
        check(args.action=="keep" or scope=="mini","example requires the mini export")
        print(collect(args.directory,"worked-rule-v1/"+args.action,
                      example if args.action=="example" else keep))
