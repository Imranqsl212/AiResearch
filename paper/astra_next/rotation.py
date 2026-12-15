"""Offline schedule and delivery checks for the three-way rotating panel."""
from itertools import product
from .panel import PROFILES, BATCH_SIZE, TASKS, rng
from .record import RUNS, ROOT, frozen, obj_hash, check, finished


def schedule():
    order = []
    for i in range(16):
        names = list(PROFILES)
        rng("profiles", i).shuffle(names)
        order += [(i, "panel_" + k) for k in names]
    return order


def verify_times():
    times = {}
    for k in PROFILES:
        wave = "panel_" + k
        h, pairs = finished(RUNS/wave)
        for i in range(16):
            part = pairs[i*BATCH_SIZE:(i+1)*BATCH_SIZE]
            first = part[0][1]["started_utc"]
            stop = part[-1][1]["finished_utc"]
            m = part[0][0]["meta"]
            times[i,wave] = (first, stop, (m["task"],m["start"],m["producer"]))
    previous = None
    contexts = {}
    for key in schedule():
        start, stop, context = times[key]
        check(contexts.setdefault(key[0],context) == context, "unmatched block")
        check(previous is None or previous <= start, "profile order")
        previous = stop
    check(set(contexts.values()) == set(product(TASKS,range(2),range(2))), "missing context")
    return times


if __name__ == "__main__":
    print(len(verify_times()), "time blocks verified on", obj_hash(schedule()))
