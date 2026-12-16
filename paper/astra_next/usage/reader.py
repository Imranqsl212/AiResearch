"""Strict JSONL replay independent of the collector. Retain only accounting data."""
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re

from .protocols import DOCUMENTS, EXPECTED, OLLAMA, PROFILES, SEED, Study


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False,
                      separators=(",", ":")).encode()


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON field")
    return obj


def reject_constant(_):
    raise ValueError("non-finite JSON number")


def parse(data):
    obj = json.loads(data.decode(), object_pairs_hook=unique, parse_constant=reject_constant)
    require(type(obj) is dict, "expected JSON object")
    return obj


def is_hash(value):
    return type(value) is str and re.fullmatch("[a-f0-9]{64}", value) is not None


def positive(value):
    return type(value) is int and value > 0


def utc(s):
    require(type(s) is str, "timestamp type")
    t = datetime.fromisoformat(s)
    require(t.utcoffset() == timedelta(0) and s == t.isoformat(timespec="microseconds"), "UTC timestamp")
    return t


def regular(path):
    require(not path.is_symlink() and path.is_file(), "missing or indirect file " + path.name)
    return path


def lines(path, expected):
    checksum = sha256()
    with gzip.open(regular(path), "rb") as stream:
        for raw in stream:
            checksum.update(raw)
            obj = parse(raw)
            require(encode(obj) + b"\n" == raw, "noncanonical or incomplete JSON line")
            yield obj, digest(raw[:-1])
    require(checksum.hexdigest() == expected, "uncompressed SHA-256 mismatch for " + path.name)


@dataclass(frozen=True, slots=True)
class Assignment:
    position: int
    trial: str
    prompt: str
    request: str
    nbytes: int
    setting: tuple
    arm: str


@dataclass(frozen=True, slots=True)
class Receipt:
    start: datetime
    end: datetime
    elapsed_us: int
    input_tokens: int
    output_tokens: int
    finish: str
    python: str
    load_ns: int | None
    prefill_ns: int | None
    decode_ns: int | None


@dataclass
class Wave:
    header: dict
    profile: str
    study: Study | None
    rows: list[Assignment]
    receipts: list[Receipt] | None = None
    events_sha256: str | None = None

    @property
    def name(self):
        return self.header["wave"]


def options(ctx, cap):
    return {"num_ctx": ctx, "num_predict": cap, "seed": SEED, "temperature": 0}


def assignment(row, h, profile, position):
    require(set(row) == {"position", "trial_id", "prompt_sha256", "request_sha256", "prompt",
                         "options", "meta", "schema"}, "plan fields")
    require(positive(row["position"]) and row["position"] == position, "plan position")
    meta = row["meta"]
    require(type(meta) is dict and meta.get("profile", profile) == profile, "profile metadata")
    trial = digest(encode([h["wave"], meta]))[:24]
    require(row["trial_id"] == trial, "assignment ID")
    opts = row["options"]
    require(type(opts) is dict, "option type")
    ctx, cap = opts["num_ctx"], opts["num_predict"]
    require(type(ctx) is int and ctx in (2048, 4096) and positive(cap) and cap <= ctx // 2
            and encode(opts) == encode(options(ctx, cap)), "decoding settings")
    prompt = row["prompt"]
    require(type(prompt) is str and 0 < len(prompt.encode()) < 4 * ctx, "prompt byte bound")
    require(digest(prompt.encode()) == row["prompt_sha256"], "prompt digest")
    payload = {"messages": [{"role": "user", "content": prompt}], "options": opts,
               "model": h["model"], "stream": False, "keep_alive": "3m"}
    schema = row["schema"]
    kind = "text"
    if schema is not None:
        require(type(schema) is dict, "schema type")
        payload["format"] = schema
        kind = {("answer",): "answer", ("file",): "file"}.get(tuple(schema.get("required", [])), "other")
    require(digest(encode(payload)) == row["request_sha256"], "wire digest")
    arm = next((str(meta[k]) for k in ("arm", "interface", "mode", "family", "view", "stage")
                if k in meta), "all")
    return Assignment(position, trial, row["prompt_sha256"], row["request_sha256"],
                      len(prompt.encode()), (kind, ctx, cap), arm)


def plan(path, source_hashes, expected):
    h = parse(regular(path / "freeze.json").read_bytes())
    require(set(h) == {"count", "wave", "model", "manifest", "ollama", "seed", "design", "sources",
                       "frozen_utc", "plan_sha256", "maximum_output_tokens"}, "freeze fields")
    require(h["wave"] == path.name and re.fullmatch("[a-z0-9_-]+", path.name), "wave name")
    require(positive(h["count"]) and positive(h["maximum_output_tokens"]), "freeze totals")
    require(type(h["design"]) is str and h["design"] and type(h["seed"]) is int
            and h["seed"] == SEED and h["ollama"] == OLLAMA, "design, seed or service version")
    utc(h["frozen_utc"])
    sources = h["sources"]
    require(type(sources) is dict and all(is_hash(s) for s in sources.values())
            and all(sources.get(k) == v for k, v in source_hashes.items()), "source binding")
    profile = next((p for p, pair in PROFILES.items() if pair == (h["model"], h["manifest"])), None)
    require(profile, "unrecognized profile or manifest")
    study, planned_profile = expected.get(path.name, (None, profile))
    require(profile == planned_profile and (not study or study.design == h["design"]), "wave protocol")
    if study and study.design in DOCUMENTS:
        document = DOCUMENTS[study.design]
        require(sources.get(document) == digest(regular(path.parent.parent / document).read_bytes()),
                "protocol source binding")
    rows = [assignment(row, h, profile, pos)
            for pos, (row, _) in enumerate(lines(path / "plan.jsonl.gz", h["plan_sha256"]), 1)]
    require(len(rows) == h["count"] and len({r.trial for r in rows}) == len(rows), "assignment coverage")
    require(sum(r.setting[2] for r in rows) == h["maximum_output_tokens"], "output budget")
    if study:
        counts = {(kind, study.context, cap): count for kind, cap, count in study.settings}
        require(Counter(r.setting for r in rows) == counts, "protocol setting counts")
    return Wave(h, profile, study, rows)


