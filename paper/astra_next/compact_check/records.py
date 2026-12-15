"""Read local, canonical roster and event records without importing the collector."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
COMPACT = ROOT / "compact"
SEED = 20261215
PROFILES = {
    "g": ("granite4:micro", "89962fcc75239ac434cdebceb6b7e0669397f92eaef9c487774b718bc36a3e5f"),
    "t": ("qwen3:4b-instruct-2507-q4_K_M", "0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode("utf-8")


def compare(actual, expected, label):
    # True and 1 (likewise 1 and 1.0) must remain different in records and outputs.
    require(canonical(actual) == canonical(expected), f"disagreement at {label}")


def subset(actual, expected, label):
    for name, value in expected.items():
        require(name in actual, f"missing {label}.{name}")
        compare(actual[name], value, f"{label}.{name}")


def sha(data):
    return sha256(data.encode("utf-8") if isinstance(data, str) else data).hexdigest()


def key(obj):
    return sha(canonical(obj))


def unique(items):
    obj = dict(items)
    require(len(obj) == len(items), "duplicate JSON property")
    return obj


def read(data):
    return json.loads(data, object_pairs_hook=unique, parse_constant=reject_constant)


def reject_constant(_):
    raise ValueError("nonfinite JSON constant")


def regular(path):
    require(path.is_file() and path.resolve() == path and path.is_relative_to(ROOT),
            f"expected local regular file at {path}")
    return path


def raw(path):
    return regular(path).read_bytes()


def document(path):
    data = raw(path)
    return read(gzip.decompress(data) if path.suffix == ".gz" else data)


def unpack(content, count):
    lines = content.split(b"\n")
    require(lines.pop() == b"" and len(lines) == count, "line framing or count")
    rows = [read(line) for line in lines]
    require(all(canonical(row) == line for row, line in zip(rows, lines, strict=True)),
            "noncanonical JSON lines")
    return rows


def utc(text):
    stamp = datetime.fromisoformat(text)
    require(stamp.utcoffset() == timedelta(0), "non-UTC timestamp")
    return stamp


def trial(wave, i, msg, meta, options, schema):
    body = dict(model=PROFILES[wave[-1]][0], stream=False, keep_alive="3m", options=options,
                messages=[dict(role="user", content=msg)])
    if schema is not None:
        body["format"] = schema
    return dict(position=i, trial_id=key([wave, meta])[:24], meta=meta, prompt=msg,
                prompt_sha256=sha(msg), request_sha256=key(body), options=options, schema=schema)


@dataclass
class Roster:
    path: Path
    head: dict
    rows: list


def plan(path, size):
    wave = path.name
    head = document(path / "freeze.json")
    model, manifest = PROFILES[wave[-1]]
    subset(head, dict(count=size, wave=wave, seed=SEED, model=model, manifest=manifest,
                      ollama="0.35.0"), wave)
    utc(head["frozen_utc"])
    stream = gzip.decompress(raw(path / "plan.jsonl.gz"))
    require(sha(stream) == head["plan_sha256"], f"wrong {wave} plan digest")
    rows = unpack(stream, size)
    require(len({r["trial_id"] for r in rows}) == size, "duplicate assignment")
    compare(head["maximum_output_tokens"], sum(r["options"]["num_predict"] for r in rows),
            f"{wave} cap")
    for i, row in enumerate(rows, 1):
        compare(row, trial(wave, i, row["prompt"], row["meta"], row["options"], row["schema"]),
                f"{wave} trial {i}")
    return Roster(path, head, rows)


def chain(head, rows, stream, seal):
    compare(seal, dict(events=sha(stream), freeze=key(head), count=len(rows)), "event seal")
    events = unpack(stream, 2 * len(rows))
    previous, last = key(head), utc(head["frozen_utc"])
    for i, row in enumerate(rows):
        sent, got = events[2*i:2*i+2]
        fixed = dict(requested=head["model"], manifest=head["manifest"], ollama=head["ollama"],
                     attempt_id=row["trial_id"] + "-1", started_utc=sent["started_utc"],
                     previous=previous, resent=False)
        fixed.update({k: row[k] for k in
                      ("trial_id", "position", "prompt_sha256", "request_sha256", "options")})
        compare(sent, dict(fixed, status="started"), f"start {i+1}")
        require(got["finish"] in {"stop", "length"} and type(got["response"]) is str,
                "invalid response envelope")
        subset(got, dict(fixed, status="received", reported=head["model"],
                         response_sha256=sha(got["response"])), f"receipt {i+1}")
        require(set(got)-set(sent) == {"reported", "response", "response_sha256", "finish",
                "finished_utc", "input_tokens", "output_tokens", "python", "seconds",
                "load_ns", "prefill_ns", "decode_ns"}, "unexpected receipt fields")
        require(re.fullmatch(r"\d+\.\d+\.\d+\w*", got["python"]), "client version")
        for name in ("load_ns", "prefill_ns", "decode_ns"):
            require(got[name] is None or type(got[name]) is int and got[name] >= 0, name)
        require(type(got["seconds"]) in (float, int) and math.isfinite(got["seconds"])
                and got["seconds"] >= 0, "duration")
        require((Decimal(str(got["seconds"])) * 1_000_000) % 1 == 0, "sub-microsecond duration")
        a, b = got["input_tokens"], got["output_tokens"]
        require(type(a) is int and 0 < a < row["options"]["num_ctx"] and type(b) is int
                and 0 <= b <= row["options"]["num_predict"], "usage out of range")
        start, finish = utc(sent["started_utc"]), utc(got["finished_utc"])
        require(last <= start <= finish, "receipt chronology")
        last, previous = finish, key(got)
    return events[1::2]


def archived(roster):
    seal = document(roster.path / "seal.json")
    stream = gzip.decompress(raw(roster.path / "events.jsonl.gz"))
    return chain(roster.head, roster.rows, stream, seal)
