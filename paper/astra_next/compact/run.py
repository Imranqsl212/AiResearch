"""One contiguous, resumable prefix of the registered serial schedule. No scoring."""
from contextvars import ContextVar
from datetime import datetime, timedelta
from pathlib import Path

from ..bridge.score import collect_prefix
from ..record import check, utc
from ..usage.reader import parse, regular
from ..full_rows import usage as previous
from . import design as d

# A controller may start the block in this process or in a fresh one. In the
# latter case the child repeats the full gate before it can use the collector.
_admitted = ContextVar("compact_admitted", default=None)


def ready():
    raw = regular(previous.FINAL).read_bytes()
    previous.gate()
    check(regular(previous.FINAL).read_bytes() == raw, "changed predecessor ledger")
    control = parse(raw)
    check(control["assigned_rosters"] == 41 and
          control["full_rows"]["status"] in ("complete", "partial", "absent") and
          control["combined"]["unresolved"] == 0, "unresolved predecessor")
    return control["as_of_utc"]


def admission():
    from .usage import roster
    latest = max(wave.header["frozen_utc"] for wave in roster().values())
    last = max(latest, ready())
    return last


def instant(stamp):
    value = datetime.fromisoformat(stamp)
    check(value.utcoffset() == timedelta(0), "expected UTC timestamp")
    return value


def chronology(profiles, last):
    """Validate the single prefix across both toy and both project rosters."""
    check(set(profiles) == set(d.WAVES) and all(
          len(profiles[k]) == (d.TOY_N if k in d.WAVES[:2] else d.N) for k in d.WAVES),
          "incomplete plan")
    count, gap = 0, False
    prior, first, stop = map(instant, (last, d.START_BEFORE, d.STOP))
    for wave, lo, hi in d.schedule():
        p = wave[-1]
        for i in range(lo, hi):
            row, end = profiles[wave][i]
            check(row["meta"]["profile"] == p and row["meta"]["block"] == lo//d.BLOCK
                  and row.get("position", i+1) == i+1, "profile, position or round")
            if end is None:
                gap = True
                continue
            start, finish = instant(end["started_utc"]), instant(end["finished_utc"])
            check(not gap and prior <= start <= finish and start < stop and
                  (count or start < first), "delivery order or launch deadline")
            prior = finish
            count += 1
    return count


def next_block(count):
    """Translate total completed calls to the next slice in the scheduled roster."""
    check(type(count) is int and 0 <= count <= d.TOTAL, "prefix length")
    for name, lo, hi in d.schedule():
        if count < hi-lo:
            return name, lo+count, hi
        count -= hi-lo
    return None


def progress(last):
    # collect_prefix validates receipt chains and fails closed on any uncertain send.
    pairs = {w: collect_prefix(d.ROSTERS/w, True) for w in d.WAVES}
    count = chronology(pairs, last)
    for key in d.WAVES[:2]:
        if all(e is not None for _,e in pairs[key]):
            regular(d.ROSTERS/key/"seal.json")
    return count


def deliver(path, cap, deadline):
    """Use the existing transport and receipt format. Gate the start after identity checks."""
    import gzip
    from .. import collect, record
    h, rows = record.frozen(path)
    live, archive, seal = path/"events.jsonl", path/"events.jsonl.gz", path/"seal.json"
    check(not archive.exists() and not seal.exists(), "attempt on a closed roster")
    prev = record.recover(h,rows,live.read_bytes() if live.exists() else b"")
    link = record.obj_hash(prev[-1] if prev else h)
    earliest = prev[-1]["finished_utc"] if prev else h["frozen_utc"]
    collect.identity(h)
    first = len(prev)
    for i in range(first,min(first+cap,len(rows))):
        if i>first and i%50==0:
            collect.identity(h)
        row = rows[i]
        start = record.started(h,row,link)
        if instant(start["started_utc"])>=instant(deadline):
            return
        check(earliest<=start["started_utc"],"clock moved backward")
        record.append(live,start)
        try:
            end = collect.send(h,row,start)
        except Exception as err:
            record.append(live,dict(start,status="uncertain",reason=type(err).__name__,finished_utc=utc()))
            raise
        record.append(live,end)
        record.check_pair(h,row,start,end,link,earliest)
        link, earliest = record.obj_hash(end), end["finished_utc"]
        if (i+1)%8==0:
            print(path.name,i+1,"/",len(rows),utc(),flush=True)
    if first+cap < len(rows):
        return
    collect.identity(h)
    data = regular(live).read_bytes()
    record.recover(h,rows,data,True)
    record.create(archive,gzip.compress(data,mtime=0))
    record.create(seal,record.dump(dict(freeze=record.obj_hash(h),events=record.digest(data),
                                        count=h["count"]))+"\n")
    record.finished(path)
    check(data==live.read_bytes()==gzip.decompress(archive.read_bytes()), "live copy changed")
    live.unlink()


def send_block(wave, cap, cut):
    import fcntl
    from .. import collect

    path = (d.ROSTERS/wave).resolve()
    check(path.parent == d.ROSTERS and wave in d.WAVES, "wave")
    check(type(cap) is int and cap > 0, "positive block size")
    deadline = d.STOP if instant(cut) >= instant(d.STOP) else instant(cut).isoformat(timespec="microseconds")
    with Path(collect.__file__).open() as guard:
        fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        last = _admitted.get() or admission()
        check(last <= utc(), "future freeze or ledger")
        count = progress(last)
        block = next_block(count)
        check(block and block[0] == wave and cap <= block[2]-block[1], "out-of-order block")
        if not count:
            cutoff = min(deadline, d.START_BEFORE)
            if utc() >= cutoff:
                return
            deliver(path, 1, cutoff)
            if not progress(last):
                return
            cap -= 1
        if cap > 0 and utc() < deadline:
            deliver(path, cap, deadline)


def series(launch):
    """The caller supplies one local service per block, then calls send_block."""
    last = admission()
    check(last <= utc(), "future freeze or ledger")
    count = progress(last)
    while count < d.TOTAL:
        if utc() >= d.STOP or (not count and utc() >= d.START_BEFORE):
            return
        wave, start, hi = next_block(count)
        print("round", start//d.BLOCK, wave, start, hi, utc(), flush=True)
        token = _admitted.set(last)
        try:
            launch(wave, hi-start, d.STOP)
        finally:
            _admitted.reset(token)
        after = progress(last)
        if not after and utc() >= d.START_BEFORE:
            return
        if utc() >= d.STOP:
            return
        check(after == count+hi-start, "short or excess block")
        count = after
    print("all compact rosters delivered", utc(), flush=True)
