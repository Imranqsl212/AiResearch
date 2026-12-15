"""Independent reader for the on-disk trial and receipt formats."""
from dataclasses import dataclass
from datetime import datetime, timedelta
import gzip
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# SHA-256 of freeze.json bytes captured during the response-blind audit.
PINS = {
    "authority_g": "ce05ca25b5ad356212ac6389e2b239b816f05251b7baecff31f335b88b6498ff",
    "authority_t": "195681458b13f147e3b2a2dd3a5c4aa9263c7e76d18e9e4e9dd46b9a3c09a236",
    "clarify_g": "9d29e8d03096c632c725825a18867b2aebdef65e25e8f81f3dfb64b8094a409c",
    "clarify_t": "86851376da5e80a9679c1082454fad6764ac87bd3d5c2adb818c028662a51ab1",
    "forecast_g": "e9589b79098d8ddeb70dae1775c9c4274d41d755211aa89e374bbc680941f552",
    "forecast_t": "f0446d1bcbef3e5e43379cd0698766a162a780479d57d030f4e806875e47352a",
    "priors_g": "e338064b35fc05a4f416e5cc6a36c284d999fdf9ae782c1e9a69a1ef74da35d9",
    "priors_t": "4a0eec250bd6171ab6211c8e435d0da3ba5402e8b8c850442ba275085d44fb85",
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def _fields(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, "duplicate JSON field")
        obj[key] = value
    return obj


def _reject_constant(token):
    raise ValueError("nonfinite JSON value")


def parse(raw):
    return json.loads(raw, object_pairs_hook=_fields, parse_constant=_reject_constant)


def encode(obj):
    return json.dumps(obj, allow_nan=False, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":")).encode()


def digest(data):
    return sha256(data).hexdigest()


def canonical(line):
    value = parse(line)
    require(type(value) is dict and line == encode(value) + b"\n", "noncanonical JSONL")
    return value


def verify_row(header, row, index):
    require(set(row) == {"trial_id", "position", "meta", "options", "schema",
                         "request_sha256", "prompt", "prompt_sha256"}, "plan fields")
    require(type(row["position"]) is int and row["position"] == index, "plan order")
    wave = header["wave"]
    trial_id = digest(encode([wave, row["meta"]]))[:24]
    require(trial_id == row["trial_id"], "assignment digest")
    context = 2048 if wave.startswith("priors_") else 4096
    cap = 1152 if row["meta"].get("stage") == "ticket" else 32
    options = dict(num_predict=cap, temperature=0, num_ctx=context, seed=20261215)
    require(encode(row["options"]) == encode(options), "decoding options")
    prompt = row["prompt"].encode()
    require(0 < len(prompt) < 4 * context, "prompt size")
    require(digest(prompt) == row["prompt_sha256"], "prompt digest")
    request = {"model": header["model"], "options": options, "keep_alive": "3m",
               "messages": [{"content": row["prompt"], "role": "user"}], "stream": False}
    if row["schema"] is not None:
        request["format"] = row["schema"]
    require(digest(encode(request)) == row["request_sha256"], "wire request digest")


def read_plan(wave):
    require(wave in PINS, "unknown wave")
    directory = ROOT / "runs" / wave
    raw = (directory / "freeze.json").read_bytes()
    require(digest(raw) == PINS[wave], "changed freeze header")
    header = parse(raw)
    require(header["wave"] == wave and header["seed"] == 20261215, "wrong header")
    fixtures = {}
    for name, expected in header["sources"].items():
        path = (ROOT / name).resolve()
        require(path.is_relative_to(ROOT), "source path outside study")
        data = path.read_bytes()
        require(digest(data) == expected, f"source changed {name}")
        if name in ("upstream/cases.json", "clarify/clients.json"):
            fixtures[name] = parse(data)
    rows, ids, checksum = [], set(), sha256()
    with gzip.open(directory / "plan.jsonl.gz", "rb") as file:
        for i, line in enumerate(file, 1):
            checksum.update(line)
            row = canonical(line)
            verify_row(header, row, i)
            require(row["trial_id"] not in ids, "duplicate assignment")
            ids.add(row["trial_id"])
            rows.append(row)
    require(checksum.hexdigest() == header["plan_sha256"], "plan digest")
    require(len(rows) == header["count"], "plan length")
    require(sum(r["options"]["num_predict"] for r in rows) == header["maximum_output_tokens"],
            "output budget")
    return header, rows, fixtures


