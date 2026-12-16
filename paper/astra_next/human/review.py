"""Prepare and check two rounds of private human review, entirely offline."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE / "packets"
SEED = "astra-python-human-v1"
READERS = ("r1", "r2")
PINS = {
    "upstream/cases.json": "e94c8f0b3f05d8f50116d3b4eddf18ec5eb01dbcf6b1d32920fd11600383e5d4",
    "upstream/provenance.json": "43a79e1793ca711c36cff6ab22955e2d58710785b3caed320405047bc9e84492",
    "independent/sources.json": "5bb55533116fe5b796e2260c5c3bf84b55622930eb6e522f7a8818bf8d97a7c6",
    "independent/holdout.json": "c800baf5d6a69ff8421c017db54fae86ab57f978394a6b5f73c70f2cb18c8675",
}
BLIND = "item exposed recognize plausibility_x use_x plausibility_y use_y distinct call_or_reason prediction_x prediction_y".split()
AUDIT = "item exposed supported_x basis_x supported_y basis_y witness domain coverage clear notes".split()
CALLS = "item probe family args kwargs expected_x expected_y x_ok y_ok note".split()
ISSUES = "task criterion r1 r2 blocking method decision rationale".split()
TERNARY = ("yes", "no", "unsure")
RATINGS = ("1", "2", "3", "4")
# Neutral shared context replaces information that a public API name may convey.
CONTEXT = {
    "U01": "Convert ASCII identifiers to lowercase words separated by underscores.",
    "U02": "Produce a short command description from ASCII help text at a width of 45.",
    "U03": "Join the parts of a nonempty ASCII identifier with single interior underscores.",
    "U04": "Test ascending order in a list of integers or a list of strings.",
    "U05": "Parse a recognized configuration string or a missing value as a Boolean option.",
    "U06": "Convert strings and ordinary finite numbers to integers.",
    "U07": "Remove punctuation from a text string.",
    "U08": "Format three RGB channels, each ranging from zero to one, as a hex color.",
    "U09": "Shorten text to a nonnegative character limit.",
    "U10": "Find repeated values in a list of hashable JSON scalars.",
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def report(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def sheet(header, rows):
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(header)
    for row in rows:
        writer.writerow(row + [""] * (len(header) - len(row)))
    return buffer.getvalue().encode()


def read_data(root):
    data = []
    for filename, fingerprint in PINS.items():
        raw = (root / filename).read_bytes()
        require(sha(raw) == fingerprint, f"Unexpected input bytes in {filename}")
        data.append(json.loads(raw))
    return data


def draw(*parts):
    return sha("/".join((SEED, *parts)).encode())


def assignments(ids):
    ranked = sorted(ids, key=lambda uid: draw("side", uid))
    for i, reader in enumerate(READERS):
        for uid in sorted(ids, key=lambda uid: draw("order", reader, uid)):
            item = "T" + draw("code", reader, uid)[:7].upper()
            x = (ranked.index(uid) + i) % 2
            yield reader, item, uid, x, 1 - x


def probes(case, extra):
    for index, row in enumerate(case["examples"]):
        args = row["input"] if case.get("unpack") else [row["input"]]
        yield ("V01" if not index else f"H{index:02}", "original", args, {}, row["outputs"])
    for index, row in enumerate(extra, 1):
        yield (f"I{index:02}", row["origin"], row["args"], row["kwargs"], row["outputs"])


def group(probe, kwargs, outputs):
    agree = encode(outputs[0]) == encode(outputs[1])
    if probe.startswith("V"):
        require(not agree, "The visible example must separate requirements")
        return "visible"
    if kwargs:
        require(agree, "Unexpected disagreement on a named option")
        return "additional_named"
    prefix = "hidden" if probe.startswith("H") else "additional"
    return f"{prefix}_{'shared' if agree else 'separating'}"


def evidence(case, record, sources, item, x, y):
    lines = [f"## {item} · {case['project']} · `{case['entry']}`", "", record["scope"], ""]
    for name, side in (("X", x), ("Y", y)):
        variant = record["variants"][side]
        tag = f"S{variant['source_index'] + 1}"
        kind = "release" if variant["kind"] == "exact" else "counterfactual default"
        if option := record.get("option"):
            kind += f", `{option['name']}={encode(option['values'][side])}`"
        lines.append(f"- **{name}** ({tag}, {kind}) {case['contracts'][side]}")
    lines.append("")
    for index, source in enumerate(record["sources"], 1):
        lines.append(f"- S{index} [{source['tag']} · {source['path']}]({source['source']}) "
                     f"· [{case['license']}]({source['license_url']})")
    for key, anchor in sources["anchors"].items():
        lines.append(f"- S{anchor['source_index'] + 1} [{key} · {anchor['kind']}]({anchor['url']})")
    lines.extend(f"- [Background {n}]({url})" for n, url in enumerate(record["documentation"], 1))
    lines.append("")
    lines.extend(f"- `{key}` · {text}" for key, text in sources["origins"].items())
    return "\n".join(lines)


def build():
    cases, records, sources, holdout = read_data(HERE.parent)
    cases = {case["id"]: case for case in cases}
    require(len(cases) == 10 and cases.keys() == records.keys() == sources.keys()
            == holdout.keys() == CONTEXT.keys(),
            "Task IDs differ")
    mapping = list(assignments(cases))
    require(len({row[1] for row in mapping}) == len(mapping), "Duplicate item code")
    key = []
    for row in mapping:
        _, _, uid, x, y = row
        tags = [f"S{records[uid]['variants'][side]['source_index'] + 1}" for side in (x, y)]
        key.append([*row, *tags])
    files = {"key.csv": sheet("reader item task x y source_x source_y".split(), key),
             "decisions.csv": sheet(ISSUES, []),
             "incidents.csv": sheet("phase packet item issue action".split(), [])}
    counts = Counter()
    for reader in READERS:
        blind = [(HERE / "blind.md").read_text(encoding="utf-8").strip()]
        audit = [(HERE / "audit.md").read_text(encoding="utf-8").strip()]
        items, calls = [], []
        for person, item, uid, x, y in mapping:
            if person != reader:
                continue
            case = cases[uid]
            items.append([item])
            req = [c.replace(case["entry"] + "(", "f(") for c in case["contracts"]]
            require(all(case["entry"] not in c for c in req), "Function name left in round 1")
            blind.append(f"## {item}\n\n{CONTEXT[uid]}\n\n**X** {req[x]}\n\n**Y** {req[y]}")
            audit.append(evidence(case, records[uid], sources[uid], item, x, y))
            for probe, family, args, kwargs, pair in probes(case, holdout[uid]):
                calls.append([item, probe, family, "args=" + encode(args), "kwargs=" + encode(kwargs),
                              "x=" + encode(pair[x]), "y=" + encode(pair[y])])
                if reader == READERS[0]:
                    counts[group(probe, kwargs, pair)] += 1
        for phase, pages, fields in (("blind", blind, BLIND), ("audit", audit, AUDIT)):
            files[f"{phase}/{reader}/README.md"] = ("\n\n".join(pages) + "\n").encode()
            files[f"{phase}/{reader}/{reader}.csv"] = sheet(fields, items)
        files[f"audit/{reader}/{reader}-calls.csv"] = sheet(CALLS, calls)
    files["manifest.json"] = report({
        "status": "pending", "seed": SEED, "tasks": len(cases), "readers": len(READERS),
        "requirements_per_reader": 2 * len(cases), "calls_per_reader": counts,
        "output_labels_per_reader": 2 * sum(counts.values()), "inputs_sha256": PINS,
        "procedure_sha256": {name: sha((HERE / name).read_bytes())
                             for name in ("review.py", "README.md", "blind.md", "audit.md")},
        "files_sha256": {name: sha(raw) for name, raw in files.items()},
    })
    return files


def check_archive(root, files):
    found = {path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()}
    require(found == set(files), f"Unexpected or missing packet files {sorted(found ^ set(files))}")
    for filename, raw in files.items():
        require((root / filename).read_bytes() == raw, f"Packet mismatch in {filename}")


def create(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as output:
        output.write(raw)


def rows(raw):
    return list(csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True))


def read_form(raw, template, fixed, name):
    expected, returned = rows(template), rows(raw)
    require(len(expected) == len(returned) and expected[0] == returned[0],
            f"{name} has changed headers or row count")
    for index, (base, values) in enumerate(zip(expected[1:], returned[1:], strict=True), 2):
        where = f"{name} row {index}"
        require(len(values) == len(base) and values[:fixed] == base[:fixed],
                f"{where} has a missing, moved or changed cell")
        yield where, dict(zip(expected[0], (v.strip() for v in values), strict=True))


def validate(row, fields, where, source_keys=None):
    def choice(key, allowed=TERNARY):
        require(row[key] in allowed, f"{where} needs {key} in {allowed}")

    def text(*keys):
        for key in keys:
            require(row[key], f"{where} needs {key}")

    if fields == CALLS:
        choice("x_ok")
        choice("y_ok")
        if row["x_ok"] != "yes" or row["y_ok"] != "yes":
            text("note")
        return
    require(row["exposed"] == "no", f"{where} needs an unexposed reader before release")
    if fields == BLIND:
        choice("recognize")
        choice("plausibility_x", RATINGS)
        choice("plausibility_y", RATINGS)
        choice("distinct")
        text("use_x", "use_y", "call_or_reason")
        if row["distinct"] == "yes":
            text("prediction_x", "prediction_y")
            require(row["prediction_x"] != row["prediction_y"], f"{where} predictions coincide")
        else:
            require(not row["prediction_x"] and not row["prediction_y"], f"{where} unexpected predictions")
    else:
        for key in ("supported_x", "supported_y", "witness", "domain", "coverage", "clear"):
            choice(key)
        text("basis_x", "basis_y", "notes")
        for side in ("x", "y"):
            if row[f"supported_{side}"] == "yes":
                tag = source_keys[side]
                require(row[f"basis_{side}"].startswith(tag + " "), f"{where} needs {tag} for {side}")


def restore(task, fields, row, x, y):
    """Translate a reader's local X/Y order into the corpus order."""
    for letter, side in (("x", x), ("y", y)):
        if fields == CALLS:
            task[f"{row['probe']}.{side}"] = row[letter + "_ok"]
        else:
            field = "plausibility" if fields == BLIND else "supported"
            task[f"{field}.{side}"] = row[field + "_" + letter]
    if fields == BLIND:
        task["distinct"] = row["distinct"]
        task["recognize"] = row["recognize"]
    if fields == AUDIT:
        for field in ("witness", "domain", "coverage", "clear"):
            task[field] = row[field]


