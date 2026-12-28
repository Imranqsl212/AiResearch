"""SYNTHETIC DATA. Offline challenge to the projection used by A-KG frame.reconcile.

Fixtures only. No acquisition, query, case source, identity lookup or exposure to
the study population. This module cannot establish availability, lawful access,
cache bypass or authenticity. Invented time offsets are seconds in the window.
"""
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import zlib

sys.path.insert(0,str(Path(__file__).resolve().parent))
from v2 import frame

TAG="SYNTHETIC DATA"
SLOTS=range(30)
LIMITS=(20_000,10*1024**3,14*86400)
PARTIAL="local incomplete response"
GLOB="global stop"
COMPLETE="two passes checked"
UNRESOLVED="inventory suspended"


class Gap(ValueError):
    """Unusable page. Do not treat it as an empty inventory."""


class Stop(RuntimeError):
    """No further attempt. Do not return any membership or effect."""


def need(condition,message):
    if not condition:
        raise Gap(message)


def coherent(condition,message):
    if not condition:
        raise Stop(message)


def wire(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":"),
                      allow_nan=False).encode()


def digest(body):
    return sha256(body).hexdigest()


def unique(fields):
    need(len(dict(fields))==len(fields),"duplicate field")
    return dict(fields)


def reject_constant(_):
    raise Gap("nonfinite JSON")


@dataclass(frozen=True)
class Reply:
    body: bytes
    status: int=200
    remaining: int=100
    retry_after: bool=False
    shared_failure: bool=False
    domain: str=TAG


@dataclass(frozen=True)
class Event:
    serial: int
    run: int
    round: int
    slot: int
    after: str | None
    start: int
    end: int
    reply: Reply


def fake(slot,rows=(),more=False,*,cursor=None,total=None):
    """Fabricate a minimal connection, including endCursor on a nonempty final page."""
    nodes=[{"id":f"fake:{slot}:{number}","number":number,"createdAt":t} for number,t in rows]
    if nodes and cursor is None:
        cursor=f"fake end:{slot}:{nodes[-1]['number']}"
    info=dict(endCursor=cursor,hasNextPage=more)
    link=dict(nodes=nodes,pageInfo=info,totalCount=len(nodes)+int(more) if total is None else total)
    repo=dict(id=f"fake repository:{slot}",databaseId=10_000+slot,isPrivate=False,pullRequests=link)
    return Reply(wire({"data":{"repository":repo}}))


def timestamp(s):
    need(type(s) is str and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?Z",s),
         "timestamp precision or zone")
    try:
        return datetime.fromisoformat(s)
    except ValueError as e:
        raise Gap("timestamp") from e


def envelope(reply):
    coherent(type(reply) is Reply and reply.domain==TAG and type(reply.body) is bytes and
             type(reply.status) is type(reply.remaining) is int and 0<=reply.status<600 and
             reply.remaining>=0 and
             type(reply.retry_after) is type(reply.shared_failure) is bool,
             "non-synthetic or untracked envelope")


def payload(reply):
    """The domain tag is a test boundary. Rate and common outages dominate local errors."""
    envelope(reply)
    coherent(not reply.shared_failure,"shared interface loss")
    coherent(reply.status not in (401,403,429) and not reply.retry_after and
             reply.remaining>0,"service or budget stop")
    need(reply.status==200,"no complete envelope")
    try:
        data=json.loads(reply.body.decode("utf8"),object_pairs_hook=unique,parse_constant=reject_constant)
    except (UnicodeError,json.JSONDecodeError,RecursionError) as e:
        raise Gap("response decoding") from e
    need(type(data) is dict,"response shape")
    if "errors" in data:
        errors=data["errors"]
        need(type(errors) is list and errors and all(type(e) is dict for e in errors),
             "unresolved error state")
        # Typed error names are synthetic classifications, not a GitHub wire specification.
        coherent(all(e.get("type")=="LOCAL" for e in errors),"unclassified or shared service error")
        raise Gap(PARTIAL)
    need(set(data)=={"data"} and type(data["data"]) is dict and
         set(data["data"])=={"repository"},"missing projection")
    return data["data"]["repository"]