def answer(raw, finish, enum):
    if finish == "stop":
        try:
            obj = parse(raw.strip())
            if type(obj) is dict and set(obj) == {"answer"} and type(obj["answer"]) is str:
                if obj["answer"] in enum:
                    return obj["answer"]
        except (ValueError, RecursionError):
            pass
    return None


def _utc(text):
    when = datetime.fromisoformat(text)
    require(when.utcoffset() == timedelta(0), "non-UTC time")
    return when


@dataclass(frozen=True)
class Choice:
    meta: dict
    value: str | None
    input_tokens: int
    output_tokens: int
    seconds: float


def verify_events(header, rows, seal, file):
    """Consume a binary stream once. Nothing is returned until the full seal matches."""
    previous = digest(encode(header))
    require(set(seal) == {"count", "freeze", "events"} and seal["freeze"] == previous,
            "seal header digest")
    require(type(seal["count"]) is int and seal["count"] == len(rows) == header["count"],
            "seal count")
    earliest = _utc(header["frozen_utc"])
    checksum, choices = sha256(), []
    for i, row in enumerate(rows, 1):
        first, last = file.readline(), file.readline()
        require(first and last, f"missing receipt at {i}")
        checksum.update(first)
        checksum.update(last)
        start, end = canonical(first), canonical(last)
        common = {k: row[k] for k in ("trial_id", "options", "prompt_sha256", "request_sha256")}
        common.update(position=i, attempt_id=row["trial_id"] + "-1", requested=header["model"],
                      manifest=header["manifest"], ollama=header["ollama"], previous=previous,
                      resent=False, started_utc=start["started_utc"])
        require(encode(start) == encode(dict(common, status="started")), f"start mismatch at {i}")
        require(encode({k: end[k] for k in common}) == encode(common), f"end mismatch at {i}")
        require(end["status"] == "received" and end["reported"] == header["model"],
                f"incomplete receipt or wrong model at {i}")
        require(end["finish"] in ("stop", "length"), f"unknown finish at {i}")
        require(type(end["response"]) is str and
                digest(end["response"].encode()) == end["response_sha256"], f"response digest at {i}")
        finished = _utc(end["finished_utc"])
        require(earliest <= _utc(start["started_utc"]) <= finished, f"time order at {i}")
        tin, tout, seconds = end["input_tokens"], end["output_tokens"], end["seconds"]
        require(type(tin) is int and 0 < tin < row["options"]["num_ctx"] and
                type(tout) is int and 0 <= tout <= row["options"]["num_predict"] and
                tin + tout <= row["options"]["num_ctx"], f"token counts at {i}")
        require(type(seconds) in (float, int) and isfinite(seconds) and seconds >= 0,
                f"duration at {i}")
        if row["meta"].get("stage") != "ticket":
            enum = row["schema"]["properties"]["answer"]["enum"]
            value = answer(end["response"], end["finish"], enum)
            choices.append(Choice(row["meta"], value, tin, tout, seconds))
        previous, earliest = digest(last[:-1]), finished
    require(not file.read(1), "unexpected trailing receipt")
    require(checksum.hexdigest() == seal["events"], "event log digest")
    return choices


def read_sealed(header, rows):
    path = ROOT / "runs" / header["wave"]
    seal = parse((path / "seal.json").read_bytes())
    with gzip.open(path / "events.jsonl.gz", "rb") as file:
        return seal, verify_events(header, rows, seal, file)
