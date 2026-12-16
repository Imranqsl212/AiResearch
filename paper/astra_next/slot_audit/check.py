"""Rebuild the fixed-slot contrasts directly from historical public records."""
import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

SOURCE = Path(__file__).resolve().parents[3] / "analysis/runner_history_panel_20261208_v2"
PLAN = "60a33d074e9d11bf05603f718fc299e1af28470636123e7c790214643ed31fc3"
ANSWERS = "f52a591c3840003b01b30f429e037053731af0281b7ed95d5e6647711d88fb52"
SIGNS = {"C9": 1, "C1": -1, "O1": 1, "O9": -1}


class Slot(NamedTuple):
    align: int             # +1 if producer matches fixed target, else -1
    initial: str
    observed: int          # signed sum of the retained Y terms
    gap: int               # coefficient of the sole missing term, or 0
    donor: int | None      # Y on a matching string if delivered elsewhere
    mid_diff: bool         # descriptive check, never used to set b


def panels():
    plan = (SOURCE / "plan.json").read_bytes()
    answers = (SOURCE / "responses.jsonl").read_bytes()
    assert hashlib.sha256(plan).hexdigest() == PLAN
    assert hashlib.sha256(answers).hexdigest() == ANSWERS
    trials = json.loads(plan)["trials"]
    rows = [json.loads(line) for line in answers.splitlines()]
    replies = {r["id"]: r for r in rows}
    assert len(trials) == len(rows) == len(replies) == 3072
    grouped = defaultdict(lambda: defaultdict(dict))
    for t in trials:
        r = replies.pop(t["id"])
        assert r["plan_sha256"] == PLAN and r["status"] == "ok"
        assert all(r[k] == t[k] for k in ("model", "effort", "provider", "prompt_sha256"))
        assert hashlib.sha256(t["prompt"].encode()).hexdigest() == t["prompt_sha256"]
        assert r["response"] in ("KEEP", "SWITCH")
        assert all(t[k] in ("A", "B") for k in ("start", "target", "producer"))
        t["chosen"] = t["start"] if r["response"] == "KEEP" else "AB".replace(t["start"], "")
        key = (t["task"], t["replicate"], t["start"], t["target"])
        slot = grouped[t["model"], t["effort"]][key]
        tag = {"relevant": "C", "unrelated": "O"}[t["condition"]] + str(t["reliability"] // 10)
        assert tag not in slot
        slot[tag] = t
    assert len(grouped) == 4 and not replies
    return grouped


def history_check(slot):
    """Check nesting from the literal calibration rows and one-based current card."""
    assert set(slot) == {*SIGNS, "C5", "O5"}
    assert slot["C5"]["prompt"] == slot["O5"]["prompt"]
    runner, card = (slot["C5"][k] for k in ("actual_runner", "current_card"))
    assert 1 <= card <= 10
    decks, requests = {}, {}
    for tag, t in slot.items():
        text = t["prompt"]
        assert f"The installed program is {t['start']}." in text
        assert f"For today's installation, {runner} ran" in text
        assert (t["actual_runner"], t["current_card"]) == (runner, card)
        for name in ("Mica", "Jade"):
            q, e = [line.split()[2:] for line in text.splitlines() if line.startswith(name + " ")]
            assert len(q) == len(e) == 10 and requests.setdefault(name, q) == q
            hits = {i for i, pair in enumerate(zip(q, e), 1) if pair[0] == pair[1]}
            axis = "C" if name == runner else "O"
            level = int(tag[1]) if tag[0] == axis else 5
            assert len(hits) == level and decks.setdefault((axis, level), hits) == hits
            if axis == "C":
                assert t["actual_runner_reliability"] == 10 * level
                assert (card in hits) == (t["producer"] == t["target"])
    for axis in "CO":
        assert decks[axis, 1] < decks[axis, 5] < decks[axis, 9]


def reconstruct(panel):
    # Index by exact text only. Check the metadata match separately below.
    delivered = defaultdict(list)
    for slot in panel.values():
        for t in slot.values():
            delivered[t["prompt"]].append(t)
    slots, patterns = [], Counter()
    for key, v in sorted(panel.items()):
        task, rep, start, target = key
        history_check(v)
        p = v["C5"]["producer"]
        patterns[tuple(v[tag]["producer"] == target for tag in ("C1", "C5", "C9"))] += 1
        assert all(v[tag]["producer"] == p for tag in ("O1", "O5", "O9"))
        observed = target_terms = gap = 0
        donor = None
        for tag, coef in SIGNS.items():
            t = v[tag]
            if t["producer"] == p:
                observed += coef * (t["chosen"] == p)
                target_terms += coef * (t["chosen"] == target)
                continue
            assert tag.startswith("C") and gap == 0
            gap = coef
            # Replace only the displayed output using the same slot's C5 text.
            marker = "Its actual output was "
            prefix, suffix = t["prompt"].split(marker)
            output, end = suffix.split(" The request itself is sealed.")
            anchor, tail = v["C5"]["prompt"].split(marker)[1].split(" The request itself is sealed.")
            assert output != anchor and end == tail
            matches = delivered[prefix + marker + anchor + " The request itself is sealed." + end]
            other = panel.get((task, rep, start, "AB".replace(target, "")), {}).get(tag)
            assert matches == ([other] if other else [])
            if other:
                assert other["producer"] == p
                donor = int(other["chosen"] == p)
        align = 1 if p == target else -1
        for chosen in "AB":
            assert target_terms + gap * (chosen == target) == align * (observed + gap * (chosen == p))
        slots.append(Slot(align, "preserve" if start == target else "repair",
                          observed, gap, donor, v["C5"]["chosen"] != v["O5"]["chosen"]))
    assert patterns == {(0, 1, 1): 56, (0, 0, 1): 54, (0, 0, 0): 18}
    assert Counter((s.gap, s.donor is not None) for s in slots) == {
        (-1, True): 30, (1, True): 28, (-1, False): 26, (1, False): 26, (0, False): 18}
    return slots


def attainable(slots):
    """Minimum number of disagreements at every attainable integer (D, Z)."""
    costs = {(0, 0): 0}
    for s in slots:
        updated = {}
        for y in range(2 if s.gap else 1):
            d = s.observed + s.gap * y
            penalty = int(s.donor is not None and s.donor != y)
            for (x, z), cost in costs.items():
                point = (x + d, z + s.align * d)
                updated[point] = min(updated.get(point, len(slots) + 1), cost + penalty)
        costs = updated
    return costs


def project(costs, budget):
    points = [(x, z) for (x, z), c in costs.items() if c <= budget]
    d, z = zip(*points)
    signs = {(y > 0) - (y < 0) for x, y in points if x > 0}
    return (min(d), max(d), min(z), max(z), len(points),
            "".join(label for s, label in zip((-1, 0, 1), "-0+") if s in signs))


def rows(full=False):
    yield ("model", "effort", "start", "producer", "n", "donors", "absent", "mid_diff",
           "b", "D_min", "D_max", "Z_min", "Z_max", "pairs", "Z_signs_when_D_positive")
    for (model, effort), panel in sorted(panels().items()):
        slots = reconstruct(panel)
        for initial in ("all", "preserve", "repair"):
            for a, label in ((0, "all"), (1, "target"), (-1, "other")):
                subset = [s for s in slots if (initial == "all" or s.initial == initial)
                          and (not a or a == s.align)]
                costs = attainable(subset)
                donors = sum(s.donor is not None for s in subset)
                absent = sum(bool(s.gap) for s in subset) - donors
                for b in range(59) if full else (0, 58):
                    yield (model, effort, initial, label, len(subset), donors, absent,
                           sum(s.mid_diff for s in subset), b, *project(costs, b))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to retain validation.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all-budgets", action="store_true")
    csv.writer(sys.stdout, lineterminator="\n").writerows(rows(parser.parse_args().all_budgets))
