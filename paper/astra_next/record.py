"""Immutable trial rosters, receipt validation and offline replay. No network imports."""
from datetime import datetime, timezone
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / "runs"
SEED = 20261215


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def check(truth, message):
    if not truth:
        raise ValueError(message)


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":"), sort_keys=True)


def digest(value):
    if isinstance(value, str):
        value = value.encode()
    return sha256(value).hexdigest()


def obj_hash(obj):
    return digest(dump(obj))


def create(path, data):
    """Exclusive writes. Never overwrite a manifest or a finished experiment."""
    if isinstance(data, str):
        data = data.encode()
    with path.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


def append(path, record):
    with path.open("ab") as f:
        f.write((dump(record) + "\n").encode())
        f.flush()
        os.fsync(f.fileno())


def spec(field="answer", values=None):
    item = {"type": "string"}
    if values:
        item["enum"] = list(values)
    return {"type": "object", "properties": {field: item}, "required": [field], "additionalProperties": False}


def trial(prompt, meta, schema=None, limit=32, ctx=2048):
    check(type(prompt) is str and prompt and len(prompt.encode()) < 4 * ctx, "invalid prompt")
    check(1 <= limit <= ctx // 2 and ctx in (2048, 4096), "context budget")
    options = dict(temperature=0, num_ctx=ctx, num_predict=limit, seed=SEED)
    return dict(prompt=prompt, meta=meta, schema=schema, options=options)


def wire(row, model):
    """The whitelist is the isolation boundary between private scoring metadata and the service."""
    body = dict(model=model, messages=[{"role": "user", "content": row["prompt"]}],
                options=row["options"], stream=False, keep_alive="3m")
    if row["schema"] is not None:
        body["format"] = row["schema"]
    return body


def build(wave, model, rows):
    keyset = set()
    plan = []
    for i, row in enumerate(rows, 1):
        check(set(row) == {"prompt", "meta", "schema", "options"}, "extra trial fields")
        key = obj_hash([wave, row["meta"]])[:24]
        check(key not in keyset, "duplicate assignment")
        keyset.add(key)
        plan.append(dict(row, position=i, trial_id=key, prompt_sha256=digest(row["prompt"]),
                         request_sha256=obj_hash(wire(row, model))))
    check(plan, "empty plan")
    return plan


def lines(rows):
    return "".join(dump(row) + "\n" for row in rows).encode()


def freeze(wave, model, manifest, rows, sources, design, root=ROOT, ollama="0.35.0"):
    check(re.fullmatch(r"[a-z0-9_-]+", wave) and re.fullmatch("[a-f0-9]{64}", manifest), "model or name")
    plan = build(wave, model, rows)
    content = lines(plan)
    bound = {}
    for name in sorted(set(sources)):
        path = (root / name).resolve()
        check(path.is_relative_to(root.resolve()) and path.is_file(), "unbound path")
        bound[name] = digest(path.read_bytes())
    header = dict(wave=wave, seed=SEED, design=design, count=len(plan), model=model, manifest=manifest,
                  ollama=ollama, plan_sha256=digest(content), frozen_utc=utc(), sources=bound,
                  maximum_output_tokens=sum(r["options"]["num_predict"] for r in plan))
    dest = root / "runs" / wave
    dest.mkdir(parents=True, exist_ok=False)
    create(dest / "plan.jsonl.gz", gzip.compress(content, mtime=0))
    create(dest / "freeze.json", json.dumps(header, indent=2, sort_keys=True) + "\n")
    return header


def frozen(path, root=ROOT):
    h = json.loads((path / "freeze.json").read_bytes())
    check(h["wave"] == path.name and h["seed"] == SEED, "wrong wave")
    for name, known in h["sources"].items():
        src = (root / name).resolve()
        check(src.is_relative_to(root.resolve()) and digest(src.read_bytes()) == known, "source drift " + name)
    content = gzip.decompress((path / "plan.jsonl.gz").read_bytes())
    check(digest(content) == h["plan_sha256"], "plan changed")
    items = [json.loads(x) for x in content.splitlines()]
    fields = ("meta", "prompt", "schema", "options")
    rebuilt = build(h["wave"], h["model"], [{k: t[k] for k in fields} for t in items])
    check(lines(rebuilt) == content and len(items) == h["count"], "roster drift")
    check(h["maximum_output_tokens"] == sum(r["options"]["num_predict"] for r in items), "budget drift")
    return h, items


def started(h, row, previous, at=None):
    return dict(trial_id=row["trial_id"], attempt_id=row["trial_id"] + "-1",
                position=row["position"], requested=h["model"], manifest=h["manifest"],
                ollama=h["ollama"], options=row["options"], prompt_sha256=row["prompt_sha256"],
                request_sha256=row["request_sha256"], started_utc=at or utc(),
                previous=previous, status="started", resent=False)


def check_pair(h, row, start, end, previous, earliest):
    check(start == started(h, row, previous, start["started_utc"]), "unexpected start or trial order")
    for k, value in start.items():
        check(k == "status" or end[k] == value, "inconsistent " + k)
    check(end["status"] == "received", "nonterminal receipt, manual review required")
    check(end["reported"] == h["model"], "unexpected reported model")
    check(isinstance(end["response"], str) and digest(end["response"]) == end["response_sha256"],
          "response digest mismatch")
    check(end["finish"] in ("stop", "length"), "unexpected finish")
    check(0 < end["input_tokens"] < row["options"]["num_ctx"], "input count")
    check(0 <= end["output_tokens"] <= row["options"]["num_predict"], "output count")
    check(end["seconds"] >= 0, "negative duration")
    times = [datetime.fromisoformat(x) for x in (earliest, start["started_utc"], end["finished_utc"])]
    check(times == sorted(times) and all(t.utcoffset().total_seconds() == 0 for t in times), "UTC order")


def recover(h, items, data, complete=False):
    check(not data or data.endswith(b"\n"), "partial line")
    pairs = [json.loads(x) for x in data.splitlines()]
    check(len(pairs) % 2 == 0, "uncertain send, never automatically repeat")
    check(len(pairs) <= 2*len(items) and lines(pairs) == data, "unexpected events")
    previous, earliest = obj_hash(h), h["frozen_utc"]
    responses = []
    for i in range(0, len(pairs), 2):
        a, b = pairs[i:i+2]
        check_pair(h, items[i//2], a, b, previous, earliest)
        previous, earliest = obj_hash(b), b["finished_utc"]
        responses.append(b)
    if complete:
        check(len(responses) == h["count"], "missing assignments")
    return responses


def finished(path, root=ROOT):
    h, items = frozen(path, root)
    data = gzip.decompress((path / "events.jsonl.gz").read_bytes())
    seal = json.loads((path / "seal.json").read_bytes())
    check(seal == dict(freeze=obj_hash(h), events=digest(data), count=h["count"]), "receipt drift")
    return h, list(zip(items, recover(h, items, data, True), strict=True))
