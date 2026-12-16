"""Sequential loopback delivery. Caller owns the shared service lock for all eight blocks."""
from datetime import datetime
from pathlib import Path

from .. import collect
from ..record import check, finished, frozen, recover, utc
from .design import FIRST, NAME, PROFILES, ROSTERS, STOP, schedule, verify


def prefix(k):
    path = ROSTERS/(NAME+k)
    live = path/"events.jsonl"
    if (path/"seal.json").exists():
        check(not live.exists(), "duplicate temporary journal, inspect manually")
        return finished(path)[1]
    h,plan = frozen(path)
    check(not (path/"events.jsonl.gz").exists(), "unsealed archive, inspect manually")
    received = recover(h,plan,live.read_bytes() if live.exists() else b"")
    check(len(received)<len(plan),"recovered entire journal requires manual sealing")
    return list(zip(plan[:len(received)],received,strict=True))


def chronology(draw, records, complete=False):
    previous = None
    gap = False
    for block,k,lo,hi in schedule(draw):
        for i in range(lo,hi):
            if len(records[k])<=i:
                gap = True
                continue
            row,e = records[k][i]
            check(not gap and row["meta"]["block"]==block and row["position"]==i+1,
                  "received trials out of order")
            start = datetime.fromisoformat(e["started_utc"])
            end = datetime.fromisoformat(e["finished_utc"])
            check((start<datetime.fromisoformat(FIRST) if previous is None else start>=previous)
                  and start<=end and start<datetime.fromisoformat(STOP), "invalid delivery time")
            previous = end
    check(not complete or not gap,"incomplete audit")
    return previous


def send_block(wave, cap, cut):
    import fcntl
    check(wave in (NAME+"g", NAME+"t") and cap>0 and cut==STOP,"unexpected block")
    path = ROSTERS/wave
    with Path(collect.__file__).open() as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if not any(prefix(k) for k in PROFILES):
            collect.run(path,1,FIRST)
            if not prefix(wave[-1]):
                return
            cap -= 1
        if cap:
            collect.run(path,cap,STOP)


def series(launch):
    draw = verify()
    def status():
        return {k:prefix(k) for k in PROFILES}
    snapshots = status()
    last = chronology(draw,snapshots)
    for block,k,lo,hi in schedule(draw):
        count = len(snapshots[k])
        if count>=hi:
            continue
        check(lo<=count<hi, "invalid block prefix")
        if utc() >= (FIRST if last is None else STOP):
            print("closed window",utc(),flush=True)
            return
        print(block,NAME+k,count,hi,utc(),flush=True)
        launch(NAME+k,hi-count,STOP)
        snapshots = status()
        last = chronology(draw,snapshots)
        if utc()>=STOP or last is None:
            return
        check(len(snapshots[k])==hi, "incomplete block")
    chronology(draw,snapshots,True)
    print("closed 130 fresh draws",utc(),flush=True)
