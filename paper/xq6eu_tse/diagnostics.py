"""Matched changes by evidence, presentation and format. No model calls."""
from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction as F

from design import ARMS, BITS, PROFILES
from estimands import evaluate, mean, modal, percent, posterior, weights
from records import PIDS, require
from streams import VALID, INVALID, UNKNOWN


def matches(t):
    """The label-only comparison also swaps menu letters to hold setting order fixed."""
    if t.menu == 0:
        yield "menu", t._replace(menu=1)
    if t.flip == 0:
        yield "flip", t._replace(flip=1)
        yield "label_only", t._replace(flip=1, menu=1-t.menu)
    if t.first == 0:
        yield "first", t._replace(first=1)
    if t.obs == 0:
        yield "observation", t._replace(obs=1)
    if t.rate == 1:
        yield "rate", t._replace(rate=9)


def row_pairs(bank, panel):
    for key in PROFILES:
        records = bank["main", key]
        for t, x in records.items():
            if t.arm not in ARMS:
                continue
            c = panel[t.pid]
            for axis, u in matches(t):
                y = records[u]
                valid = x.state == y.state == VALID
                changed = valid and x.choice != y.choice
                diff = int(changed)*sum(c.mask)
                equal_law = axis not in ("rate", "observation")
                require(not equal_law or weights(t) == weights(u), "unmatched evidence")
                # Positive when the second layout has less expected mismatch.
                gain = ((evaluate(c, t, x).loss - evaluate(c, u, y).loss)
                        if valid and equal_law else None)
                a, b = modal(t), modal(u)
                yield dict(profile=key, project=t.pid, arm=t.arm, axis=axis,
                           comparison="presentation" if equal_law else "evidence",
                           n=1, valid=int(valid), changed=int(changed), any_output=int(diff > 0),
                           outputs=diff, checked=8*int(valid), mask=int(changed and c.both and diff > 0),
                           worse=int(gain is not None and gain < 0), better=int(gain is not None and gain > 0),
                           follows_first=int(changed and axis == "first" and x.choice == 0),
                           follows_second=int(changed and axis == "first" and x.choice == 1),
                           decisive=int(a is not None and b is not None),
                           both_modal=int(valid and a is not None and (x.choice, y.choice) == (a, b)),
                           neither_modal=int(valid and a is not None and (x.choice != a and y.choice != b)),
                           absolute_gain=abs(gain) if gain is not None else F(0))


def aggregate_pairs(pairs, per_project=False):
    groups = defaultdict(Counter)
    for row in pairs:
        names = (row["profile"],) if per_project else (row["profile"], "panel")
        for name in names:
            k = (name, row["project"] if per_project else "all", row["arm"], row["axis"], row["comparison"])
            groups[k].update({a: x for a, x in row.items() if isinstance(x, (int, F))})
    for (profile, pid, arm, axis, kind), group in sorted(groups.items()):
        shift = group.pop("absolute_gain")
        valid = group["valid"]
        has_modal = group["decisive"] > 0
        group["both_modal"] = group["both_modal"] if has_modal else None
        group["neither_modal"] = group["neither_modal"] if has_modal else None
        yield dict(profile=profile, project=pid, arm=arm, axis=axis, comparison=kind, **group,
                   excluded=group["n"]-valid, stable_pct=percent(F(valid-group["changed"], valid)) if valid else None,
                   mean_absolute_pp=percent(shift/valid) if valid and kind == "presentation" else None)


def layouts(bank):
    groups = defaultdict(list)
    for name in PROFILES:
        for t, d in bank["main", name].items():
            if t.arm in ARMS:
                groups[name, t.arm, t.pid, t.obs, t.rate].append((d.choice, modal(t)))
    for (k, arm, pid, obs, rate), choices in sorted(groups.items()):
        is_modal = choices[0][1] is not None
        n = len(choices)
        valid = sum(x is not None for x, _ in choices)
        hits = sum(x == y and y is not None for x, y in choices)
        yield dict(profile=k, project=pid, arm=arm, observation=obs, rate=rate, n=n, valid=valid,
                   same_file=int(valid == n and len({a for a, _ in choices}) == 1),
                   all_correct=int(hits == n) if is_modal else None, correct=hits if is_modal else None)


def layout_totals(items):
    for key in (*PROFILES, "panel"):
        for arm in ARMS:
            for shared in BITS:
                rows = [r for r in items if (key == "panel" or r["profile"] == key)
                        and r["arm"] == arm and (r["observation"] == 2) == shared]
                decisive = arm != "hidden" and not shared
                yield dict(profile=key, arm=arm, shared=shared, groups=len(rows),
                           consistent=sum(r["same_file"] for r in rows), decisions=sum(r["n"] for r in rows),
                           all_modal=sum(r["all_correct"] for r in rows) if decisive else None,
                           correct=sum(r["correct"] for r in rows) if decisive else None)


