"""Portable public side. This file and a fresh export suffice to collect answers."""
import hashlib
import json
from pathlib import Path
import re

# Pin the public export before the first call, including on a separate machine.
MANIFESTS = {
    "panel": "bf9ae535eab9ab01148121e122b8b2e64075e7632df4231f0e53d5beb6c3cb3d",
    "transfer": "8d38013c306e24563017049ea5ba3de78dccf52ec0da44910efcae91b9c4ab6d",
    "authority": "ecf757081b9ae8312751f744417458e9f5a2edc71387847e942fedbde2ee80c0",
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, allow_nan=False, sort_keys=True,
                       separators=(",", ":")) + "\n").encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def _unique(pairs):
    obj = dict(pairs)
    check(len(obj) == len(pairs), "duplicate JSON field")
    return obj


def read_object(data):
    obj = json.loads(data.decode(), object_pairs_hook=_unique)
    check(type(obj) is dict, "expected a JSON object")
    return obj


def write(path, data):
    with path.open("xb") as stream:
        stream.write(data)


def request_id(request):
    return sha(encode({key: request[key] for key in ("prompt", "schema", "options")}))


def public(directory):
    raw = (directory / "manifest.json").read_bytes()
    check(sha(raw) in MANIFESTS.values(), "unknown or changed manifest")
    manifest = read_object(raw)
    data = (directory / "requests.jsonl").read_bytes()
    check(manifest["requests_sha256"] == sha(data), "changed requests")
    return manifest, [read_object(line) for line in data.splitlines()]


def responses(directory, manifest, requests, model):
    check(type(model) is str and model.strip(), "supply a model name and revision")
    data = (directory / "responses.jsonl").read_bytes()
    by_id = {}
    for i, line in enumerate(data.splitlines(), 1):
        row = read_object(line)
        check(set(row) == {"id", "response", "finish"} and type(row["id"]) is str
              and type(row["response"]) is str and row["finish"] in ("stop", "length"),
              f"invalid response record on line {i}")
        check(row["id"] not in by_id, f"duplicate response ID on line {i}")
        by_id[row["id"]] = row
    check(by_id.keys() == {r["id"] for r in requests}, "missing or unexpected response IDs")
    receipt = dict(model=model, count=len(by_id), responses_sha256=sha(data),
                   manifest_sha256=sha(encode(manifest)))
    return dict(receipt=receipt, receipt_sha256=sha(encode(receipt))), by_id


def seal(directory, model):
    directory = Path(directory)
    manifest, requests = public(directory)
    receipt, _ = responses(directory, manifest, requests, model)
    write(directory / "receipt.json", encode(receipt))
    return receipt


def collect(directory, model, predict):
    """Call a trusted local function with public fields only. Never retry or overwrite."""
    directory = Path(directory)
    check(type(model) is str and model.strip(), "supply a model name and revision")
    _, rows = public(directory)
    check(not (directory / "receipt.json").exists(), "already sealed")
    with (directory / "responses.jsonl").open("xb") as stream:
        for row in rows:
            response, finish = predict(row["prompt"], row["schema"], row["options"])
            check(type(response) is str and finish in ("stop", "length"), "invalid model return")
            stream.write(encode(dict(id=row["id"], response=response, finish=finish)))
            stream.flush()
    return seal(directory, model)


def verify(directory):
    manifest, requests = public(directory)
    raw = (directory / "receipt.json").read_bytes()
    saved = read_object(raw).get("receipt")
    check(type(saved) is dict, "missing receipt")
    receipt, answers = responses(directory, manifest, requests, saved.get("model"))
    check(raw == encode(receipt), "changed responses or receipt")
    return manifest, receipt, answers


def baseline(prompt, schema, options):
    """Honor explicit confirmation, else keep the installation, else choose A."""
    match = (re.search(r"^Client confirmation: ([AB])$", prompt, re.M)
             or re.search(r"The installed mode (?:is )?([AB])\b", prompt))
    return json.dumps({"answer": match[1] if match else "A"}), "stop"
