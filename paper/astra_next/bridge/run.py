"""Opt-in delivery through the same loopback-only collector as the locked studies."""
from pathlib import Path
from .. import collect
from ..record import check, utc
from .design import ROSTERS, N, START_BEFORE, STOP, schedule, verify
from .score import collect_prefix, predecessor_end, chronology


def closed(wave):
    return sum(reply is not None for _, reply in collect_prefix(ROSTERS / wave, True))


def send_block(wave, cap, cut):
    import fcntl
    path = (ROSTERS / wave).resolve()
    check(path.parent == ROSTERS and wave in ("bridge_g", "bridge_t"), "wave")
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
    profiles = {k: collect_prefix(ROSTERS / ("bridge_"+k), True) for k in "gt"}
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
