"""Conditional delivery. The scheduler checks completion and order, never past scores."""
from pathlib import Path

from .. import collect
from ..bridge.score import collect_prefix
from ..pivots import design as pivot
from ..pivots import run
from ..record import check,finished,utc
from .design import N,ROSTERS,START_BEFORE,STOP,schedule,verify


def ready():
    pivot.verify()
    last=run.ready()
    delivered={p:finished(pivot.ROSTERS/("pivot_"+p))[1] for p in "gt"}
    check(run.chronology(delivered,last)==len(pivot.schedule()),"incomplete pivots")
    return max(items[-1][1]["finished_utc"] for items in delivered.values())


def chronology(profiles,last):
    gap=False
    count=0
    for i,wave in schedule():
        part=profiles[wave[-1]][i*N:(i+1)*N]
        check(len(part)==N,"short roster")
        for row,event in part:
            check(row["meta"]["block"]==i,"project order")
            if event is None:
                gap=True
                continue
            at=event["started_utc"]
            check(not gap and last<=at<STOP and (count or at<START_BEFORE)
                  and at<=event["finished_utc"],"order or launch bound")
            count+=1
            last=event["finished_utc"]
    return count


def closed(wave):
    return sum(e is not None for _,e in collect_prefix(ROSTERS/wave,True))


def send_block(wave,cap,cut):
    import fcntl
    path=(ROSTERS/wave).resolve()
    check(path.parent==ROSTERS and wave in ("identity_g","identity_t"),"wave")
    with Path(collect.__file__).open() as guard:
        fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if wave==schedule()[0][1] and closed(wave)==0:
            collect.run(path,1,START_BEFORE)
            if not closed(wave):
                return
            cap-=1
        if cap>0:
            collect.run(path,cap,min(cut,STOP))


def series(launch):
    verify()
    last=ready()
    check(last<=utc(),"unavailable")
    pairs={p:collect_prefix(ROSTERS/("identity_"+p),True) for p in "gt"}
    count=chronology(pairs,last)
    for i,wave in schedule()[count//N:]:
        n=closed(wave)
        if utc()>=STOP or (not count and utc()>=START_BEFORE):
            return
        check(i*N<=n<(i+1)*N,"prefix mismatch")
        cap=(i+1)*N-n
        print("project",i,wave,n,utc(),flush=True)
        launch(wave,cap,STOP)
        after=closed(wave)
        if utc()>=STOP or not after:
            return
        check(after==n+cap,"short block")
        count+=cap
    print("all scheduled blocks delivered",utc(),flush=True)
