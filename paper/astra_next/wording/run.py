"""Sequential launch gate, ordered prefixes and transport deadlines. No scoring."""
from pathlib import Path

from .. import collect
from ..bridge.score import collect_prefix
from ..identity import usage as previous
from ..record import check, utc
from ..usage.reader import parse, regular
from .design import N, ROSTERS, START_BEFORE, STOP, schedule


def ready():
    previous.gate()
    control = parse(regular(previous.FINAL).read_bytes())
    check(control["combined"]["unresolved"] == 0, "unresolved predecessor send")
    return control["as_of_utc"]


def chronology(profiles, last):
    count = 0
    gap = False
    for i, wave in schedule():
        part = profiles[wave[-1]][i*N:(i+1)*N]
        check(len(part) == N, "short plan")
        for row, end in part:
            check(row["meta"]["block"] == i, "project order")
            if end is None:
                gap = True
                continue
            at = end["started_utc"]
            check(not gap and last <= at < STOP and (count or at < START_BEFORE)
                  and at <= end["finished_utc"], "order or launch bound")
            last = end["finished_utc"]
            count += 1
    return count


def closed(wave):
    return sum(e is not None for _, e in collect_prefix(ROSTERS/wave, True))


def send_block(wave, cap, cut):
    import fcntl
    path = (ROSTERS/wave).resolve()
    check(path.parent == ROSTERS and wave in ("wording_g", "wording_t"), "wave")
    with Path(collect.__file__).open() as guard:
        fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if wave == schedule()[0][1] and not closed(wave):
            collect.run(path, 1, START_BEFORE)
            if not closed(wave):
                return
            cap -= 1
        if cap > 0:
            collect.run(path, cap, min(cut, STOP))


def series(launch):
    from .usage import roster
    roster()
    last = ready()
    check(last <= utc(), "predecessor ledger in future")
    pairs = {p: collect_prefix(ROSTERS/("wording_"+p), True) for p in "gt"}
    count = chronology(pairs, last)
    for i, wave in schedule()[count//N:]:
        if utc() >= STOP or (not count and utc() >= START_BEFORE):
            return
        n = closed(wave)
        check(i*N <= n < (i+1)*N, "prefix mismatch")
        cap = (i+1)*N-n
        print("project", i, wave, n, utc(), flush=True)
        launch(wave, cap, STOP)
        after = closed(wave)
        if utc() >= STOP or not after:
            return
        check(after == n+cap, "short block")
        count += cap
    print("all wording blocks delivered", utc(), flush=True)
