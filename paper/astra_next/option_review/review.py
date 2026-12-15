"""Include all explicit settings in the private two-reader disclosure stage."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path

from ..human import review as base
from ..human.review import encode, require, sha

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE / "packets"
PINS = {
    "human/packets/manifest.json": "ae9952c5523322efaf5571593ceb610cd50adeb013fd4230b2093ee56bde275f",
    "sandbox.py": "e35cb5cd28053e005c2dc2f3563548fd23370563e62f24e13d71cdbbfdd71c17",
    "transfer/checks.py": "f058153da7d4820c6fa205a53c92c9204d8641abbc85a797b8846e838b9f6682",
    "transfer/controls.json.gz": "edb371b08a8dc017ff8beb07b8d0fb73cd5cd45042b8b00fd961a5a58a07f427",
}
OPTIONS = {f"U{i:02}" for i in range(3, 11)}


def reference_key(case, variant, args, kwargs):
    """Bind one call to the literal reference wrapper without executing any code."""
    body = case["files"][variant].rstrip() + "\n\ndef transform(x):\n    return "
    body += case["entry"] + "(*x[0], **x[1])\n"
    return sha(json.dumps([body, [args, kwargs]], allow_nan=False, separators=(",", ":")).encode())


def verify_call(case, args, kwargs, expected, controls, seen):
    for variant, answer in enumerate(expected):
        key = reference_key(case, variant, args, kwargs)
        require(key not in seen, "duplicate reference call")
        require(key in controls and controls[key]["status"] == "ok" and
                encode(controls[key]["output"]) == encode(answer), "reference mismatch")
        seen.add(key)


def audit(cases, records, extra, controls):
    """Check both the existing 370 calls and the 208 added calls."""
    require({uid for uid, r in records.items() if "option" in r} == OPTIONS, "option cases")
    probes, seen, counts = {}, set(), Counter()
    for case in cases:
        uid = case["id"]
        basic = list(base.probes(case, extra[uid]))
        require(len(basic) == 37, "base size")
        for _, _, args, kwargs, outputs in basic:
            verify_call(case, args, kwargs, outputs, controls, seen)
        if uid not in OPTIONS:
            continue
        spec = records[uid]["option"]
        values = spec["values"]
        require(len({encode(v) for v in values}) == len(values) == 2, "two distinct settings")
        probes[uid] = []
        for label, _, args, kwargs, outputs in basic[:13]:
            require(not kwargs and label[0] in "VH", "expected default input")
            pair = []
            for value, answer in zip(values, outputs, strict=True):
                explicit = {spec["name"]: value}
                verify_call(case, args, explicit, (answer, answer), controls, seen)
                pair.append((label, args, explicit, answer))
                counts["visible" if label == "V01" else "hidden"] += 1
                counts["different_defaults" if encode(outputs[0]) != encode(outputs[1])
                       else "same_defaults"] += 1
            probes[uid].append(pair)
    require(len(seen) == 1156 and seen == controls.keys(), "unexpected reference inventory")
    require(counts["visible"] + counts["hidden"] == 208, "option size")
    return probes, counts


def read_inputs(root):
    sources = {}
    for name, pin in PINS.items():
        raw = (root / name).read_bytes()
        require(sha(raw) == pin, "changed input " + name)
        sources[name] = raw
    receipt = json.loads(gzip.decompress(sources["transfer/controls.json.gz"]))
    require(receipt["runner"] == PINS["sandbox.py"], "reference evaluator")
    return receipt["results"]


def mapping(original):
    for row in base.rows(original["key.csv"])[1:]:
        reader, item, uid, x, y = row[:5]
        if uid in OPTIONS:
            yield reader, item, uid, int(x), int(y)


def build():
    controls = read_inputs(HERE.parent)
    original = base.build()
    base.check_archive(base.ARCHIVE, original)
    cases, records, _, extra = base.read_data(HERE.parent)
    probes, counts = audit(cases, records, extra, controls)
    guide = (HERE / "guide.md").read_bytes()
    files = {}
    for reader in base.READERS:
        rows = []
        for person, item, uid, x, y in mapping(original):
            if person != reader:
                continue
            for index, pair in enumerate(probes[uid]):
                for position, side in enumerate((x, y)):
                    label, args, kwargs, expected = pair[side]
                    rows.append([item, f"O{2*index + 1 + position:02}", label+"-"+"XY"[position],
                                 "args="+encode(args), "kwargs="+encode(kwargs),
                                 "x="+encode(expected), "y="+encode(expected)])
        require(len(rows) == len({tuple(r[:2]) for r in rows}) == 208, "option rows")
        prefix = f"audit/{reader}/"
        files[prefix+"README.md"] = guide
        files[prefix+reader+"-options.csv"] = base.sheet(base.CALLS, rows)
    files["manifest.json"] = base.report({
        "status": "pending", "stage": "audit", "readers": len(base.READERS),
        "tasks_with_overrides": len(OPTIONS), "override_calls_per_reader": 208,
        "override_labels_per_reader": 416, "override_call_splits": counts,
        "combined_calls_per_reader": 578, "verified_reference_receipts": len(controls),
        "inputs_sha256": {**base.PINS, **PINS},
        "procedure_sha256": {f: sha((HERE / f).read_bytes()) for f in
                             ("README.md", "guide.md", "review.py")},
        "files_sha256": {k: sha(v) for k, v in files.items()},
    })
    return original, files


def restore(row, x, y):
    """Translate both the chosen setting and the two output columns to canonical sides."""
    index, order = divmod(int(row["probe"][1:])-1, 2)
    require(0 <= index < 13 and row["family"] == ("V01" if not index else f"H{index:02}")
            + "-" + "XY"[order], "option order")
    origin = row["family"].split("-")[0]
    result = {}
    canonical = {**row, "probe": f"O.{origin}.{(x,y)[order]}"}
    base.restore(result, base.CALLS, canonical, x, y)
    return result


def merge(records, original, files, private):
    hashes = {}
    for person in base.READERS:
        ids = {item: (uid, x, y) for p, item, uid, x, y in mapping(original) if p == person}
        name = f"audit/{person}-options.csv"
        raw = (private / name).read_bytes()
        hashes[name] = sha(raw)
        template = files[f"audit/{person}/{person}-options.csv"]
        for where, row in base.read_form(raw, template, 7, name):
            base.validate(row, base.CALLS, where)
            uid, x, y = ids[row["item"]]
            task = records[uid][person]
            options = restore(row, x, y)
            require(task.keys().isdisjoint(options), "duplicate option vote")
            task.update(options)
    return hashes


def sealed(original, files, private, seal=False):
    """Require both complete rounds and both returns before exposing any comparison."""
    records, previous = base.sealed(private, original)
    hashes = merge(records, original, files, private)
    receipt = {"phase": "options", "previous_sha256": previous,
               "manifest_sha256": sha(files["manifest.json"]), "forms_sha256": hashes}
    path = private / "options.lock.json"
    if seal:
        require(not any((private / name).exists() for name in ("decisions.csv", "summary.json")),
                "review already compared")
        receipt["closed_utc"] = datetime.now(timezone.utc).isoformat()
        base.create(path, base.report(receipt))
        return
    raw = path.read_bytes()
    actual = json.loads(raw)
    when = datetime.fromisoformat(actual.pop("closed_utc"))
    require(when.tzinfo == timezone.utc and actual == receipt, "option receipt or form changed")
    return records, previous, sha(raw)


def option_calls(records):
    counts = Counter(pairs=0, exact_agreement=0, both_pass=0)
    for uid in sorted(OPTIONS):
        for probe in ["V01", *[f"H{n:02}" for n in range(1, 13)]]:
            for setting in (0, 1):
                answers = [tuple(records[uid][reader][f"O.{probe}.{setting}.{target}"]
                                 for target in (0, 1)) for reader in base.READERS]
                counts.update(pairs=1, exact_agreement=int(answers[0] == answers[1]),
                              both_pass=int(answers[0] == answers[1] == ("yes", "yes")))
    return counts


def finalize(records, previous, lock, raw):
    summary = json.loads(base.finalize(records, previous, raw))
    stats = summary["before_resolution"]
    stats["override_labels"] = stats.pop("O")
    require(stats["override_labels"]["pairs"] == 416, "vote count")
    summary["paired_calls"]["overrides"] = option_calls(records)
    require(sum(s["pairs"] for s in summary["paired_calls"].values()) == 578, "call count")
    summary["options_lock_sha256"] = lock
    return base.report(summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--check", action="store_true")
    for action in ("build", "seal-options", "compare", "summarize"):
        actions.add_argument("--"+action, type=Path, metavar="DIR")
    args = parser.parse_args()
    original, files = build()
    if args.build:
        args.build.mkdir(parents=True, exist_ok=False)
        for name, raw in files.items():
            base.create(args.build / name, raw)
        base.check_archive(args.build, files)
        return
    base.check_archive(ARCHIVE, files)
    if args.check:
        print("Blank option forms verified. 208 calls per reader, 578 combined, "
              "1,156 reference receipts. Human review pending.")
    elif args.seal_options:
        sealed(original, files, args.seal_options, seal=True)
    else:
        private = args.compare or args.summarize
        records, previous, lock = sealed(original, files, private)
        decision_path = private / "decisions.csv"
        if args.compare:
            base.create(decision_path, base.compare(records)[0])
        else:
            base.create(private / "summary.json", finalize(records, previous, lock, decision_path.read_bytes()))


if __name__ == "__main__":
    main()
