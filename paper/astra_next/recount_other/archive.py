"""Verify immutable plan bytes and closed receipt chains without the collector."""
import gzip
import hashlib
import json
import math
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261215
BISHKEK = timezone(timedelta(hours=6))

# SHA-256 of the exact local freeze.json bytes examined before collection.
# Each file pins the uncompressed plan, model manifest and all frozen sources.
FREEZE = {
    "crossed_t": "2b6081d2d749cbaad8f73ed482154f44a43b766e57483c7ab24ef6395687ce6a",
    "crossed_g": "e64aa3f62c777434cece4bc39fc0bd6c49c2b537bb2d4ebb5a6e16338d848269",
    "cycle_q": "c252c791817f5391acdbd7a9715168154fa6d18efa33efd51fef3931aa14ae1a",
    "cycle_g": "c90724fc180078912ddead29c86c63c95b553899c9e8a2fe5a1409699590dcbe",
    "cycle_t": "d5f198da31e62701b94c438fc5392c7637cbbaa36272cbf430a0ae5dcb346e01",
    "js_transfer_t": "04feacaf66627c92a127a7d742f55762d98af9c1d85abe6d7a5a424fef69d0ed",
    "js_transfer_g": "cfa72e82338a69975fdf8737aab20861600deb0728d6770a8f1ea970725c22ce",
    "panel_t": "bef26b6082b64ba6a6063f9ca02c29bf12945b09e799c18d99840016b01d68a7",
    "panel_g": "2eae1aeabe5d69b728a7edad89b9f092a6c88a3e46b0a10f90eadde1db89caec",
    "panel_q": "84608665a2b4db7fa3b7f8f2b3c9deb7d6da22711ff746e1062544f792d107e5",
}
WAVES = tuple(w for w in FREEZE if not w.startswith("panel_"))
COUNT = {"crossed": 3584, "cycle": 768, "js_transfer": 560, "panel": 3680}
SCHEMA = {
    "type": "object", "properties": {"answer": {"type": "string", "enum": ["A", "B"]}},
    "required": ["answer"], "additionalProperties": False,
}
LIMITS = {
    "crossed": "2026-12-16T08:40:00+00:00",
    "cycle": "2026-12-16T08:15:00+00:00",
    "js_transfer": "2026-12-16T08:35:00+00:00",
    "panel": "2026-12-15T20:00:00+00:00",
}


class AuditError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise AuditError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(pairs) == len(obj), "duplicate JSON key")
    return obj


def reject_constant(_):
    raise AuditError("nonfinite JSON number")


def loads(s):
    return json.loads(s, object_pairs_hook=unique, parse_constant=reject_constant)


def encode(value, *, ascii_only=False, ordered=False):
    return json.dumps(value, ensure_ascii=ascii_only, sort_keys=not ordered,
                      allow_nan=False, separators=(",", ":")).encode("utf-8")


def sha(data):
    return hashlib.sha256(data.encode("utf-8") if isinstance(data, str) else data).hexdigest()


def stamp(s):
    t = datetime.fromisoformat(s)
    require(t.utcoffset() == timedelta(0), "expected UTC timestamp")
    return t


def request(row, model):
    wire = {"model": model, "messages": [{"role": "user", "content": row["prompt"]}],
            "options": row["options"], "stream": False, "keep_alive": "3m"}
    if row["schema"] is not None:
        wire["format"] = row["schema"]
    return wire


@dataclass
class Plan:
    header: dict
    rows: list

    @property
    def wave(self):
        return self.header["wave"]

    @property
    def family(self):
        return self.wave.rsplit("_", 1)[0]

    def summary(self):
        lengths = [len(r["prompt"].encode("utf-8")) for r in self.rows]
        # Sort away assignment order. Neither model identifier nor trial ID
        # enters this fingerprint of the shared input multiset.
        common = sorted(sha(encode([r[k] for k in ("meta", "options", "schema", "prompt")]))
                        for r in self.rows)
        return {
            "model": self.header["model"], "manifest": self.header["manifest"],
            "freeze_file_sha256": FREEZE[self.wave], "plan_sha256": self.header["plan_sha256"],
            "sources_checked": len(self.header["sources"]), "assignments": len(self.rows),
            "distinct_prompts": len({r["prompt"] for r in self.rows}),
            "prompt_bytes_min_max": [min(lengths), max(lengths)],
            "maximum_output_tokens": self.header["maximum_output_tokens"],
            "input_multiset_sha256": sha(encode(common)),
        }


