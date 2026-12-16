"""Generate, freeze and compare two independent offline reviews of release defaults."""
import argparse
import ast
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import re
import sys
import tarfile
import tokenize


HERE = Path(__file__).resolve().parent
# Resolve the local design under python -I, including in an unpacked review copy.
sys.path.insert(0, str(HERE.parent.parent))
try:
    from astra_next.binding import plan
finally:
    sys.path.pop(0)

SOURCE = HERE.parent / "release_expansion" / "cases.json"
TEMPLATE = HERE / "reader.html.in"
ARCHIVE = HERE / "packets"
SEED = "default-binding-review-v1"
READERS = ("r1", "r2")
ROUNDS = ("blind", "audit")
SOURCES = ("old", "new")
LIMIT = 1600
YES = {"yes": "Yes", "no": "No", "unsure": "Unsure"}
SCALE = {"1": "1 · No credible use", "2": "2 · Major assumptions needed",
         "3": "3 · Realistic use", "4": "4 · Concrete dependency",
         "U": "Insufficient information"}
INSTRUCTIONS = {
    "blind": {
        "title": "Could a caller need this default?",
        "guide": "Use this file alone. Do not look up APIs. Each pair concerns a Python "
                 "call that omits one argument. The dots hide all defaults. Consider each "
                 "requirement separately. Both, either or neither may be credible. "
                 "A value bound at entry need not affect the return value.",
        "rubric": "1 means no credible use. 2 needs a major extra assumption. 3 has a "
                  "realistic use. 4 requires a concrete dependency with a clear consequence. "
                  "Choose insufficient information when the fragment cannot support a judgment.",
    },
    "audit": {
        "title": "Check the releases and binding tests",
        "guide": "Begin only after the coordinator has sealed both blind returns. "
                 "Use the supplied release sources and test specification. Verify the archive "
                 "digest and inspect each definition as text. Do not run package code. "
                 "Keep the earlier judgments unchanged. Mark missing evidence as unsure.",
        "rubric": "Check the parameter name, kind, literal type and value against each release. "
                  "The normalized signatures omit annotations. Ellipses may stand for other "
                  "defaults. Flag any ambiguity, including decorators or wrappers that limit "
                  "the interpretation of this declaration.",
    }
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    data = dict(pairs)
    check(len(data) == len(pairs), "Duplicate JSON key")
    return data


def read(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def encode(data):
    return (json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def digest(raw):
    return sha256(raw).hexdigest()


def write(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)


def fields(stage):
    result = {}
    for side in ("X", "Y"):
        if stage == "blind":
            score = f"Could a caller rely on {side}?"
            reason = "Describe a use or a limitation of the evidence."
        else:
            score = f"Does the source support {side}?"
            reason = "Cite the line and justify your answer."
        result[side] = dict(pane=side, label=score, options=SCALE if stage == "blind" else YES)
        result[side + "_reason"] = dict(pane=side, label=reason)
    if stage == "blind":
        result["recognition"] = dict(pane="common", label="Did you recognize the API?", options=YES)
    else:
        result["tests"] = dict(pane="common", options=YES,
                               label="Are the expected bindings and test scope valid on both sides?")
        result["basis"] = dict(pane="common", label="Check every row. Trace an omission and an "
                               "override by hand. Record the predicted bindings or explain any gaps.")
    return result


def scalar(node):
    value = ast.literal_eval(node)
    check(type(value) in (str, int, float, bool, type(None)) and
          (type(value) is not float or math.isfinite(value)), "Invalid scalar")
    return type(value), value


def shape(signature, parameter, expected=None):
    """Keep names, kinds and optionality. Do not display a release's actual defaults."""
    args = ast.parse("def f" + signature + ": pass").body[0].args
    positional = args.posonlyargs + args.args
    optional = {a.arg: d for a, d in zip(reversed(positional), reversed(args.defaults))}
    optional.update({a.arg: d for a, d in zip(args.kwonlyargs, args.kw_defaults) if d is not None})
    check(parameter in optional, "Target must have a default")
    if expected is not None:
        check(scalar(optional[parameter]) == scalar(expected), "Default differs from declaration")
    def show(seq):
        return [a.arg + ("=…" if a.arg in optional else "") for a in seq]
    names = show(args.posonlyargs) + (["/"] if args.posonlyargs else []) + show(args.args)
    if args.vararg:
        names.append("*" + args.vararg.arg)
    elif args.kwonlyargs:
        names.append("*")
    names.extend(show(args.kwonlyargs))
    if args.kwarg:
        names.append("**" + args.kwarg.arg)
    return "(" + ", ".join(names) + ")"


def assignments(ids, reader):
    def rank(*labels):
        return digest("/".join((SEED, *labels)).encode())
    sides = {uid: (i + READERS.index(reader)) % 2
             for i, uid in enumerate(sorted(ids, key=lambda u: rank("flip", u)))}
    for uid in sorted(ids, key=lambda u: rank("order", reader, u)):
        yield uid, rank("code", reader, uid)[:10].upper(), sides[uid]


def item(case, code, x, stage):
    param = case["parameter"]
    shapes = [shape(case[k]["signature"], param, case[k]["default"]) for k in SOURCES]
    check(scalar(case["old"]["default"]) != scalar(case["new"]["default"]), "Identical defaults")
    result = dict(code=code, signature=case["function"] + shapes[case["installed"]],
                  request=f"Consider a valid call that leaves out {param}. Assess each proposed "
                          "binding independently on the parameter layout above.")
    for side, index in (("X", x), ("Y", 1 - x)):
        rec = case[SOURCES[index]]
        result[side] = f"{param} = {rec['default']}"
        if stage == "audit":
            check(re.fullmatch(r"[0-9a-f]{64}", rec["sha256"]) and
                  rec["url"].startswith("https://files.pythonhosted.org/"), "Invalid source pin")
            result[side] += (f"\n\n{case['project']} {rec['version']}\n"
                             f"{case['function']}{rec['signature']}\n"
                             f"{rec['member']} · line {rec['line']}\n"
                             f"{rec['url']}\nSHA-256 {rec['sha256']}")
    if stage == "audit":
        base = "X" if case["installed"] == x else "Y"
        result["tests"] = (
            f"Round one used the layout of {base}. Check both declarations. Supply required "
            "arguments with placeholders, passing positional-only arguments in order and the "
            f"rest by name. A swap changes only the default of {param}. Check the bound "
            "type and value of that argument when omitted and when given by name.\n\n"
            "Declaration    Omitted    Given X    Given Y\n"
            "X original        X          X          Y\n"
            "X swapped         Y          X          Y\n"
            "Y original        Y          X          Y\n"
            "Y swapped         X          X          Y\n\n"
            "Each letter denotes its literal above. Flag layout differences and any limits "
            "of these tests. Only binding before execution is at issue.")
    return result


def packet(cases, reader, stage, study, template, parent):
    items = [item(cases[uid], code, x, stage) for uid, code, x in assignments(cases, reader)]
    data = dict(**INSTRUCTIONS[stage], items=items, fields=fields(stage))
    receipt = dict(reader=reader, round=stage, study=study, previous=parent,
                   payload=digest(encode(data)), limit=LIMIT)
    body = json.dumps(dict(data, receipt=receipt), ensure_ascii=True).replace("<", r"\u003c")
    return receipt, template.replace(b"@@PACKET@@", body.encode())


def build():
    raw = SOURCE.read_bytes()
    template = TEMPLATE.read_bytes()
    records = plan.cases("release")
    check(records == read(raw)[:60], "Binding project selection changed")
    # Use the design alone. No sessions, responses, grades or release code are read.
    starts = {}
    for trial in plan.make(records):
        meta = trial["meta"]
        check(starts.setdefault(meta["case"], meta["start"]) == meta["start"], "Mixed installations")
    cases = {case["id"]: dict(case, installed=starts[case["id"]]) for case in records}
    check(len(records) == len(cases) == len({c["project"] for c in records}) > 1, "Project frame")
    check(template.count(b"@@PACKET@@") == 1, "Template marker")
    meta = dict(status="pending", projects=len(cases), readers=2, seed=SEED,
                instructions=digest((HERE / "README.md").read_bytes()),
                plan=digest(Path(plan.__file__).read_bytes()), installed=starts,
                test_spec=digest((HERE.parent / "release_expansion/verify.py").read_bytes()),
                source=digest(raw), template=digest(template), protocol=digest(Path(__file__).read_bytes()))
    study = digest(encode(meta))
    files, receipts, key = {}, {}, {}
    for reader in READERS:
        key[reader] = list(assignments(cases, reader))
        receipts[reader], files[reader + ".html"] = packet(cases, reader, "blind", study, template, None)
    codes = {code for rows in key.values() for _, code, _ in rows}
    check(len(codes) == 2*len(cases), "Item code collision")
    files["key.json"] = encode(key)
    files["manifest.json"] = encode(dict(meta, study=study,
                                          files={k: digest(v) for k, v in files.items()}))
    return files, cases, receipts


def verify(path, files):
    for name, raw in files.items():
        check((path / name).read_bytes() == raw, f"Packet mismatch in {name}")


def validate_row(row, code, specs):
    check(isinstance(row, dict) and row.keys() == {"code", *specs} and row["code"] == code,
          f"Missing, misplaced or malformed item {code}")
    for name, field in specs.items():
        value = row[name]
        check(isinstance(value, str) and value.strip() and len(value.encode("utf-16-le")) <= 2*LIMIT
              and ("options" not in field or value in field["options"]), f"Invalid {name} at {code}")


def validate(raw, receipt, key):
    data = read(raw)
    check(isinstance(data, dict) and set(data) == {"receipt", "status", "independent", "rows"}
          and data["status"] == "return" and data["independent"] is True,
          "Missing independent final return")
    check(data["receipt"] == receipt, "Wrong packet or previous receipt")
    rows = data["rows"]
    check(isinstance(rows, list) and len(rows) == len(key), "Expected one row per item")
    specs = fields(receipt["round"])
    for row, (_, code, _) in zip(rows, key):
        validate_row(row, code, specs)
    return rows


def restore(rows, key, common):
    return {uid: {SOURCES[x]: row["X"], SOURCES[1-x]: row["Y"], common: row[common]}
            for row, (uid, _, x) in zip(rows, key, strict=True)}


def collect(directory, stage, receipts, key, previous, freeze):
    records, hashes = {}, {}
    for reader in READERS:
        name = f"{stage}-{reader}-return.json"
        raw = (directory / name).read_bytes()
        rows = validate(raw, receipts[reader], key[reader])
        hashes[name] = digest(raw)
        records[reader] = restore(rows, key[reader], "tests" if stage == "audit" else "recognition")
    lock = encode(dict(previous=previous, returns=hashes))
    path = directory / (stage + ".lock.json")
    if freeze:
        write(path, lock)
    check(path.read_bytes() == lock, f"Changed {stage} return or lock")
    return records, digest(lock)


def agreement(pairs, levels, passing):
    cells = Counter(pairs)
    return dict(levels=list(levels), n=len(pairs),
                matrix=[[cells[a, b] for b in levels] for a in levels],
                exact=sum(a == b for a, b in pairs),
                threshold_agree=sum((a in passing) == (b in passing) for a, b in pairs),
                both_pass=sum(a in passing and b in passing for a, b in pairs))


def ordinal(pairs):
    # For linear weights the scale factor cancels in the ratio of distances.
    known = [(int(a), int(b)) for a, b in pairs if "U" not in (a, b)]
    a = Counter(x for x, _ in known)
    b = Counter(y for _, y in known)
    observed = sum(abs(x-y) for x, y in known)
    expected = sum(i*j*abs(x-y) for x, i in a.items() for y, j in b.items())
    return dict(scored_by_both=len(known), exact=sum(x == y for x, y in known),
                linear_weighted_kappa=1-len(known)*observed/expected if expected else None)


def compare(cases, blind, audit):
    ratings, origins, tests, issues = [], [], [], {}
    for uid in cases:
        failures = {}
        for label, records, side, pairs, passing in (
                ("rating_old", blind, "old", ratings, ("3", "4")),
                ("rating_new", blind, "new", ratings, ("3", "4")),
                ("source_old", audit, "old", origins, ("yes",)),
                ("source_new", audit, "new", origins, ("yes",)),
                ("tests", audit, "tests", tests, ("yes",))):
            pair = tuple(records[r][uid][side] for r in READERS)
            pairs.append(pair)
            blocking = any(v not in passing for v in pair)
            if blocking or pair[0] != pair[1]:
                failures[label] = dict(r1=pair[0], r2=pair[1], blocking=blocking)
        if failures:
            issues[uid] = dict(issues=failures, decision="", method="", rationale="")
    stats = dict(projects=len(cases), projects_flagged=len(issues),
                 ratings=agreement(ratings, SCALE, {"3", "4"}), ordinal=ordinal(ratings),
                 source=agreement(origins, YES, {"yes"}), tests=agreement(tests, YES, {"yes"}),
                 recognition={r: Counter(row["recognition"] for row in blind[r].values()) for r in READERS})
    return issues, stats


def resolve(cases, template, raw):
    data = read(raw)
    check(isinstance(data, dict) and data.keys() == template.keys(), "Dispute set changed")
    status = dict.fromkeys(cases, "eligible")
    for uid, blank in template.items():
        item = data[uid]
        check(isinstance(item, dict) and item.keys() == blank.keys() and
              encode(item["issues"]) == encode(blank["issues"]), f"Modified evidence {uid}")
        method, decision, rationale = item["method"], item["decision"], item["rationale"]
        check(method in ("consensus", "third", "unresolved") and
              decision in ("retain", "exclude", "revise") and
              isinstance(rationale, str) and rationale.strip(), f"Incomplete decision {uid}")
        check(method != "unresolved" or decision == "exclude", f"Unresolved case {uid}")
        blocking = any(row["blocking"] for row in blank["issues"].values())
        check(not blocking or decision != "retain", f"Failed criterion {uid}")
        if decision != "retain":
            status[uid] = decision
    return dict(projects=status, counts=Counter(status.values()),
                methods=Counter(row["method"] for row in data.values()))


def excerpt(record, caches):
    """Read the pinned declaration as text. Never extract or import archive members."""
    filename = record["sha256"] + ".tar.gz"
    path = next((p / filename for p in caches if (p / filename).is_file()), None)
    check(path and path.stat().st_size <= 4 * 1024**2, f"Missing or oversized {filename}")
    archive = path.read_bytes()
    check(digest(archive) == record["sha256"], f"Changed archive {filename}")
    source = None
    total = 0
    with tarfile.open(fileobj=BytesIO(archive), mode="r|gz") as tar:
        for member in tar:
            total += member.size
            check(total <= 192 * 1024**2, "Archive budget exceeded")
            if member.name == record["member"]:
                check(member.isfile() and member.size <= 2 * 1024**2 and source is None,
                      "Ambiguous or invalid release member")
                source = tar.extractfile(member).read()
    check(source and digest(source) == record["source_sha256"], "Missing or changed source")
    encoding, _ = tokenize.detect_encoding(BytesIO(source).readline)
    lines = source.decode(encoding).replace("\r\n", "\n").replace("\r", "\n").split("\n")
    start, end = record["def_line"], record["line"]
    check(0 < start <= end <= len(lines), "Line outside source")
    return "\n".join(f"{i:6}  {lines[i-1]}" for i in range(max(1, start-3), min(len(lines), end+3)+1))


def sources(directory, cases, key, caches, first):
    excerpts = {(uid, k): excerpt(case[k], caches) for uid, case in cases.items() for k in SOURCES}
    hashes = {}
    for reader in READERS:
        parts = ["Private audit excerpts. Consult the full file whenever context is missing."]
        for uid, code, x in key[reader]:
            for side, k in (("X", SOURCES[x]), ("Y", SOURCES[1-x])):
                record = cases[uid][k]
                parts.append(f"{code} · {side} · {record['member']}\n"
                             f"Member SHA-256 {record['source_sha256']}\n{excerpts[uid, k]}")
        raw = ("\n\n".join(parts) + "\n").encode()
        path = directory / f"audit-{reader}-sources.txt"
        hashes[path.name] = digest(raw)
        write(path, raw)
    write(directory / "sources.lock.json", encode(dict(previous=first, files=hashes)))


def run(action, directory, caches=None):
    files, cases, receipts = build()
    if action == "build":
        directory.mkdir(parents=True, exist_ok=False)
        for name, raw in files.items():
            write(directory / name, raw)
        verify(directory, files)
        return
    verify(ARCHIVE, files)
    if action == "check":
        print(f"Rebuilt two blank packets for {len(cases)} projects. Human review pending.")
        return
    key = read(files["key.json"])
    manifest = digest(files["manifest.json"])
    blind, first = collect(directory, "blind", receipts, key, manifest, action == "seal")
    pages, audit_receipts = {}, {}
    for reader in READERS:
        audit_receipts[reader], pages[f"audit-{reader}.html"] = packet(
            cases, reader, "audit", receipts[reader]["study"], TEMPLATE.read_bytes(), first)
    if action == "seal":
        for name, raw in pages.items():
            write(directory / name, raw)
        return
    verify(directory, pages)
    if action == "sources":
        sources(directory, cases, key, caches, first)
        return
    prior = first
    lock = directory / "sources.lock.json"
    docs = [directory / f"audit-{reader}-sources.txt" for reader in READERS]
    if lock.exists() or any(doc.exists() for doc in docs):
        hashes = {doc.name: digest(doc.read_bytes()) for doc in docs}
        raw = lock.read_bytes()
        check(raw == encode(dict(previous=first, files=hashes)), "Changed source excerpts")
        prior = digest(raw)
    audit, second = collect(directory, "audit", audit_receipts, key, prior, action == "compare")
    disputes, stats = compare(cases, blind, audit)
    decisions = directory / "decisions.json"
    if action == "compare":
        write(decisions, encode(disputes))
        return
    raw = decisions.read_bytes()
    summary = dict(blind_lock=first, audit_lock=second, decisions=digest(raw),
                   before_resolution=stats, resolution=resolve(cases, disputes, raw))
    write(directory / "summary.json", encode(summary))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("check")
    optional = commands.add_parser("sources", help="Prepare private excerpts after sealing")
    optional.add_argument("directory", type=Path)
    optional.add_argument("caches", nargs="+", type=Path)
    for name in ("build", "seal", "compare", "summarize"):
        commands.add_parser(name).add_argument("directory", type=Path)
    args = parser.parse_args()
    run(args.action, getattr(args, "directory", None), getattr(args, "caches", None))
