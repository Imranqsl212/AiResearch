"""Reissue sealed code choices with private draws independent of the model."""
import argparse
from datetime import datetime
from fractions import Fraction
import gzip
import json
from pathlib import Path

from ..interfaces import parse
from ..noise_floor.verify import check_game
from ..record import (ROOT, RUNS, build, check, create, digest, finished, frozen, lines, obj_hash, utc, wire)

HERE = Path(__file__).resolve().parent
ROSTERS = HERE/"rosters"
DRAWS = HERE/"draw.json"
NAME = "reissue_"
CONTEXT = dict(g="C35/00", t="C35/01")
BLOCKS = dict(g=(19,19,19,19), t=(14,13,13,14))
MASS = dict(g=Fraction(1,21), t=Fraction(1,15))
ORDERS = ("ggtt","gtgt","gttg","tggt","tgtg","ttgg")
PROFILES = "gt"
FIRST = "2026-12-16T04:20:00+00:00"
STOP = "2026-12-16T04:30:00+00:00"
TARGET = Fraction(1,40)
SOURCES = ("collect.py", "record.py", "interfaces.py", "noise_floor/certificates.json",
           "noise_floor/results.json", "noise_floor/verify.py", "noise_floor/fit.py",
           "reissue/PROTOCOL.md","reissue/design.py","reissue/draw.json","reissue/run.py",
           "reissue/score.py", "identification/decks.json")


def size(k):
    return sum(BLOCKS[k])


def upper(k):
    return (1-MASS[k])**size(k)


def branches(k):
    return [i for i,n in enumerate(BLOCKS[k],1) for _ in range(n)]


def source(k):
    path = RUNS/("panel_"+k)
    h, pairs = finished(path)
    rows = {}
    for row,e in pairs:
        m = row["meta"]
        if (m["kind"],m["arm"],m["task"],m["start"],m["producer"])!=("both","raw","C35",0,int(k=="t")):
            continue
        index = int(m["row"].split("-")[-1])
        check(index not in rows and parse(e) in ("A","B"), "old response")
        follows = m["labels"].index(parse(e))==m["producer"]
        rows[index] = (row,e,follows)
    check(set(rows)==set(range(1,61)), "expected 60 original messages")
    return h, rows, pairs[-1][1]["finished_utc"]


def supports():
    certs = json.loads((ROOT/"noise_floor/certificates.json").read_bytes())
    report = json.loads((ROOT/"noise_floor/results.json").read_bytes())["profiles"]
    pool = {}
    for k in PROFILES:
        _, old, _ = source(k)
        labels = sum(int(y) << (i-1) for i,(_,_,y) in old.items())
        c = certs[k][CONTEXT[k]]
        check_game(labels,c)
        check(report[k]["optimal_contexts"]==[CONTEXT[k]],"different maximum")
        check(Fraction(c["bound"],c["total"])==MASS[k] and set(c["rows"])=={0,1},"audit mass")
        check(upper(k)<=TARGET<upper(k)/(1-MASS[k]),"sample size")
        pool[k] = [i for i,x in enumerate(c["rows"],1) if x==1]
        check(len(pool[k])==(21 if k=="g" else 30),"incorrect draw support")
    return pool


def select(values, get):
    n = len(values)
    check(1<=n<=256,"unsupported support")
    while True:
        b = get()
        check(type(b) is int and 0<=b<=255, "bad draw byte")
        if b < 256-(256 % n):
            return values[b % n]


def sample(support, one):
    used = bytearray()
    def get():
        b = one()
        used.append(b)
        return b
    order = select(ORDERS, get)
    rows = {k:[select(support[k], get) for _ in range(size(k))] for k in PROFILES}
    return dict(bytes_hex=used.hex(), order=order, rows=rows)


def decode(support, obj):
    seq = iter(bytes.fromhex(obj["bytes_hex"]))
    try:
        expected = sample(support,seq.__next__)
    except StopIteration as e:
        raise ValueError("incomplete draw record") from e
    check(next(seq,None) is None and obj_hash(expected)==obj_hash(obj), "draw record changed")
    return expected


def schedule(draw):
    check(draw["order"] in ORDERS, "block order")
    for j, first in enumerate(draw["order"],1):
        for k in (first, "t" if first=="g" else "g"):
            yield j,k, sum(BLOCKS[k][:j-1]), sum(BLOCKS[k][:j])


def assignment(k, draw):
    h, old, end = source(k)
    items = []
    for i,(index, block) in enumerate(zip(draw["rows"][k],branches(k),strict=True), 1):
        item = old[index][0]
        meta = dict(draw=i,source=item["trial_id"],row=index,block=block)
        items.append(dict(prompt=item["prompt"],options=item["options"],schema=item["schema"],meta=meta))
    plan = build(NAME+k, h["model"], items)
    for row in plan:
        original = old[row["meta"]["row"]][0]
        check(row["request_sha256"]==original["request_sha256"]
              and wire(original,h["model"])==wire(row,h["model"]),"wire request drift")
    return h,plan,end


def header(k, draw, stamp):
    h,plan,prior = assignment(k,draw)
    check(datetime.fromisoformat(prior) < datetime.fromisoformat(stamp) < datetime.fromisoformat(FIRST),
          "second sample must follow panel and precede cutoff")
    data = lines(plan)
    sources = [*SOURCES,"runs/panel_"+k+"/seal.json"]
    out = dict(wave=NAME+k, seed=h["seed"], model=h["model"], manifest=h["manifest"], ollama=h["ollama"],
               count=len(plan), maximum_output_tokens=sum(r["options"]["num_predict"] for r in plan),
               plan_sha256=digest(data), frozen_utc=stamp, design="conditional repeats v1, sampling with replacement",
               sources={s:digest((ROOT/s).read_bytes()) for s in sorted(sources)})
    return out,data


def freeze_once(support):
    """Separate explicit one-time step. Only newly drawn sampling bytes are recorded."""
    import os
    check(not DRAWS.exists() and not ROSTERS.exists() and utc()<FIRST,"draws already present or too late")
    for s in SOURCES:
        check(s=="reissue/draw.json" or (ROOT/s).is_file(), "missing source "+s)
    draw = sample(support, lambda: os.urandom(1)[0])
    create(DRAWS,json.dumps(draw,indent=2,sort_keys=True)+"\n")
    stamp = utc()
    for k in PROFILES:
        h, data = header(k, draw, stamp)
        path = ROSTERS/(NAME+k)
        path.mkdir(parents=True)
        create(path/"freeze.json",json.dumps(h,sort_keys=True,indent=2)+"\n")
        create(path/"plan.jsonl.gz",gzip.compress(data,mtime=0))
    return digest(DRAWS.read_bytes())


def verify():
    draw = decode(supports(),json.loads(DRAWS.read_bytes()))
    stamps = set()
    for k in PROFILES:
        got, items = frozen(ROSTERS/(NAME+k))
        stamps.add(got["frozen_utc"])
        h, expected = header(k,draw,got["frozen_utc"])
        check(obj_hash(h)==obj_hash(got) and expected==lines(items), "second roster changed")
    check(len(stamps)==1,"roster freeze times differ")
    return draw


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--freeze-once", action="store_true")
    group.add_argument("--support-only", action="store_true")
    args = parser.parse_args()
    if args.freeze_once:
        print("private draw committed",freeze_once(supports()))
    if not args.support_only:
        verify()
        print("rosters verified",digest(DRAWS.read_bytes()))
    pool = supports()
    print({k:dict(history_pool=len(pool[k]), draws=size(k), upper=float(upper(k))) for k in PROFILES})
