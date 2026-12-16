"""Seal, ledger, dispatch order and ticket drift checks. No live receipt recovery."""

from datetime import datetime, timedelta
import gzip
import math

from .plans import (WAVES, check, compact, decode, digest, frozen, obj_digest, order_key, schedule)
from .receipts import Evidence, delivery


def utc(value):
    time = datetime.fromisoformat(value)
    check(time.utcoffset() == timedelta(), "non-UTC timestamp")
    return time


def dispatch(header, row, start, previous):
    expected = {key: row[key] for key in ("trial_id", "position", "options", "prompt_sha256", "request_sha256")}
    expected.update(attempt_id=row["trial_id"] + "-1", requested=header["model"],
                    manifest=header["manifest"], ollama=header["ollama"], previous=previous,
                    started_utc=start["started_utc"], resent=False)
    check(compact(start) == compact(dict(expected, status="started")),
          f"{header['wave']} dispatch {row['position']}")
    return expected


def verify_log(header, rows, blob, *, complete):
    lines = blob.splitlines(keepends=True)
    count, trailing = divmod(len(lines), 2)
    check(not trailing and count <= len(rows) and (not complete or count == len(rows)),
          f"{header['wave']} unpaired, missing or extra events")
    previous, earliest = obj_digest(header), utc(header["frozen_utc"])
    replies = []
    for i, row in enumerate(rows[:count]):
        pair = lines[2 * i:2 * i + 2]
        start, end = map(decode, pair)
        where = f"{header['wave']} {i + 1}"
        check(pair == [compact(start) + b"\n", compact(end) + b"\n"], where + " serialization")
        expected = dispatch(header, row, start, previous)
        expected.update(status="received", reported=header["model"])
        check(compact({k: end[k] for k in expected}) == compact(expected), where + " reply identity")
        check(end["finish"] in ("stop", "length") and isinstance(end["response"], str) and
              digest(end["response"].encode()) == end["response_sha256"], where + " reply text")
        check(type(end["input_tokens"]) is int and 0 < end["input_tokens"] < row["options"]["num_ctx"]
              and type(end["output_tokens"]) is int and 0 <= end["output_tokens"] <= row["options"]["num_predict"],
              where + " token accounting")
        check(type(end["seconds"]) in (float, int) and math.isfinite(end["seconds"]) and end["seconds"] >= 0,
              where + " elapsed")
        check(earliest <= utc(start["started_utc"]) <= utc(end["finished_utc"]), where + " time order")
        previous, earliest = obj_digest(end), utc(end["finished_utc"])
        replies.append(end)
    return replies


