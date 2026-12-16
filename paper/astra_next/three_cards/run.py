"""One contiguous, resumable prefix of the registered serial schedule. No scoring."""
from contextvars import ContextVar
from datetime import datetime, timedelta
from pathlib import Path

from ..bridge.score import collect_prefix
from ..record import check, utc
from ..usage.reader import parse, regular
from ..dual_tally import usage as previous
from . import design as d

# A controller may start the block in this process or in a fresh one. In the
# latter case the child repeats the full gate before it can use the collector.
_admitted = ContextVar("three_cards_admitted", default=None)


def ready():
    raw = regular(previous.FINAL).read_bytes()
    states,_ = previous.gate()
    check(regular(previous.FINAL).read_bytes() == raw, "changed predecessor ledger")
    control = parse(raw)
    check(control["assigned_rosters"] == 49 and
          states["dual_tally"] in ("complete", "partial", "absent") and
          states["bridge"] == "absent" and control["combined"]["unresolved"] == 0, "unresolved predecessor")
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
    """Validate both profiles together, allowing only a common missing suffix."""
    check(set(profiles) == {"g", "t"} and all(len(x) == d.N for x in profiles.values()),
          "incomplete plan")
    count, gap = 0, False
    prior, first, stop = map(instant, (last, d.START_BEFORE, d.STOP))
    for wave, lo, hi in d.schedule():
        p = wave[-1]
        for i in range(lo, hi):
            row, end = profiles[p][i]
            check(row["meta"]["block"] == lo//d.BLOCK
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
    """Translate global completed calls to the remaining local slice, even in the last round."""
    check(type(count) is int and 0 <= count <= 2*d.N, "prefix length")
    for name, lo, hi in d.schedule():
        if count < hi-lo:
            return name, lo+count, hi
        count -= hi-lo
    return None


def progress(last):
    # collect_prefix validates receipt chains and fails closed on any uncertain send.
    pairs = {p: collect_prefix(d.ROSTERS/("cards_"+p), True) for p in "gt"}
    return chronology(pairs, last)


def send_block(wave, cap, cut):
    import fcntl
    from .. import collect

    path = (d.ROSTERS/wave).resolve()
    check(path.parent == d.ROSTERS and wave in ("cards_g", "cards_t"), "wave")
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
            collect.run(path, 1, cutoff)
            if not progress(last):
                return
            cap -= 1
        if cap > 0 and utc() < deadline:
            collect.run(path, cap, deadline)


def series(launch):
    """The caller supplies one local service per block, then calls send_block."""
    last = admission()
    check(last <= utc(), "future freeze or ledger")
    count = progress(last)
    while count < 2*d.N:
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
    print("both three-card rosters delivered", utc(), flush=True)
