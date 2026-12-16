"""The public line and hash formats, independent of the producer."""
from dataclasses import dataclass
from datetime import datetime, timedelta
import gzip
from hashlib import sha256
import json
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def utc(value):
    date = datetime.fromisoformat(value)
    require(date.utcoffset() == timedelta(), "expected UTC")
    return date


def pack(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode()


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique)


def read(path):
    require(path.resolve() == path.absolute() and path.is_file(), f"missing or linked file {path}")
    return path.read_bytes()


def lines(raw):
    for line in raw.splitlines(keepends=True):
        obj = decode(line)
        require(pack(obj) + b"\n" == line, "noncanonical or incomplete line")
        yield obj


def sha(data):
    return sha256(data).hexdigest()


def wire_hash(model, prompt, options, schema):
    body = {"messages": [{"role": "user", "content": prompt}], "stream": False,
            "options": options, "model": model, "keep_alive": "3m"}
    if schema is not None:
        body["format"] = schema
    return sha(pack(body))


@dataclass(frozen=True)
class Roster:
    path: Path
    header: dict
    rows: list
    freeze_sha: str

    @classmethod
    def load(cls, path):
        header = read(path / "freeze.json")
        h = decode(header)
        data = gzip.decompress(read(path / "plan.jsonl.gz"))
        require(h["wave"] == path.name and h["seed"] == 20261215 and h["ollama"] == "0.35.0"
                and h["plan_sha256"] == sha(data), f"bad freeze {path.name}")
        utc(h["frozen_utc"])
        rows = list(lines(data))
        require(len(rows) == h["count"] and rows and
                sum(r["options"]["num_predict"] for r in rows) == h["maximum_output_tokens"],
                f"bad counts {path.name}")
        seen = set()
        for i, r in enumerate(rows, 1):
            trial = sha(pack([path.name, r["meta"]]))[:24]
            wire = wire_hash(h["model"], r["prompt"], r["options"], r["schema"])
            require(set(r) == {"position", "prompt", "schema", "meta", "trial_id", "options",
                               "request_sha256", "prompt_sha256"}
                    and type(r["position"]) is int and r["position"] == i and trial not in seen
                    and r["trial_id"] == trial and r["prompt_sha256"] == sha(r["prompt"].encode())
                    and r["request_sha256"] == wire, f"bad plan line {path.name} {i}")
            seen.add(trial)
        return cls(path, h, rows, sha(header))