def load_round(directory, files, phase):
    key = {item: (uid, x, y, {"x": sx, "y": sy})
           for _, item, uid, x, y, sx, sy in rows(files["key.csv"])[1:]}
    data, hashes = {}, {}
    for person in READERS:
        forms = [(BLIND if phase == "blind" else AUDIT, f"{person}.csv", 1)]
        if phase == "audit":
            forms.append((CALLS, f"{person}-calls.csv", 7))
        for fields, filename, fixed in forms:
            name = f"{phase}/{filename}"
            raw = (directory / name).read_bytes()
            hashes[name] = sha(raw)
            template = files[f"{phase}/{person}/{filename}"]
            for where, row in read_form(raw, template, fixed, name):
                uid, x, y, tags = key[row["item"]]
                validate(row, fields, where, tags)
                task = data.setdefault(uid, {}).setdefault(person, {})
                restore(task, fields, row, x, y)
    return data, hashes


def sealed(directory, files, seal=None):
    """Check actual returned bytes at each step, before comparing private judgments."""
    records, previous = {}, sha(files["manifest.json"])
    for phase in ("blind", "audit"):
        data, hashes = load_round(directory, files, phase)
        receipt = {"phase": phase, "previous_sha256": previous, "forms_sha256": hashes}
        path = directory / f"{phase}.lock.json"
        if seal == phase:
            receipt["closed_utc"] = datetime.now(timezone.utc).isoformat()
            create(path, report(receipt))
            return
        raw = path.read_bytes()
        actual = json.loads(raw)
        when = datetime.fromisoformat(actual.pop("closed_utc"))
        require(when.tzinfo == timezone.utc and actual == receipt, f"{phase} receipt or form changed")
        previous = sha(raw)
        for uid, by_reader in data.items():
            for reader, fields in by_reader.items():
                records.setdefault(uid, {}).setdefault(reader, {}).update(fields)
    return records, previous


