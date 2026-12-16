"""Check the U10 text edit, archived outputs and symbolic counts. Standard library only."""
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TRIAL = "0dd4a09ed894e169f67b19bf"
BASE = "d88c23d20e6cef658ac55fbba8c3c502026f78e8c957e844ede72c9ae93f0ce3"
EDIT = "927a9a68d0512c2cbd59b6f92204255074ebd68814d6cb0f727aecffaa6546fd"


def check(condition, label):
    if not condition:
        raise ValueError(label)


def digest(data):
    return sha256(data if isinstance(data, bytes) else data.encode("utf-8")).hexdigest()


def data(name):
    raw = (ROOT / name).read_bytes()
    return gzip.decompress(raw) if name.endswith(".gz") else raw


def compact(obj):
    return json.dumps(obj, separators=(",", ":"), allow_nan=False)


def sources():
    cases = json.loads(data("upstream/cases.json"))
    case, = [x for x in cases if x["id"] == "U10"]
    base = case["files"][1]
    check(case["entry"] == "redundant" and digest(base) == BASE, "installed reference")
    log = data("runs/clarify_g/events.jsonl.gz")
    seal = json.loads(data("runs/clarify_g/seal.json"))
    check(digest(log) == seal["events"], "sealed receipt log")
    start, reply = [json.loads(line) for line in log.splitlines() if TRIAL.encode() in line]
    check(start["trial_id"] == reply["trial_id"] == TRIAL and start["status"] == "started"
          and reply["status"] == "received" and reply["reported"] == "granite4:micro"
          and digest(reply["response"]) == reply["response_sha256"], "Granite receipt")
    # The U10 excerpt is a single function, identical to the entire unfenced response
    # after the following one literal substitution. No parsing or loading as Python.
    guard = "                if groups:\n                    redundant_groups[k].append(i)\n"
    check(base.count(guard) == 1, "unique guard")
    edit = base.replace(guard, "                redundant_groups[k].append(i)\n")
    check(reply["response"].strip() == "```python\n" + edit + "```" and digest(edit) == EDIT,
          "exact guard deletion")
    grades = json.loads(data("clarify/results.json.gz"))["models"]["g"]["tickets"]
    grade, = [r for r in grades if r["trial_id"] == TRIAL]
    check(grade["uid"] == "U10" and grade["mode"] == "edit" and grade["kind"] == "change"
          and grade["start"] == grade["joint"] == 1 and grade["confirmation"] == 0
          and grade["details"]["file"] == EDIT, "ticket linkage")
    return base, edit


def archived_key(text, row):
    wrapper = text.rstrip() + "\n\ndef transform(x):\n    return redundant(*x[0], **x[1])\n"
    return digest(compact([wrapper, [row["args"], row["kwargs"]]]))


def verify():
    base, edit = sources()
    records = json.loads(data("independent/holdout.json"))["U10"]
    controls = json.loads(data("transfer/controls.json.gz"))["results"]
    checks = json.loads(data("clarify/ticket_checks.json.gz"))["tests"]
    check(len(records) == 24 and records[23]["args"] == [[33] * 65]
          and records[23]["outputs"] == [[33], [33]], "U10 holdout")
    flat = []
    for index, row in enumerate(records):
        values, = row["args"]
        options = row["kwargs"]
        check(options in ({}, {"groups": False}, {"groups": True})
              and type(options.get("groups", True)) is bool and isinstance(values, list)
              and all(type(x) in (str, int, float, bool, type(None)) for x in values),
              ("input domain", index))
        expected = {"output": row["outputs"][1], "status": "ok"}
        for text, bank in ((base, controls), (edit, checks)):
            saved = bank[archived_key(text, row)]
            check(set(saved) == set(expected) and saved["status"] == "ok"
                  and compact(saved["output"]) == compact(expected["output"]),
                  ("archived output", index))
        if options.get("groups", True) is False:
            # Count occupied item positions in inner group lists, excluding singletons.
            repeated = [m for m in Counter(values).values() if m >= 2]
            before, after = 2 * len(repeated), sum(repeated)
            flat.append((index, before, after, after - before))
    check(flat == [(17, 6, 7, 1), (19, 4, 5, 1), (21, 4, 5, 1), (23, 2, 65, 63)],
          "flat-mode counts")
    print(f"U10 {TRIAL} | {EDIT} | {len(records)} paired holdout outputs verified")
    print("Flat calls only. Columns are index, reference entries, edit entries, extra entries.")
    for item in flat:
        print(*item)
    print("Sum across calls", *(sum(col) for col in list(zip(*flat))[1:]))


if __name__ == "__main__":
    verify()
