"""Check frozen orders and archived grades. Never execute the proposed function."""

from collections import Counter
from io import BytesIO
from itertools import product

from ..consistency_edit.trace import read, require, same
from ..recount_aux import cards, receipts
from ..recount_aux.common import PROJECTS, BITS
from ..recount_transfer import recount as edit


def design(profile, db):
    header, rows, sources = receipts.read_plan("clarify_" + profile)
    panel, _ = cards.audit("clarify", rows, db.cases, sources["clarify/clients.json"])
    projects = edit.shuffled(PROJECTS, "clarification")
    require(len(rows) == 1040, "clarification roster size")
    for i, uid in enumerate(projects):
        block = rows[104*i:104*(i+1)]
        require({r["meta"]["uid"] for r in block} == {uid}, "clarification project")
        pairs = edit.shuffled(product(BITS, repeat=2), profile, uid, "tickets")
        for row, (s, y) in zip(block[100:], pairs, strict=True):
            m = row["meta"]
            require((m["start"], m["confirmation"]) == (s, y), "ticket order")
            # Only the installation and explicit order survive the excerpt boundary.
            text = edit.presentation(db, dict(m, producer=0))
            prefix = text.split("Before the run each request is equally likely.", 1)[0]
            prefix = prefix.replace(" Installation gives no clue to the request.", "")
            expected = prefix + "Implementation order. Required mode: " + m["labels"][y] + ".\n" + edit.EDIT
            require(expected == row["prompt"], "ticket prompt " + row["trial_id"])
    return header, rows, panel


def verified(header, rows, seal, raw):
    """Accept ticket text only after checking the entire two-event-per-trial chain."""
    decisions = receipts.verify_events(header, rows, seal, BytesIO(raw))
    ends = [read(line) for line in raw.splitlines()[1::2]]
    require(all(e["input_tokens"] + e["output_tokens"] < r["options"]["num_ctx"]
                for r, e in zip(rows, ends, strict=True)), "context budget")
    require(len(decisions) == 1000 and len(ends) == 1040, "receipt counts")
    return ends, decisions


def rotation(received):
    orders = edit.shuffled(["tg"]*5 + ["gt"]*5, "clarification rotate")
    last = None
    for i, order in enumerate(orders):
        for p in order:
            records = received[p][104*i:104*(i+1)]
            first = edit.instant(records[0]["started_utc"])
            require(last is None or first >= edit.instant(last), "clarification block overlap")
            require(edit.instant(records[-1]["started_utc"]) < edit.instant("2026-12-16T06:30:00+00:00"),
                    "clarification collection deadline")
            last = records[-1]["finished_utc"]
    return last


def probe_group(i, phase, call, answers):
    if phase == "primary":
        return "shown" if i == 0 else "hidden" if i < 13 else "override"
    if call[1]:
        return "named"
    return "shared" if edit.encode(answers[0]) == edit.encode(answers[1]) else "different"


class Executions(edit.Executions):
    """Augment the independent transfer verifier with the archived test-level details."""

    def assess(self, uid, start, source):
        basic = super().assess(uid, start, source)
        wrapper = edit.program(source, self.db.cases[uid]["entry"])
        failures = [[], []]
        status = Counter()
        valid = {}
        for i, (call, targets, phase) in enumerate(self.db.probes[uid]):
            token = edit.probe_key(wrapper, call)
            result = self.db.controls[token] if token in self.db.controls else self.tests[token]
            label = probe_group(i, phase, call, targets)
            sides = valid.setdefault(label, [True, True])
            status[result["status"]] += 1
            for j in BITS:
                if result["status"] != "ok" or edit.encode(result["output"]) != edit.encode(targets[j]):
                    sides[j] = False
                    failures[j].append(i)
        detail = dict(file=basic["file"], groups=valid, errors=failures, status=dict(status),
                      all_calls_ok=set(status) == {"ok"})
        for key in ("primary", "independent", "complete"):
            detail[key] = [basic[key] == y for y in BITS]
        revision = self.db.revision(uid, start)
        key = edit.fingerprint([uid, revision, source])
        files = self.db.cases[uid]["files"]
        if source in files:
            receipt = self.db.references[f"{uid}-{revision}"][files.index(source)]
        else:
            receipt = self.trees[key] if key in self.used_trees else None
        passed = [i in basic["tree_goals"] for i in BITS]
        if receipt is None:
            require(not any(passed), "excluded tree passed")
            integration = dict(module=None, status="excluded", passes=passed, failed_tests=None)
        else:
            failed = sum(t["result"] != "passed" for t in receipt["tests"].values())
            integration = dict(module=receipt["module"], status=receipt["status"],
                               passes=passed, failed_tests=failed)
        return dict(details=detail, integration=integration, **{k: basic[k] for k in edit.STAGES})


def separate(rows, ends, decisions, bank):
    """Exactly four orders per project. No selector influences a grade."""
    choices = iter(decisions)
    menus, jobs, grouped = [], {}, {"ticket": [], "decision": []}
    for row, end in zip(rows, ends, strict=True):
        m = row["meta"]
        grouped[m["stage"]].append(end)
        if m["stage"] == "decision":
            selector = next(choices)
            same(m, selector.meta, row["trial_id"] + "/selector")
            menus.append(dict(m, trial_id=row["trial_id"], action=selector.value))
            continue
        key = (m["uid"], m["start"], m["confirmation"])
        require(key not in jobs, "duplicate job")
        try:
            decision = edit.decision(m, end, bank)
        except ValueError as exc:
            raise ValueError(f"ticket {row['trial_id']} {exc}") from exc
        jobs[key] = dict(m, trial_id=row["trial_id"], finish=end["finish"], **decision)
    require(set(jobs) == set(product(PROJECTS, BITS, BITS)) and len(menus) == 1000 and
            next(choices, None) is None, "incomplete workload")
    usage = {k: dict(assignments=len(group), truncated=sum(e["finish"] == "length" for e in group),
                     input_tokens=sum(e["input_tokens"] for e in group),
                     output_tokens=sum(e["output_tokens"] for e in group),
                     seconds=round(sum(e["seconds"] for e in group), 3))
             for k, group in grouped.items()}
    return menus, jobs, usage
