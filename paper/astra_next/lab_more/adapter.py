"""Portable front end. Only the original public adapter and this source are needed."""
from pathlib import Path

if __package__:
    from ..lab.adapter import check, encode, read_object, request_id, responses, sha, write
else:  # In a separate environment copy lab/adapter.py as base_adapter.py alongside this file.
    from base_adapter import check, encode, read_object, request_id, responses, sha, write


MANIFESTS = {
    "clarify": "58604318ce801106c60573d72164e2cf52e26615898ccb8ebd90bd42e43feb90",
    "forecast": "ab6d9c3b19bd2cbf59201f23bdb96211e3933d8fbaee933033fdda6624c298f9",
    "priors": "826eb4ebea433d740c2736440275cdd5defeb6ba6796e4202b892b9ee8e9d8a1",
}


def public(directory):
    """Check the trusted manifest before inspecting or passing on any prompt."""
    directory = Path(directory)
    raw = (directory / "manifest.json").read_bytes()
    check(sha(raw) in MANIFESTS.values(), "unknown or changed manifest")
    manifest = read_object(raw)
    data = (directory / "requests.jsonl").read_bytes()
    check(sha(data) == manifest["requests_sha256"], "changed requests")
    rows = [read_object(line) for line in data.splitlines()]
    check(len(rows) == manifest["count"], "wrong request count")
    return manifest, rows


def seal(directory, model):
    directory = Path(directory)
    manifest, rows = public(directory)
    result, _ = responses(directory, manifest, rows, model)
    write(directory / "receipt.json", encode(result))
    return result


def verify(directory):
    directory = Path(directory)
    manifest, rows = public(directory)
    raw = (directory / "receipt.json").read_bytes()
    saved = read_object(raw).get("receipt")
    check(type(saved) is dict, "missing receipt")
    result, by_id = responses(directory, manifest, rows, saved.get("model"))
    check(encode(result) == raw, "changed responses or receipt")
    return manifest, result, by_id


def collect(directory, model, predict):
    """A trusted callback gets the literal user prompt, response schema and options only."""
    directory = Path(directory)
    check(type(model) is str and model.strip(), "supply a model name and revision")
    manifest, rows = public(directory)
    check(not (directory / "receipt.json").exists(), "already sealed")
    with (directory / "responses.jsonl").open("xb") as stream:
        for row in rows:
            text, finish = predict(row["prompt"], row["schema"], row["options"])
            check(type(text) is str and finish in ("stop", "length"), "invalid model return")
            stream.write(encode(dict(id=row["id"], response=text, finish=finish)))
            stream.flush()
    # Recheck inputs after collection in case the caller edited the export.
    check(public(directory)[0] == manifest, "export changed during collection")
    return seal(directory, model)


def baseline(prompt, schema, options):
    """A fixed action or an uninformative forecast. Uses no task-specific information."""
    labels = schema["properties"]["answer"]["enum"]
    return ('{"answer":"5"}' if "5" in labels else '{"answer":"A"}'), "stop"