def summarize_calls(records):
    """Count a call once. Both judgments by each reader must pass."""
    cases, _, _, holdout = read_data(HERE.parent)
    stats = {}
    for case in cases:
        uid = case["id"]
        for probe, _, _, kwargs, pair in probes(case, holdout[uid]):
            answers = [tuple(records[uid][reader][f"{probe}.{side}"] for side in (0, 1))
                       for reader in READERS]
            counts = stats.setdefault(group(probe, kwargs, pair), Counter())
            counts.update(pairs=1, exact_agreement=int(answers[0] == answers[1]),
                          both_pass=int(all(answer == ("yes", "yes") for answer in answers)))
    return stats


def compare(records):
    stats, issues, recognition = {}, [], Counter()
    for uid, by_reader in sorted(records.items()):
        left, right = (by_reader[r] for r in READERS)
        require(left.keys() == right.keys(), f"Incomplete pair for {uid}")
        for field in sorted(left):
            a, b = left[field], right[field]
            kind = field.split(".")[0]
            if kind == "recognize":
                recognition.update([a, b])
                continue
            if kind[0] in "VHI":
                kind = {"V": "visible_labels", "H": "hidden_labels", "I": "additional_labels"}[kind[0]]
            both_pass = all(v in ("3", "4") if kind == "plausibility" else v == "yes" for v in (a, b))
            counts = stats.setdefault(kind, Counter(pairs=0, exact_agreement=0, both_pass=0))
            counts.update(pairs=1, exact_agreement=int(a == b), both_pass=int(both_pass))
            if a != b or not both_pass:
                issues.append([uid, field, a, b, "no" if both_pass else "yes"])
    return sheet(ISSUES, issues), stats, recognition