def plan(root, wave):
    folder = root / "runs" / wave
    raw = (folder / "freeze.json").read_bytes()
    require(sha(raw) == FREEZE[wave], f"{wave} freeze changed")
    h = loads(raw)
    family = wave.rsplit("_", 1)[0]
    require(h["wave"] == wave and h["count"] == COUNT[family]
            and h["seed"] == SEED and h["ollama"] == "0.35.0", f"{wave} header mismatch")
    stamp(h["frozen_utc"])
    for name, digest in h["sources"].items():
        path = (root / name).resolve()
        require(path.is_relative_to(root.resolve()) and sha(path.read_bytes()) == digest,
                f"{wave} source drift in {name}")
    rows, ids = [], set()
    checksum = hashlib.sha256()
    budget = 0
    with gzip.open(folder / "plan.jsonl.gz", "rb") as f:
        for index, line in enumerate(f, 1):
            row = loads(line)
            checksum.update(line)
            where = f"{wave} assignment {index}"
            require(line == encode(row) + b"\n", f"{where} noncanonical plan")
            meta, prompt = row["meta"], row["prompt"]
            file_edit = family == "js_transfer" and meta["mode"] == "edit"
            cap = 512 if file_edit else 32
            schema = None if file_edit else SCHEMA
            trial_id = sha(encode([wave, meta]))[:24]
            expected = {
                "position": index, "meta": meta, "prompt": prompt,
                "options": {"temperature": 0, "num_ctx": 2048, "num_predict": cap, "seed": SEED},
                "schema": schema, "trial_id": trial_id, "prompt_sha256": sha(prompt),
                "request_sha256": sha(encode(request(row, h["model"]))),
            }
            require(encode(expected) == encode(row) and trial_id not in ids
                    and 0 < len(prompt.encode()) < 8192, f"{where} invalid request")
            ids.add(trial_id)
            budget += cap
            rows.append(row)
    require(len(rows) == h["count"] and budget == h["maximum_output_tokens"]
            and checksum.hexdigest() == h["plan_sha256"], f"{wave} plan or budget drift")
    if family != "panel":
        require(len({r["prompt"] for r in rows}) == len(rows), f"{wave} duplicate request")
    return Plan(h, rows)


def check_closed(root, waves):
    """Check every required seal before opening even one response archive."""
    required = list(waves) + ["panel_" + w[-1] for w in waves if w.startswith("cycle_")]
    for name in required:
        folder = root / "runs" / name
        require((folder / "seal.json").is_file(), f"{name} is unsealed")
        require((folder / "events.jsonl.gz").is_file(), f"{name} lacks sealed events")
        if name.startswith("js_transfer_"):
            require((root / "js_transfer" / f"grades_{name[-1]}.json.gz").is_file(),
                    f"{name} lacks archived evaluator receipts")


def check_pair(h, row, first, last, previous, earliest):
    where = f"{h['wave']} receipt {row['position']}"
    fixed = {k: row[k] for k in ("position", "trial_id", "options", "prompt_sha256", "request_sha256")}
    fixed.update(attempt_id=row["trial_id"] + "-1", requested=h["model"], manifest=h["manifest"],
                 ollama=h["ollama"], started_utc=first["started_utc"], previous=previous, resent=False)
    require(encode(first) == encode(dict(fixed, status="started")), f"{where} bad start or chain")
    require(encode({k: last[k] for k in fixed}) == encode(fixed)
            and last["status"] == "received" and last["reported"] == h["model"],
            f"{where} bad completion")
    require(type(last["response"]) is str and sha(last["response"]) == last["response_sha256"]
            and last["finish"] in ("stop", "length"), f"{where} invalid response receipt")
    inp, out = last["input_tokens"], last["output_tokens"]
    require(type(inp) is int and type(out) is int and inp > 0 and 0 <= out <= row["options"]["num_predict"]
            and inp + out < row["options"]["num_ctx"], f"{where} token budget")
    duration = last["seconds"]
    require(type(duration) in (int, float) and math.isfinite(duration) and duration >= 0,
            f"{where} invalid elapsed time")
    start, stop = stamp(first["started_utc"]), stamp(last["finished_utc"])
    require(earliest <= start <= stop, f"{where} UTC order")
    return start, stop


def events(root, roster):
    """Only read complete, sealed archives. Never open a live JSONL journal."""
    h = roster.header
    folder = root / "runs" / roster.wave
    seal_bytes = (folder / "seal.json").read_bytes()
    seal = loads(seal_bytes)
    initial = sha(encode(h))
    require(set(seal) == {"count", "freeze", "events"} and seal["freeze"] == initial
            and type(seal["count"]) is int and seal["count"] == len(roster.rows) == h["count"],
            f"{roster.wave} incomplete or unbound seal")
    previous, earliest = initial, stamp(h["frozen_utc"])
    lower = stamp("2026-12-15T18:00:00+00:00") if roster.family == "cycle" else earliest
    upper = stamp(LIMITS[roster.family])
    receipts = []
    digest = hashlib.sha256()
    early = late = 0
    with gzip.open(folder / "events.jsonl.gz", "rb") as f:
        for row in roster.rows:
            pair = []
            for _ in range(2):
                line = f.readline()
                require(bool(line), f"{roster.wave} missing receipt")
                entry = loads(line)
                require(encode(entry) + b"\n" == line, f"{roster.wave} noncanonical event")
                digest.update(line)
                pair.append(entry)
            first, last = pair
            start, earliest = check_pair(h, row, first, last, previous, earliest)
            early += start < lower
            late += start >= upper
            previous = sha(encode(last))
            receipts.append(last)
        require(not f.read(1), f"{roster.wave} extra events")
    require(digest.hexdigest() == seal["events"], f"{roster.wave} event digest mismatch")
    return receipts, {
        "count": len(receipts), "seal_file_sha256": sha(seal_bytes), "events_sha256": seal["events"],
        "started_utc": receipts[0]["started_utc"], "finished_utc": receipts[-1]["finished_utc"],
        "starts_before_window": early, "starts_at_or_after_cutoff": late,
        "length_stops": sum(r["finish"] == "length" for r in receipts),
        "input_tokens": sum(r["input_tokens"] for r in receipts),
        "output_tokens": sum(r["output_tokens"] for r in receipts),
        "maximum_context_used": max(r["input_tokens"] + r["output_tokens"] for r in receipts),
    }