def receipt(start, end, h, row, previous, earliest):
    _, ctx, cap = row.setting
    expected = {"trial_id": row.trial, "attempt_id": row.trial + "-1", "position": row.position,
                "requested": h["model"], "manifest": h["manifest"], "ollama": h["ollama"],
                "options": options(ctx, cap), "prompt_sha256": row.prompt, "request_sha256": row.request,
                "started_utc": start["started_utc"], "previous": previous, "status": "started", "resent": False}
    require(encode(start) == encode(expected), "attempt, chain, model or assignment mismatch")
    extra = {"status", "reported", "response", "response_sha256", "finish", "input_tokens", "output_tokens",
             "seconds", "finished_utc", "python", "load_ns", "prefill_ns", "decode_ns"}
    require(set(end) == set(start) | extra and end["status"] == "received" and end["reported"] == h["model"],
            "terminal fields, status or model")
    expected["status"] = "received"
    require(encode({k: end[k] for k in expected}) == encode(expected), "changed start metadata")
    # Treat the returned bytes as opaque. Drop both fields after checking integrity.
    require(type(end["response"]) is str and digest(end["response"].encode()) == end["response_sha256"],
            "body checksum")
    t0, t1 = utc(start["started_utc"]), utc(end["finished_utc"])
    require(earliest <= t0 <= t1, "freeze or within-wave chronology")
    i, o = end["input_tokens"], end["output_tokens"]
    require(positive(i) and i < ctx and type(o) is int and 0 <= o <= cap, "token limits")
    require(end["finish"] in ("stop", "length"), "finish reason")
    require(type(end["python"]) is str and re.fullmatch(r"\d+\.\d+\.\d+\w*", end["python"]),
            "client Python version")
    phases = [end[k] for k in ("load_ns", "prefill_ns", "decode_ns")]
    require(all(v is None or (type(v) is int and v >= 0) for v in phases), "service timing")
    seconds = end["seconds"]
    require(type(seconds) in (float, int) and seconds >= 0, "client timing")
    us = Decimal(str(seconds)) * 1000000
    require(us == int(us), "client timing precision")
    return Receipt(t0, t1, int(us), i, o, end["finish"], end["python"], *phases)


def archive(path, wave):
    h = wave.header
    seal = parse(regular(path / "seal.json").read_bytes())
    previous = digest(encode(h))
    require(set(seal) == {"freeze", "count", "events"} and seal["freeze"] == previous
            and positive(seal["count"]) and seal["count"] == len(wave.rows) and is_hash(seal["events"]),
            "seal binding")
    earliest = utc(h["frozen_utc"])
    events = lines(path / "events.jsonl.gz", seal["events"])
    receipts = []
    for row in wave.rows:
        start, _ = next(events, (None, None))
        end, link = next(events, (None, None))
        require(start is not None and end is not None, "missing started/received pair")
        item = receipt(start, end, h, row, previous, earliest)
        receipts.append(item)
        previous, earliest = link, item.end
    require(next(events, None) is None, "extra events")
    wave.receipts, wave.events_sha256 = receipts, seal["events"]


def load(root: Path, mode, expected=EXPECTED):
    require(mode in ("plans", "partial", "complete"), "audit mode")
    runs = root / "runs"
    require(not runs.is_symlink() and runs.is_dir(), "missing runs directory")
    paths = sorted(p for p in runs.iterdir() if p.is_dir())
    require(paths and all(not p.is_symlink() for p in paths), "empty or indirect wave directory")
    missing = sorted(set(expected) - {p.name for p in paths})
    require(not missing, "missing frozen waves " + ", ".join(missing))
    if mode == "complete":
        pending = [p.name for p in paths if not (p / "seal.json").is_file()]
        require(not pending, "unsealed waves " + ", ".join(pending))
    source_hashes = {name: digest(regular(root / name).read_bytes()) for name in ("record.py", "collect.py")}
    waves, ids = [], set()
    for path in paths:
        try:
            wave = plan(path, source_hashes, expected)
            new_ids = {r.trial for r in wave.rows}
            require(ids.isdisjoint(new_ids), "duplicate assignment ID across waves")
            ids.update(new_ids)
            if mode != "plans":
                seal = path / "seal.json"
                require(not seal.is_symlink(), "indirect seal")
                if mode == "complete" or seal.exists():
                    archive(path, wave)
            waves.append(wave)
        except (KeyError, TypeError, ValueError, OSError, EOFError, OverflowError) as error:
            raise ValueError(f"{path.name} | {error}") from error
    return waves