def disposition(current, blocking, method, decision, where):
    require(method in ("consensus", "third", "unresolved"), f"{where} requires a method")
    require(decision in ("retain", "revise", "exclude"), f"{where} requires a decision")
    require(method != "unresolved" or decision == "exclude", f"{where} unresolved case")
    require(blocking != "yes" or decision != "retain", f"{where} failed gate")
    if decision == "exclude" or (decision == "revise" and current == "eligible"):
        return decision
    return current


def finalize(records, previous, raw):
    template, stats, recognition = compare(records)
    status = {uid: "eligible" for uid in records}
    methods = Counter()
    for where, row in read_form(raw, template, 5, "decisions.csv"):
        method, decision = row["method"], row["decision"]
        require(row["rationale"], f"{where} requires evidence")
        methods[method] += 1
        uid = row["task"]
        status[uid] = disposition(status[uid], row["blocking"], method, decision, where)
    return report({"audit_lock_sha256": previous, "decisions_sha256": sha(raw),
                   "before_resolution": stats, "paired_calls": summarize_calls(records),
                   "recognition_by_reader_task": recognition,
                   "resolution_methods": methods, "task_status": status, "tasks": len(status),
                   "counts": Counter(status.values())})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--check", action="store_true", help="Verify archived blank packets")
    for flag in ("build", "seal-blind", "seal-audit", "compare", "summarize"):
        actions.add_argument("--" + flag, type=Path, metavar="DIR")
    args = parser.parse_args()
    files = build()
    if args.build:
        args.build.mkdir(parents=True, exist_ok=False)
        for name, raw in files.items():
            create(args.build / name, raw)
        check_archive(args.build, files)
        return
    check_archive(ARCHIVE, files)
    if args.check:
        print("Verified blank packets for two readers and ten tasks. Human review pending.")
    elif args.seal_blind:
        sealed(args.seal_blind, files, "blind")
    elif args.seal_audit:
        sealed(args.seal_audit, files, "audit")
    else:
        directory = args.compare or args.summarize
        records, previous = sealed(directory, files)
        if args.compare:
            create(directory / "decisions.csv", compare(records)[0])
        else:
            raw = (directory / "decisions.csv").read_bytes()
            create(directory / "summary.json", finalize(records, previous, raw))


if __name__ == "__main__":
    main()