def connection(slot,reply):
    repo=payload(reply)
    need(type(repo) is dict and set(repo)=={"id","databaseId","isPrivate","pullRequests"}
         and repo["id"]==f"fake repository:{slot}" and type(repo["databaseId"]) is int and
         repo["databaseId"]==10_000+slot and repo["isPrivate"] is False,"identity or visibility")
    link=repo["pullRequests"]
    need(type(link) is dict and set(link)=={"pageInfo","totalCount","nodes"},"connection")
    info,nodes,n=link["pageInfo"],link["nodes"],link["totalCount"]
    need(type(info) is dict and set(info)=={"hasNextPage","endCursor"} and
         type(n) is int and n>=0 and type(nodes) is list and len(nodes)<=100,"pagination")
    more,cursor=info["hasNextPage"],info["endCursor"]
    need(type(more) is bool and ((nodes and type(cursor) is str and
         cursor.startswith("fake end:")) or (not nodes and cursor is None and not more)),
         "cursor evidence")
    items=[]
    for node in nodes:
        need(type(node) is dict and set(node)=={"id","number","createdAt"} and
             type(node["number"]) is int and node["number"]>0 and type(node["id"]) is str and
             node["id"].startswith("fake:") and len(node["id"])>5,"incomplete node")
        items.append((node["number"],timestamp(node["createdAt"]),node["id"]))
    return n,items,cursor,more

class Pass:
    """Check provenance that the reduced (number, time) representation cannot express."""
    def __init__(self,slot):
        self.slot=slot
        self.total=None
        self.rows={}
        self.opaque=set()
        self.cursors=set()
        self.after=self.last=None
        self.pages=[]

    def record(self,event,receipt):
        n,items,cursor,more=connection(self.slot,event.reply)
        if self.total is None:
            self.total=n
        need(n==self.total,"changing count within a pass")
        need(cursor not in self.cursors,"reused cursor")
        self.cursors.add(cursor)
        for number,t,identity in items:
            need(number not in self.rows and identity not in self.opaque and
                 (self.last is None or t<=self.last),"duplicate or unordered page")
            self.last=t
            self.rows[number]=(t,identity)
            self.opaque.add(identity)
        need(len(self.rows)<=n and more==(len(self.rows)<n),"unreconciled total")
        need(items or n==0,"empty continuation")
        # End cursor identifies a node even on a last page. It is not the direction to fetch.
        self.after=cursor if more else None
        self.pages.append(dict(repo=frame.FRAME[self.slot],after=event.after,next=self.after,
                               items=[(x,t) for x,t,_ in items],proof=receipt))
        return more and any(t>=frame.s.START for _,t,_ in items)

    def scoped(self):
        return {n:v for n,v in self.rows.items() if frame.s.START<=v[0]<frame.s.END}


def pair(a,b):
    """Verify identity before calling the draft's own reader on minimized pages."""
    need(a.slot==b.slot and a.scoped()==b.scoped(),"in-window identity drift")
    need(all(a.rows[n]==b.rows[n] for n in a.rows.keys() & b.rows.keys()),
         "reused number changed identity")
    try:
        matched=frame.reconcile(frame.FRAME[a.slot],a.pages,b.pages)
    except frame.s.Gap as e:
        raise Gap("reconciliation failed") from e
    need(matched==tuple(sorted(((t,n) for n,(t,_) in a.scoped().items()),reverse=True)),
         "different reduced inventory")
    return len(matched)


class Replay:
    """Partial audit of a sealed synthetic transcript, not a transport or a membership lock."""
    def __init__(self,limits):
        coherent(type(limits) is tuple and len(limits)==3 and all(type(x) is int
                 and 0<x<=cap for x,cap in zip(limits,LIMITS)),"limits")
        self.limits=limits
        self.calls=self.bytes=self.clock=0
        self.head=digest(wire([TAG,"inventory exercise v1",limits]))
        self.results={}
        self.history={}
        self.blocked={}

    def charge(self,e,run,round_no,slot,after):
        attempts,space,time=self.limits
        coherent(type(e) is Event and all(type(x) is int for x in
                 (e.serial,e.run,e.round,e.slot,e.start,e.end)) and
                 (e.serial,e.run,e.round,e.slot,e.after)==(self.calls+1,run,round_no,slot,after)
                 and self.clock<=e.start<=e.end and e.start<time,"serial or clock conflict")
        response=e.reply
        envelope(response)
        self.calls+=1
        self.clock=e.end
        meta=asdict(e)
        # Event header and original bytes are charged on both passes, even for equal payloads.
        meta["reply"]["body"]=digest(response.body)
        line=wire(dict(domain=TAG,previous=self.head,**meta))
        self.head=digest(line)
        self.bytes+=len(line)+1+len(zlib.compress(response.body))
        coherent(self.calls<attempts and self.bytes<space and self.clock<time,
                 "no remaining budget for next stage")
        return self.head

    def rounds(self,run,events):
        active={slot:Pass(slot) for slot in SLOTS if slot not in self.blocked}
        round_no=0
        while active:
            round_no+=1
            for slot,p in list(active.items()):
                event=next(events,None)
                coherent(event is not None,"truncated transcript")
                receipt=self.charge(event,run,round_no,slot,p.after)
                try:
                    if p.record(event,receipt):
                        continue
                    if run==2:
                        self.results[slot]=pair(self.history[slot],p)
                    else:
                        self.history[slot]=p
                except Gap as e:
                    self.blocked[slot]=str(e)
                del active[slot]


