"""Conditional, sequential delivery with no access to earlier scores."""
from pathlib import Path

from .. import collect
from ..bridge import design as bridge
from ..bridge.score import collect_prefix, predecessor_end as required_end
from ..disposition.audit import EXTRA, folder, sealed
from ..record import check, digest, finished, utc
from .design import N, ROSTERS, START_BEFORE, STOP, schedule, verify


def predecessor_end():
    """A non-started, expired bridge is allowed. A partial one blocks this study."""
    latest = required_end()
    for name,expected in EXTRA.items():
        path = folder(name)
        check(digest((path/"freeze.json").read_bytes())==expected,"predecessor freeze")
    if all(sealed(folder("bridge_"+k)) for k in "gt"):
        required = list(EXTRA)
    else:
        for k in "gt":
            path = folder("bridge_"+k)
            check(not sealed(path) and not (path/"events.jsonl").exists(),"incomplete bridge")
        latest = max(latest,bridge.START_BEFORE)
        required = ["reissue_"+k for k in "gt"]
    for name in required:
        check(sealed(folder(name)),"missing "+name)
        latest = max(latest,finished(folder(name))[1][-1][1]["finished_utc"])
    return latest


def chronology(profiles, last):
    first = True
    ended = False
    blocks = 0
    for i, wave in schedule():
        part = profiles[wave[-1]][i*N:(i+1)*N]
        check(len(part) == N, "block")
        for row, reply in part:
            check(row["meta"]["block"] == i, "wrong period")
            if reply is None:
                ended = True
                continue
            start = reply["started_utc"]
            check(not ended and last <= start < STOP and (not first or start < START_BEFORE),
                  "order or cutoff")
            first = False
            last = reply["finished_utc"]
        blocks += int(not ended)
    return blocks


def closed(wave):
    return sum(reply is not None for _, reply in collect_prefix(ROSTERS / wave, True))


def send_block(wave, cap, cut):
    import fcntl
    path = (ROSTERS / wave).resolve()
    check(path.parent == ROSTERS and wave in ("migrate_g", "migrate_t"), "wave")
    with Path(collect.__file__).open() as guard:
        fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if wave == schedule()[0][1] and closed(wave) == 0:
            collect.run(path, 1, START_BEFORE)
            if not closed(wave):
                return
            cap -= 1
        collect.run(path, cap, min(cut, STOP))


def series(launch):
    """Caller supplies a single locked, verified model service per block."""
    verify()
    last = predecessor_end()
    check(last <= utc(), "waiting for prior eligibility to expire")
    profiles = {k: collect_prefix(ROSTERS / ("migrate_"+k), True) for k in "gt"}
    first = chronology(profiles, last)
    for i, wave in schedule()[first:]:
        n = closed(wave)
        if utc() >= STOP or (n == i == 0 and wave == schedule()[0][1] and utc() >= START_BEFORE):
            return
        check(i*N <= n < (i+1)*N, "noncontiguous prefix")
        print("block", i, wave, n, utc(), flush=True)
        launch(wave, (i+1)*N-n, STOP)
        now = closed(wave)
        if not now or utc() >= STOP:
            return
        check(now == (i+1)*N, "short delivery block")
    print("all blocks delivered", utc(), flush=True)
