"""Only read sealed archives. Validate both new seals before opening any responses."""
import gzip
import json
import math

from .plans import START, STOP, serial_order
from .records import decode, lines, pack, read, require, sha, utc


def answer(end):
    if end["finish"] != "stop":
        return None
    try:
        # An object becomes a tuple of pairs. Arrays stay lists, and repeated keys survive.
        value = json.loads(end["response"].strip(), object_pairs_hook=tuple)
    except (ValueError, RecursionError):
        return None
    if value in ((("answer", "A"),), (("answer", "B"),)):
        return value[0][1]
    return None


def read_seal(roster):
    seal = decode(read(roster.path / "seal.json"))
    require(set(seal) == {"freeze", "events", "count"} and type(seal["count"]) is int
            and seal["freeze"] == sha(pack(roster.header)) and seal["count"] == len(roster.rows)
            and len(seal["events"]) == 64, f"bad seal {roster.path.name}")
    return seal


def unpack(roster, seal):
    raw = gzip.decompress(read(roster.path / "events.jsonl.gz"))
    require(sha(raw) == seal["events"], f"archive digest {roster.path.name}")
    records = iter(lines(raw))
    header = roster.header
    previous, earliest = seal["freeze"], utc(header["frozen_utc"])
    replies = []
    for row in roster.rows:
        start, end = next(records, None), next(records, None)
        where = f"{roster.path.name} position {row['position']}"
        require(start and end, "short archive " + where)
        fixed = {k: row[k] for k in ("position", "trial_id", "request_sha256", "prompt_sha256", "options")}
        fixed.update(resent=False, previous=previous, attempt_id=row["trial_id"] + "-1",
                     requested=header["model"], manifest=header["manifest"],
                     ollama=header["ollama"], started_utc=start["started_utc"])
        require(pack(start) == pack(dict(fixed, status="started")) and end["status"] == "received"
                and pack({k: end[k] for k in fixed}) == pack(fixed)
                and end["reported"] == header["model"], "unexpected receipt " + where)
        opts = row["options"]
        require(type(end["input_tokens"]) is int and 0 < end["input_tokens"] < opts["num_ctx"]
                and type(end["output_tokens"]) is int and 0 <= end["output_tokens"] <= opts["num_predict"]
                and type(end["seconds"]) in (float, int) and math.isfinite(end["seconds"])
                and end["seconds"] >= 0 and end["finish"] in {"stop", "length"}
                and sha(end["response"].encode()) == end["response_sha256"], "bad payload " + where)
        finished = utc(end["finished_utc"])
        require(earliest <= utc(start["started_utc"]) <= finished, "time reversal " + where)
        earliest, previous = finished, sha(pack(end))
        replies.append(end)
    require(next(records, None) is None, "extraneous receipts")
    return replies


def check_order(replies, earliest):
    first, cutoff = utc(START), utc(STOP)
    n = 0
    for wave, lo, hi in serial_order():
        block = replies[wave][lo:hi]
        require(len(block) == hi - lo, "missing deliveries")
        for reply in block:
            start, end = utc(reply["started_utc"]), utc(reply["finished_utc"])
            require((n or start < first) and earliest <= start <= end and start < cutoff,
                    "delivery outside serial order or timing window")
            earliest = end
            n += 1
    require(n == 4094, "incomplete delivery")


def read_archives(study):
    require(set(study.new) == {"g", "t"}, "both frozen plans required")
    rosters = {"rows_" + p: study.new[p] for p in "gt"}
    rosters.update(study.references)
    seals = {name: read_seal(roster) for name, roster in rosters.items()}
    replies = {name: unpack(roster, seals[name]) for name, roster in rosters.items()}
    latest = max([utc(r.header["frozen_utc"]) for r in study.new.values()] +
                 [utc(replies[name][-1]["finished_utc"]) for name in study.references])
    check_order(replies, latest)
    return replies