def replay(transcript,*,limits=LIMITS,expected=None):
    r=Replay(limits)
    events=iter(transcript)
    try:
        for run in (1,2):
            r.rounds(run,events)
        end=object()
        coherent(next(events,end) is end,"unexpected additional attempt")
        coherent(expected is None or expected==r.head,"receipt mismatch")
        coherent(set(r.results).isdisjoint(r.blocked) and
                 set(r.results)|set(r.blocked)==set(SLOTS),"unaccounted slot")
        status=UNRESOLVED if r.blocked else COMPLETE
        reason=None
    except Stop as e:
        status,reason=GLOB,str(e)
    return dict(domain=TAG,status=status,reason=reason,attempts=r.calls,
                charged_fixture_bytes=r.bytes,head=r.head,
                complete_slots=len(r.results),suspended_slots=len(r.blocked),
                suspension_causes=dict(sorted(Counter(r.blocked.values()).items())),
                pending_slots=30-len(r.results)-len(r.blocked),
                rows_in_complete_slots=sum(r.results.values()),
                inventory_total=sum(r.results.values()) if status==COMPLETE else None,
                eligibility=None,estimate=None)


AT="2026-01-01T00:00:00Z"
BEFORE="2025-12-31T23:59:59Z"
AFTER="2026-12-01T00:00:00Z"


def rounds(first,second):
    """Lay out predetermined synthetic replies. This producer does not classify or retry."""
    serial=0
    for run,draw in enumerate((first,second),1):
        for offset in range(max(map(len,draw.values()),default=0)):
            for slot in sorted(draw):
                replies=draw[slot]
                if offset<len(replies):
                    after,reply=replies[offset]
                    serial+=1
                    yield Event(serial,run,offset+1,slot,after,2*serial-1,2*serial,reply)


def example():
    # Tied creation stamps swap order across a page boundary. Only two rows are in-window.
    a,b=({i:[(None,fake(i))] for i in SLOTS} for _ in range(2))
    a[0]=[(None,fake(0,[(9,AFTER),(8,AT)],True,total=4)),
          ("fake end:0:8",fake(0,[(7,AT),(6,BEFORE)],total=4))]
    b[0]=[(None,fake(0,[(9,AFTER),(7,AT)],True,total=4)),
          ("fake end:0:7",fake(0,[(8,AT),(6,BEFORE)],total=4))]
    return a,b


def examples():
    """All fixtures are made locally. The output describes only the inventory step."""
    a,b=example()
    single=fake(1,[(3,AT)])
    both=a | {1:[(None,single)]}
    changed=json.loads(single.body)
    changed["data"]["repository"]["pullRequests"]["nodes"][0]["id"]="fake:other"
    with_conflict=b | {1:[(None,Reply(wire(changed)))]}
    partial=Reply(wire(json.loads(fake(1).body)|{"errors":[{"type":"LOCAL"}]}))
    global_limit=Reply(wire(json.loads(fake(1).body)|{"errors":[{"type":"RATE_LIMITED"}]}))
    for label,transcript in (
            ("complete",rounds(a,b)),
            ("opaque identity drift",rounds(both,with_conflict)),
            ("partial response",rounds(a|{1:[(None,partial)]},{i:v for i,v in b.items() if i!=1})),
            ("limit in status 200",rounds(a|{1:[(None,global_limit)]},b)),
            ("interrupted",list(rounds(a,b))[:-1])):
        out=replay(transcript)
        yield dict(scenario=label,**out)


if __name__=="__main__":
    print(json.dumps(list(examples()),ensure_ascii=False,sort_keys=True,indent=2))
