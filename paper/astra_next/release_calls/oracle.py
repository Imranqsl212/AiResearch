"""Expand a frozen six-task prediction table. No target package is imported or run."""

import argparse
from copy import deepcopy
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path

DATA = Path(__file__).with_name("oracle.json")
DIGEST = "808b648ee299ae33ca08a00a6c9b0de6d865c4f6fbd23648faf650d85ebda1bd"
RELEASES = ("old", "new")
MODES = ("omitted", "explicit_old", "explicit_new")


def load():
    """Return a fresh table. Reject changes since the predictions were fixed."""
    raw = DATA.read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("The prediction table does not match its recorded SHA-256")
    return json.loads(raw)


def records(task=None, release=None):
    """Yield individual, fresh JSON records. Release means 'old' or 'new'."""
    data = load()
    if release is not None and release not in RELEASES:
        raise ValueError(release)
    for name in ([task] if task is not None else data["tasks"]):
        spec = data["tasks"][name]
        for version in ([release] if release is not None else RELEASES):
            for case in spec["cases"]:
                for mode in MODES:
                    kwargs = dict(spec["kwargs"])
                    if mode != "omitted":
                        kwargs[spec["keyword"]] = spec["defaults"][mode.split("_")[1]]
                    expected_column = data["matrix"][version][mode]
                    yield deepcopy({
                        "task": name, "release": version, "ref": spec["refs"][version],
                        "id": case["id"], "mode": mode, "callable": spec["callable"],
                        "args": case["args"], "kwargs": kwargs,
                        "expected": case[expected_column],
                        "control": case["old"] == case["new"],
                    })


def bind(record, symbols=None):
    """Return args, kwargs. A caller provides the release-local symbols by full name."""
    args, kwargs = deepcopy((record["args"], record["kwargs"]))
    if record["task"] == "jsons":
        args[0] = datetime.fromisoformat(args[0])
        if args[0].tzinfo is None:
            raise ValueError("Fixed-offset timestamp required")
    for key, value in kwargs.items():
        if isinstance(value, dict):
            name = value["symbol"]
            if symbols is None or name not in symbols:
                raise KeyError("Supply the symbol from the tested release: " + name)
            kwargs[key] = symbols[name]
    return tuple(args), kwargs


def matches(expected, observed):
    """Both values are outcome objects with a sole 'return' or 'raises' key."""
    if set(expected) != set(observed) or len(expected) != 1:
        return False
    if "raises" in expected:
        return expected["raises"] == observed["raises"]
    a, b = expected["return"], observed["return"]
    if type(a) in (int, float):
        return type(b) in (int, float) and a == b
    if isinstance(a, dict):
        return (isinstance(b, dict) and a.keys() == b.keys()
                and all(type(b[k]) is int and a[k] == b[k] for k in a))
    return type(a) is type(b) and a == b


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", choices=load()["tasks"].keys())
    parser.add_argument("--release", choices=RELEASES)
    args = parser.parse_args()
    for record in records(args.task, args.release):
        print(json.dumps(record, ensure_ascii=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
