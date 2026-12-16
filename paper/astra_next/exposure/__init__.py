"""Response-blind, static audit of the ten Python projects."""

from hashlib import sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def require(condition, context):
    if not condition:
        raise ValueError(context)


def dump(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"), sort_keys=True)


def digest(data):
    return sha256(data.encode() if isinstance(data, str) else data).hexdigest()


def parse(data):
    def unique(pairs):
        result = dict(pairs)
        require(len(pairs) == len(result), "duplicate JSON key")
        return result

    value = json.loads(data, object_pairs_hook=unique)
    dump(value)  # reject non-finite numbers
    return value


def arguments(case, example):
    return example["input"] if case.get("unpack") else [example["input"]]
