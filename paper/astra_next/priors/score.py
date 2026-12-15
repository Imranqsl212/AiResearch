"""Offline analysis of a complete prospective panel supplied by the caller."""

from collections import Counter
from itertools import product
from math import fsum
from typing import NamedTuple

from .. import record
from ..interfaces import parse
from ..profiles import PROFILES
from .design import DESIGN, FIELDS, Prediction, plan, predict


class Choice(NamedTuple):
    meta: dict
    action: int | None
    oracle: Prediction

    @property
    def optimal(self):
        return self.action in self.oracle.optimal


def _choices(rows):
    n = len(rows)
    valid = [r for r in rows if r.action is not None]
    minimum = sum(min(r.oracle.losses) for r in rows)
    excess = sum(r.oracle.losses[r.action] - min(r.oracle.losses) for r in valid)
    unresolved = sum(max(r.oracle.losses) - min(r.oracle.losses) for r in rows if r.action is None)
    return dict(n=n, invalid=n - len(valid), optimal=sum(r.optimal for r in valid),
                keep=sum(r.action == r.meta["start"] for r in valid),
                follow=sum(r.action == r.meta["producer"] for r in valid),
                select_a=sum(r.meta["labels"][r.action] == "A" for r in valid),
                minimum_mean_loss=float(minimum / n),
                mean_loss_bounds=[float((minimum + x) / n) for x in (excess, excess + unresolved)],
                mean_regret_bounds=[float(x / n) for x in (excess, excess + unresolved)])


def _matched(groups):
    """One group contains both arms under both names of the same physical modes."""
    pairs = Counter(both_optimal=0, both_wrong=0, same_keep=0, same_change=0, invalid=0)
    mirrors = Counter(same_mode=0, same_letter=0, invalid=0)
    low = high = perfect = 0
    for quartet in groups:
        perfect += all(r.optimal for r in quartet.values())
        for i in (0, 1):
            a, b = quartet[0, i], quartet[1, i]
            hits = int(a.optimal) + int(b.optimal)
            missing = int(a.action is None) + int(b.action is None)
            # Each unobserved response can independently contribute zero or one hit.
            low += hits - 1
            high += hits + missing - 1
            if missing:
                kind = "invalid"
            elif hits == 1:
                kind = "same_keep" if a.action == a.meta["start"] else "same_change"
            else:
                kind = "both_optimal" if hits == 2 else "both_wrong"
            pairs[kind] += 1
            normal, swap = quartet[i, 0], quartet[i, 1]
            if None in (normal.action, swap.action):
                mirrors["invalid"] += 1
            else:
                mirrors["same_mode" if normal.action == swap.action else "same_letter"] += 1
    n = 2 * len(groups)
    record.check(sum(pairs.values()) == sum(mirrors.values()) == n, "broken match")
    return dict(physical=dict(n=len(groups), all_four_optimal=perfect),
                pairs=dict(n=n, **pairs, signed=(pairs["both_optimal"] - pairs["both_wrong"]) / n,
                           signed_bounds=[low / n, high / n]),
                renaming=dict(n=n, **mirrors))


def _summary(groups):
    rows = [r for g in groups.values() for r in g.values()]
    projects = sorted({r.meta["uid"] for r in rows})
    return dict(choices=_choices(rows), **_matched(groups.values()),
                arms=[_choices([r for r in rows if r.meta["arm"] == i]) for i in (0, 1)],
                by_project={u: _matched([g for k, g in groups.items() if k[0] == u]) for u in projects},
                leave_project_out={u: _matched([g for k, g in groups.items() if k[0] != u])
                                   for u in projects})


def score(profile, pairs):
    """Accept ordered (trial, receipt) pairs. Provenance of sealed data belongs to record.finished."""
    groups, ends, ids = {}, [], set()
    for expected, (row, end) in zip(plan(profile), pairs, strict=True):
        record.check(expected == {key: row[key] for key in expected}, "unexpected assignment or order")
        record.check(row.get("trial_id") == end.get("trial_id"), "misbound receipt")
        if "trial_id" in row:
            record.check(row["trial_id"] not in ids, "duplicate trial ID")
            ids.add(row["trial_id"])
        if "requested" in end:
            record.check((end["requested"], end["manifest"]) == PROFILES[profile], "profile drift")
        record.check(end["finish"] in ("length", "stop") and type(end["response"]) is str,
                     "invalid receipt")
        if "input_tokens" in end:
            record.check(end["input_tokens"] + end["output_tokens"] < row["options"]["num_ctx"],
                         "context cap")
        m = row["meta"]
        key = (m["uid"], m["family"], m["start"], m["producer"])
        answer = parse(end)
        action = None if answer is None else m["labels"].index(answer)
        groups.setdefault(key, {})[m["arm"], m["swap"]] = Choice(m, action, predict(m))
        ends.append(end)
    record.check(len(groups) == 120 and all(len(g) == 4 for g in groups.values()), "incomplete quartet")
    record.check(not ids or len(ids) == len(ends), "partial trial IDs")
    result = dict(design=DESIGN, profile=profile, pooled=_summary(groups),
                  families={f: _summary({k: g for k, g in groups.items() if k[1] == f}) for f in FIELDS},
                  truncated=sum(end["finish"] == "length" for end in ends))
    if all("input_tokens" in end for end in ends):
        result["usage"] = dict(input_tokens=sum(end["input_tokens"] for end in ends),
                               output_tokens=sum(end["output_tokens"] for end in ends),
                               seconds=round(fsum(end["seconds"] for end in ends), 6))
    return result
