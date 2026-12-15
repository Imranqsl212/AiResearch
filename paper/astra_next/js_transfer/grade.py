"""Replay sealed JS adapter evaluations. Execution requires an explicit build directory."""
import argparse
import gzip
import json
from pathlib import Path
import re

from .. import js_grading
from ..interfaces import parse
from ..js_grading.verify import same
from ..profiles import PROFILES
from ..record import ROOT, build, check, create, digest, finished, lines, obj_hash
from .plan import DESIGN, PROFILES_USED, SOURCES, corpus, plan, wave


def encode(data):
    # Escaped Unicode also permits result strings containing unpaired UTF-16 surrogates.
    return json.dumps(data, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def seal(data):
    return encode(dict(data=data, sha256=digest(encode(data)))) + b"\n"


def unseal(raw):
    data = json.loads(raw)["data"]
    check(raw == seal(data), "changed JS receipt")
    return data


def key_for(runner, binary, uid, source, x):
    # Query serialization can depend on insertion order. Never sort keys inside x.
    ordered_input = json.dumps(x, allow_nan=False, separators=(",", ":"))
    return obj_hash([runner, binary, uid, digest(source), ordered_input])


def validate(result):
    status = result.get("status")
    if status == "ok":
        check(set(result) == {"status", "output"}, "missing JS value")
    elif status == "process":
        check(set(result) == {"status", "exit"} and type(result["exit"]) is int and result["exit"],
              "bad JS process result")
    else:
        check(set(result) == {"status"} and status in js_grading.FAILURES | {"timeout", "memory"},
              "unknown JS result")


class Bank:
    """Cache complete per-input results. In replay mode a miss always fails."""

    def __init__(self, binary, *, build_dir=None, entries=None):
        check((build_dir is None) != (entries is None), "choose execution or replay")
        check(re.fullmatch("[0-9a-f]{64}", binary), "invalid evaluator digest")
        self.binary = binary
        self.runner = js_grading.runner_digest()
        self.build_dir = build_dir
        self.entries = {} if entries is None else entries
        self.used = set()
        if build_dir is not None:
            self.cache = build_dir / "js-transfer-cache"
            self.cache.mkdir(exist_ok=True)

    def __call__(self, uid, source, x):
        key = key_for(self.runner, self.binary, uid, source, x)
        if key not in self.entries:
            check(self.build_dir is not None, "missing JS execution")
            path = self.cache / (key + ".json")
            if not path.exists():
                result = js_grading.execute(source, uid, x, build_dir=self.build_dir)
                validate(result)
                create(path, seal(dict(key=key, result=result)))
            entry = unseal(path.read_bytes())
            check(entry["key"] == key, "wrong JS cache entry")
            self.entries[key] = entry["result"]
        result = self.entries[key]
        validate(result)
        self.used.add(key)
        return result


def grade(row, end, bank):
    m = row["meta"]
    uid, start = m["uid"], m["start"]
    g = dict(m, trial_id=row["trial_id"], kind="invalid", valid=False, joint=None,
             finish=end["finish"], input_tokens=end["input_tokens"], output_tokens=end["output_tokens"],
             seconds=end["seconds"])
    if m["mode"] == "one":
        label = parse(end)
        if label is not None:
            g.update(kind="choice", valid=True, joint=m["labels"].index(label))
        return g
    source = parse(end, "fence", language="javascript") or parse(end, "fence", language="js")
    if source is None:
        return g
    if source == "KEEP":
        g.update(kind="keep", valid=True, joint=start)
        return g
    case = corpus()[uid]
    examples = case["examples"]
    results = [bank(uid, source, e["input"]) for e in examples]
    matches = [sum(r["status"] == "ok" and same(r["output"], e["outputs"][j])
                   for r, e in zip(results, examples, strict=True)) for j in (0, 1)]
    joint = matches.index(8) if 8 in matches else None
    check(matches.count(8) <= 1, "nonseparating JS outputs")
    if source in case["files"]:
        check(joint == case["files"].index(source), "reference execution disagrees")
    g.update(kind="same" if source == case["files"][start] else "change", valid=True, joint=joint,
             source_sha256=digest(source), matches=matches, status=[r["status"] for r in results])
    return g


def records(profile, root):
    name = wave(profile)
    folder = root / "runs" / name
    h, pairs = finished(folder, root)
    check((h["model"], h["manifest"]) == PROFILES[profile] and h["ollama"] == "0.35.0" and
          h["design"] == DESIGN and set(h["sources"]) == set(SOURCES), "wrong JS freeze")
    generated = build(name, h["model"], plan(profile))
    check(lines(generated) == lines([row for row, _ in pairs]), "changed JS assignment")
    check(all(end["input_tokens"] + end["output_tokens"] < row["options"]["num_ctx"]
              for row, end in pairs), "JS context limit reached")
    return dict(freeze=obj_hash(h), seal=digest((folder / "seal.json").read_bytes()),
                runner=js_grading.runner_digest()), pairs


def score_all(profile, build_dir=None, *, root=ROOT):
    """Seal one complete profile at a time. Always verify results by offline replay."""
    check(profile in PROFILES_USED, "unexpected JS profile")
    binding, pairs = records(profile, root)
    path = root / "js_transfer" / f"grades_{profile}.json.gz"
    if build_dir is not None:
        check(not path.exists(), "refusing to replace JS grades")
        metadata = json.loads((build_dir / "build.json").read_bytes())
        check(metadata["node"] == js_grading.NODE and metadata["v8"] == js_grading.V8 and
              metadata["runner"] == binding["runner"] and
              metadata["binary"] == digest((build_dir / "driver").read_bytes()) and
              metadata["bundles"] == json.loads((root / "js_grading/bundles.json").read_bytes()),
              "wrong JS build")
        live = Bank(metadata["binary"], build_dir=build_dir)
        grades = [grade(row, end, live) for row, end in pairs]
        data = dict(binding=binding, binary=live.binary, entries=live.entries, grades=grades)
        create(path, gzip.compress(seal(data), mtime=0))
    data = unseal(gzip.decompress(path.read_bytes()))
    check(data["binding"] == binding, "JS grades bound to a different run")
    bank = Bank(data["binary"], entries=data["entries"])
    grades = [grade(row, end, bank) for row, end in pairs]
    check(bank.used == set(bank.entries), "unused JS executions")
    check(encode(grades) == encode(data["grades"]), "changed JS grades")
    return dict(grades=grades, executions=len(bank.used), receipt_sha256=digest(encode(data)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=PROFILES_USED)
    parser.add_argument("--execute-in", type=Path, help="Opt into evaluation with a trusted js_grading build")
    args = parser.parse_args()
    for k in (args.profile,) if args.profile else PROFILES_USED:
        data = score_all(k, args.execute_in)
        print(wave(k), data["executions"], "unique JS file/input checks", data["receipt_sha256"])