def sealed(folder, header, rows):
    seal = decode((folder / "seal.json").read_bytes())
    blob = gzip.decompress((folder / "events.jsonl.gz").read_bytes())
    check(decode((folder / "freeze.json").read_bytes()) == header, f"{folder.name} archived header")
    check(digest(gzip.decompress((folder / "plan.jsonl.gz").read_bytes())) == header["plan_sha256"],
          f"{folder.name} archived plan")
    expected = {"freeze": obj_digest(header), "events": digest(blob), "count": len(blob.splitlines()) // 2}
    check(compact(seal) == compact(expected), f"{folder.name} seal")
    return verify_log(header, rows, blob, complete=True)


def snapshot(path, header, rows):
    """A terminal unresolved send has no score or inferred response."""
    lines = path.read_bytes().splitlines(keepends=True) if path.is_file() else []
    pending = lines.pop() if len(lines) % 2 == 1 else None
    replies = verify_log(header, rows, b"".join(lines), complete=False)
    if pending is None:
        return replies, []
    start = decode(pending)
    check(len(replies) < len(rows) and compact(start) + b"\n" == pending, "snapshot terminal line")
    dispatch(header, rows[len(replies)], start, obj_digest(replies[-1] if replies else header))
    return replies, [start]


def verify_order(design, plans, logs):
    total = sum(map(len, logs.values()))
    remaining = {wave: iter(logs[wave]) for wave in WAVES}
    earliest = None
    for pos, (block, wave) in enumerate(schedule(design)):
        for i in range(32):
            if pos * 32 + i >= total:
                return
            end = next(remaining[wave], None)
            check(end is not None and end["trial_id"] == plans[wave][block * 32 + i]["trial_id"],
                  "joint roster prefix")
            start = utc(end["started_utc"])
            check(start < utc(design["stop_utc"]), "dispatch after cutoff")
            check(start < utc(design["start_before"]) if earliest is None else start >= earliest,
                  "late launch or concurrent dispatch")
            if end["status"] == "started":
                check(pos * 32 + i == total - 1, "dispatch after unresolved start")
            else:
                earliest = utc(end["finished_utc"])
    check(total == 640, "joint roster length")


def account(ends, pending):
    return dict(dispatches=len(ends) + len(pending), received=len(ends), unresolved=len(pending),
                input_tokens=sum(e["input_tokens"] for e in ends),
                output_tokens=sum(e["output_tokens"] for e in ends),
                limits=sum(e["finish"] == "length" for e in ends),
                reaches_context=sum(e["input_tokens"] + e["output_tokens"] >= 4096 for e in ends),
                seconds=sum(e["seconds"] for e in ends))


def final_archives(root, headers, plans):
    """Require the final disposition first. Never look at a live roster journal."""
    folder = root / "wording"
    final = decode((folder / "final.json").read_bytes())
    check(final["pins_sha256"] == digest((folder / "rosters.sha256").read_bytes()), "ledger pins")
    check(final["assigned_rosters"] == 39 and final["combined"]["assigned"] == 39678 and
          final["combined"]["max_output_tokens"] == 4523392, "ledger ceilings")
    last = utc(final["as_of_utc"])
    first = max(utc(h["frozen_utc"]) for h in headers.values())
    logs, starts, usage = {}, {}, {}
    for wave, header in headers.items():
        base = folder / "rosters" / wave
        snap = folder / (wave + ".jsonl")
        if (base / "seal.json").is_file():
            check(not snap.exists(), "two archives for one roster")
            logs[wave], starts[wave] = sealed(base, header, plans[wave]), []
        else:
            check(not (base / "events.jsonl.gz").exists(), "unsealed archive")
            logs[wave], starts[wave] = snapshot(snap, header, plans[wave])
        usage[wave] = account(logs[wave], starts[wave])
        for event in logs[wave] + starts[wave]:
            check(first <= utc(event["started_utc"]) <= last and
                  utc(event.get("finished_utc", event["started_utc"])) <= last, "ledger time")
    verify_order(headers["wording_t"]["design"], plans,
                 {w: logs[w] + starts[w] for w in WAVES})
    received = sum(map(len, logs.values()))
    pending = sum(map(len, starts.values()))
    totals = final["wording"]["totals"]
    expected = dict(assigned=640, max_output_tokens=737280, received=received, unresolved=pending,
                    missing=640 - received, no_record=640 - received - pending)
    check(all(totals[k] == value for k, value in expected.items()), "ledger totals")
    status = final["wording"]["status"]
    check((status == "absent") == (received + pending == 0), "ledger presence")
    return logs, usage, status


def evaluate(plans, logs, bank):
    profiles, grades = {}, {}
    for wave, rows in plans.items():
        profiles[wave], grades[wave] = {}, {}
        for row, end in zip(rows[:len(logs[wave])], logs[wave], strict=True):
            check(row["trial_id"] == end["trial_id"], "trial identity")
            raw = bank.classify(row, end)
            grades[wave][row["trial_id"]] = raw
            key = order_key(row) + (row["meta"].get("arm", "000"),)
            check(key not in profiles[wave], "duplicate ticket")
            profiles[wave][key] = dict(delivery(raw), trial_id=row["trial_id"], finish=end["finish"],
                                       response_sha256=end["response_sha256"])
    return profiles, grades, bank.summary()


def baseline(root, refs, tickets, execution_file):
    """Take only the matched ticket endpoints after verifying both entire historical seals."""
    plans, logs = {}, {}
    for wave in WAVES:
        old_wave = "clarify_" + wave[-1]
        header, rows = frozen(root, old_wave)
        ends = sealed(root / "runs" / old_wave, header, rows)
        by_id = {e["trial_id"]: e for e in ends}
        plans[wave] = list(tickets[wave].values())
        logs[wave] = [by_id[r["trial_id"]] for r in plans[wave]]
    evidence = decode(gzip.decompress(execution_file.read_bytes()))
    return evaluate(plans, logs, Evidence(refs, evidence))[0]


def drift(current, previous):
    result = {}
    for wave in WAVES:
        result[wave] = {}
        for key, old in previous[wave].items():
            if key not in current[wave]:
                continue
            new = current[wave][key]
            result[wave][new["trial_id"]] = dict(
                previous_id=old["trial_id"], same_text=new["response_sha256"] == old["response_sha256"],
                same_guarded=new["guarded"] == old["guarded"], same_strict=new["strict"] == old["strict"],
                same_validity=new["accepted"] == old["accepted"], same_finish=new["finish"] == old["finish"])
    return result