def disclosure(bank, panel):
    """Link each hidden launch to its two stated counterparts at the same true rates."""
    for name in PROFILES:
        ledger = bank["main", name]
        for t, base in ledger.items():
            if t.arm != "hidden":
                continue
            c = panel[t.pid]
            d = sum(c.mask)
            one, nine = [ledger[t._replace(arm="stated", rate=r)] for r in (1, 9)]
            require(all(x.state == VALID for x in (base, one, nine)), "valid-only disclosure table")
            changes = sum(v.choice != base.choice for v in (one, nine))
            if c.ambiguous:
                direction = "shared_same" if one.choice == nine.choice else "shared_change"
            elif one.choice == nine.choice:
                direction = "repeat"
            else:
                direction = "correct" if nine.choice == t.obs else "reversed"
            direct = []
            improved = worse = 0
            for rho, shown in ((1, one), (9, nine)):
                law = posterior(t, rho)
                require(law == weights(shown.task), "unmatched true request weights")
                gain = (law[1-base.choice] - law[1-shown.choice])*F(d, 8)
                direct.append(gain)
                improved += int(gain > 0)
                worse += int(gain < 0)
            identity = F(d, 20) * (int(direction == "correct") - int(direction == "reversed"))
            require(mean(direct) == identity, "rate-pair identity")
            yield dict(profile=name, project=t.pid, flip=t.flip, menu=t.menu, observation=t.obs,
                       hidden=base.index, r10=one.index, r90=nine.index, file_hidden=base.choice,
                       file_r10=one.choice, file_r90=nine.choice, type=direction, changed=changes,
                       improved=improved, worse=worse, changed_outputs=d*changes, masked=changes*int(c.both),
                       distinguishing=d, gain=identity)


def reversal_summary(records):
    for k in ("panel", *PROFILES):
        for shared in BITS:
            rows = [x for x in records if (k == "panel" or x["profile"] == k)
                    and (x["observation"] == 2) == shared]
            counts = Counter(r["type"] for r in rows)
            yield dict(profile=k, shared=shared, pairs=len(rows), same=counts["repeat"]+counts["shared_same"],
                       correct=counts["correct"] if not shared else None,
                       reversed=counts["reversed"] if not shared else None,
                       changes_ambiguous=counts["shared_change"] if shared else None,
                       hidden_stated_pairs=2*len(rows), changed=sum(r["changed"] for r in rows),
                       improved=sum(r["improved"] for r in rows), worse=sum(r["worse"] for r in rows),
                       masked=sum(r["masked"] for r in rows), outputs=sum(r["changed_outputs"] for r in rows),
                       opportunities=16*len(rows), delta_pp=percent(mean(r["gain"] for r in rows)))


def formats(bank, panel):
    by_group = defaultdict(list)
    for (mode, key), ledger in bank.items():
        if mode == "main":
            continue
        ref = "olmo" if key == "think" else key
        for task, alt in ledger.items():
            c = panel[task.pid]
            primary = bank["main", ref][task]
            both = primary.state == alt.state == VALID
            change = both and primary.choice != alt.choice
            if task.arm in ARMS:
                base_loss = evaluate(c, task, primary).loss
                new_loss = evaluate(c, task, alt).loss
            else:
                expected = task.target ^ (task.flip if task.arm == "copy" else 0)
                base_loss = F(int(primary.choice != expected))
                new_loss = F(int(alt.choice != expected)) if alt.state not in UNKNOWN else None
            by_group[mode, key, ref, task.arm].append(
                (task.pid, both, change, change*sum(c.mask), alt, base_loss, new_loss))
    for (mode, key, ref, arm), entries in sorted(by_group.items()):
        ids = sorted({a[0] for a in entries})
        missing = sum(x[4].state in UNKNOWN for x in entries)
        def aggregate(index):
            return mean(mean(r[index] for r in entries if r[0] == pid) for pid in ids)
        first, second = aggregate(5), None if missing else aggregate(6)
        yield dict(mode=mode, profile=key, compared_to=ref, arm=arm, projects=len(ids), n=len(entries),
                   valid=sum(x[1] for x in entries), changed=sum(x[2] for x in entries),
                   output_changes=sum(x[3] for x in entries), missing=missing,
                   better=sum(r[1] and r[5] > r[6] for r in entries),
                   worse=sum(r[1] and r[5] < r[6] for r in entries),
                   invalid=sum(x[4].state == INVALID for x in entries),
                   empty=sum(x[4].raw == "" for x in entries),
                   empty_length=sum(x[4].raw == "" and x[4].finish == "length" for x in entries),
                   base_loss_pct=percent(first), alternative_loss_pct=percent(second),
                   delta_pp=percent(first-second) if second is not None else None)


def repeat_order(bank, panel):
    for key in (*PROFILES, "panel"):
        for mode in ("repeat", "table"):
            changes = Counter()
            for profile in PROFILES if key == "panel" else (key,):
                original, alt = bank["main", profile], bank[mode, profile]
                for t in alt:
                    if t.first != 0:
                        continue
                    u = t._replace(first=1)
                    changes["sets"] += 1
                    a, b, x, y = (series[row].choice for series in (original, alt) for row in (t, u))
                    if None in (a, b, x, y):
                        continue
                    changes["valid"] += 1
                    changes["fixed_prompt_changes"] += int(a != x)+int(b != y)
                    changes["original"] += int(a != b)
                    changes["alternative"] += int(x != y)
                    changes["original_only"] += int(a != b and x == y)
                    changes["alternative_only"] += int(a == b and x != y)
                    changes["same_direction"] += int(a != b and (a, b) == (x, y))
                    changes["opposite"] += int(a != b and (b, a) == (x, y))
                    changes["both_pass_same"] += int(a != b and (a, b) == (x, y) and panel[t.pid].both)
            yield dict(profile=key, mode=mode, **changes)
