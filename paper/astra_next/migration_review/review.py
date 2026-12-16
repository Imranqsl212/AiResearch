"""Build and verify two independent sets of blank release-review packets offline."""

import argparse
import ast
from collections import Counter
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ARCHIVE = HERE / "packets"
SEED = "paired-release-review-4"
PINS = {
    "human/review.py": "55b7303fac14f552a522a12896008f4d2e547b7e271d3eefda1218c2de7632b7",
    "migrations/fixtures.py": "92fb49a62160831756e43419ad34f932ba59995d08f2e79b148a67bfb035b874",
    "migrations/spec.json": "5734249a2bf9d283575b5a29da5d3b5fb7a07c79eb84cbee2cc6761bc3325d06",
    "migrations/snapshots.json": "a9e989fff1f93d31443d3b5488ef84058d1bfdfbe8701564f5e0f9b122eb90b2",
    "compat_checks/holdout.json": "5f83b8f77b807833190588292fea90c6ce647b0e82eafa6d13429fbe0143218b",
    "migrations/notices/M01.txt": "b846415d1b514e9c1dff14a22deb906d794bc546ca6129f950a18cd091e2a669",
    "migrations/notices/M02.txt": "b70e7e9b742f1cc6f948b34c16aa39ffece94196364bc88ff0d2180f0028fac5",
    "migrations/notices/M03.txt": "a37aecf3fce6be24fe6e344aac1fb62282aa3df99852151577d98712aeafae1d",
    "migrations/notices/M04.txt": "cdfab50d37d8ead06468fb76a3abafcd05c16749ec8a18eebfa50fd48c7cb2d2",
}
CONTEXT = {
    "M01": ("`f(text, allow_unicode=False)` makes a URL slug. By default apply NFKD and discard "
            "non-ASCII characters. With the option enabled use NFKC. Lowercase and remove everything "
            "except Python word characters, whitespace and the ASCII hyphen."),
    "M02": ("`f(text)` prepares a platform label. Preserve case and all characters outside the stated "
            "replacements. An ordinary space means U+0020."),
    "M03": ("`f(text)` prepares a string for insertion into markup. Judge the returned string. "
            "No particular renderer is assumed."),
    "M04": ("`f(text)` returns a Boolean for a table cell. The ordinary test attempts Python float "
            "conversion. It accepts finite results and accepts nonfinite results only when the entire "
            "lowercased input equals `inf`, `-inf` or `nan`."),
}


def pinned(name, root=ROOT):
    raw = (root / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINS[name]:
        raise ValueError(f"Unexpected bytes in {name}")
    return raw


def protocol():
    # Reuse the immutable CSV schema, private receipts and decision rules.
    # No input readers or packet constructors from the older study are called.
    name = "human/review.py"
    pinned(name)
    spec = spec_from_file_location("_two_reader_protocol", ROOT / name)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


forms = protocol()
require = forms.require


def original_rows(source):
    # Read only the literal table. Do not import study code or run upstream code.
    table, = (node.value for node in ast.parse(source).body if isinstance(node, ast.Assign)
              and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
              and node.targets[0].id == "ROWS")
    return ast.literal_eval(table)


def probes(case, initial, extra):
    uid = case["id"]
    require(len(initial) == 13 and len(extra) == 24, f"Wrong call count for {uid}")
    calls = []
    for i, entry in enumerate(initial):
        require(2 <= len(entry) <= 4, "Unexpected original call")
        x, left, *other = entry
        right = other[0] if other else left
        kw = {"allow_unicode": other[1]} if len(other) == 2 else {}
        calls.append(("V01" if not i else f"H{i:02}", "original", [x], kw, [left, right]))
    for i, row in enumerate(extra, 1):
        calls.append((f"I{i:02}", row["origin"], row["args"], row["kwargs"], row["outputs"]))
    seen = set()
    for probe, family, args, kw, pair in calls:
        require(family.isalpha() and len(args) == 1 and type(args[0]) is str, "Incorrect input")
        require(kw == {} or (uid == "M01" and set(kw) == {"allow_unicode"}
                             and type(kw["allow_unicode"]) is bool), "Unexpected keyword")
        require(len(pair) == 2 and all(type(t) is (bool if uid == "M04" else str) for t in pair),
                f"Incorrect output type for {uid}/{probe}")
        key = forms.encode([args, kw])
        require(key not in seen, f"Duplicate call in {uid}")
        seen.add(key)
    require(calls[0][2] == [case["witness"]] and calls[0][4][0] != calls[0][4][1], "Wrong witness")
    for group in (calls[1:13], calls[13:]):
        require({pair[0] == pair[1] for *_, pair in group} == {True, False}, "Missing contrast")
    return calls


def study(root=ROOT):
    data = {k: pinned(k, root) for k in PINS}
    cases = json.loads(data["migrations/spec.json"])
    snapshot = json.loads(data["migrations/snapshots.json"])
    original = original_rows(data["migrations/fixtures.py"])
    extra = json.loads(data["compat_checks/holdout.json"])
    require(len(cases) == 4 and {c["id"] for c in cases} == original.keys() == extra.keys()
            == CONTEXT.keys(), "Task alignment")
    require(snapshot.keys() == {f"{uid}-{s}" for uid in CONTEXT for s in (0, 1)}, "Release alignment")
    tasks = {}
    for case in cases:
        uid = case["id"]
        require(len(case["contracts"]) == len(case["versions"]) == 2, "Expected two releases")
        notice = data[f"migrations/notices/{uid}.txt"]
        if uid == "M03":
            notice += b"\n"  # The upstream notice has one additional terminal LF.
        for s, version in enumerate(case["versions"]):
            src = snapshot[f"{uid}-{s}"]
            start, end = src["lines"]
            body = src["body"]
            require(forms.sha(body.encode()) == src["body_sha256"]
                    and body.startswith("def " + case["entry"] + "(")
                    and len(body.splitlines()) == end - start + 1, f"Source mismatch in {uid}")
            require(forms.sha(notice) == version["license_sha256"], f"Notice mismatch in {uid}")
        tasks[uid] = (case, probes(case, original[uid], extra[uid]))
    return tasks, snapshot


def assignments():
    def draw(*parts):
        return forms.sha("/".join((SEED, *parts)).encode())

    ranked = sorted(CONTEXT, key=lambda uid: draw("side", uid))
    for number, reader in enumerate(forms.READERS):
        for uid in sorted(CONTEXT, key=lambda uid: draw("order", reader, uid)):
            item = "P" + draw("code", reader, uid)[:7].upper()
            x = (ranked.index(uid) + number) % 2
            yield reader, item, uid, x, 1 - x, f"S{x+1}", f"S{2-x}"


def group(probe, kwargs, values):
    phase = {"V": "visible", "H": "hidden", "I": "additional"}[probe[0]]
    option = "default" if not kwargs else "allow_unicode=" + forms.encode(kwargs["allow_unicode"])
    effect = "shared" if values[0] == values[1] else "separating"
    return f"{phase}/{option}/{effect}"


def evidence(case, snapshot, item, x, y):
    uid = case["id"]
    lines = [f"## {item} · {case['repo']} · `{case['entry']}`", "", CONTEXT[uid], ""]
    for side, s in (("X", x), ("Y", y)):
        lines.append(f"- **{side}** (S{s+1}) {case['contracts'][s]}")
    lines.append("")
    for s, version in enumerate(case["versions"]):
        url = f"https://github.com/{case['repo']}/blob/{version['revision']}"
        start, end = snapshot[f"{uid}-{s}"]["lines"]
        lines.append(f"- S{s+1} · {version['tag']} · [{case['path']} lines {start}–{end}]"
                     f"({url}/{case['path']}#L{start}-L{end}) · [{case['terms']}]({url}/{case['license']})")
    return "\n".join(lines)


def build():
    tasks, snapshot = study()
    key = list(assignments())
    require(len({row[1] for row in key}) == 8, "Duplicate item codes")
    files = {"key.csv": forms.sheet("reader item task x y source_x source_y".split(), [list(t) for t in key]),
             "decisions.csv": forms.sheet(forms.ISSUES, []),
             "incidents.csv": forms.sheet("phase packet item issue action".split(), [])}
    groups = Counter()
    for reader in forms.READERS:
        blind = [(HERE / "blind.md").read_text(encoding="utf-8").strip()]
        audit = [(HERE / "audit.md").read_text(encoding="utf-8").strip()]
        items, calls = [], []
        for who, item, uid, x, y, _, _ in key:
            if who != reader:
                continue
            case, rows = tasks[uid]
            req = case["contracts"]
            items.append([item])
            blind.append(f"## {item}\n\n{CONTEXT[uid]}\n\n**X** {req[x]}\n\n**Y** {req[y]}")
            audit.append(evidence(case, snapshot, item, x, y))
            for probe, family, args, kw, pair in rows:
                calls.append([item, probe, family, "args=" + forms.encode(args), "kwargs=" + forms.encode(kw),
                              "x=" + forms.encode(pair[x]), "y=" + forms.encode(pair[y])])
                if reader == forms.READERS[0]:
                    groups[group(probe, kw, pair)] += 1
        require(len(items) == 4 and len(calls) == 148, "Incomplete reader packet")
        for stage, pages, fields in (("blind", blind, forms.BLIND), ("audit", audit, forms.AUDIT)):
            files[f"{stage}/{reader}/README.md"] = ("\n\n".join(pages) + "\n").encode()
            files[f"{stage}/{reader}/{reader}.csv"] = forms.sheet(fields, items)
        files[f"audit/{reader}/{reader}-calls.csv"] = forms.sheet(forms.CALLS, calls)
    files["manifest.json"] = forms.report({
        "status": "pending", "readers": len(forms.READERS), "tasks": len(tasks), "seed": SEED,
        "calls_per_reader": sum(groups.values()), "calls_by_group": groups,
        "output_labels_per_reader": 2 * sum(groups.values()), "inputs_sha256": PINS,
        "procedure_sha256": {name: forms.sha((HERE / name).read_bytes())
                             for name in ("review.py", "README.md", "blind.md", "audit.md")},
        "files_sha256": {name: forms.sha(raw) for name, raw in files.items()},
    })
    return files


def paired_counts(records):
    tasks, _ = study()
    by_group = {}
    for uid, (_, rows) in tasks.items():
        for probe, _, _, kw, pair in rows:
            left, right = [tuple(records[uid][r][f"{probe}.{side}"] for side in (0, 1))
                           for r in forms.READERS]
            totals = by_group.setdefault(group(probe, kw, pair), Counter())
            totals.update(pairs=1, exact_agreement=int(left == right),
                          both_pass=int(left == right == ("yes", "yes")))
    return by_group


def summarize(records, receipt, decisions):
    template, stats, recognition = forms.compare(records)
    status = {uid: "eligible" for uid in records}
    methods = Counter()
    for where, row in forms.read_form(decisions, template, 5, "decisions.csv"):
        uid, method = row["task"], row["method"]
        require(row["rationale"], f"{where} requires evidence")
        methods[method] += 1
        status[uid] = forms.disposition(status[uid], row["blocking"], method, row["decision"], where)
    return forms.report({
        "audit_lock_sha256": receipt, "decisions_sha256": forms.sha(decisions),
        "task_status": status, "counts": Counter(status.values()), "before_resolution": stats,
        "recognition_by_reader_task": recognition, "resolution_methods": methods,
        "paired_calls": paired_counts(records),
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--check", action="store_true")
    for flag in ("build", "seal-blind", "seal-audit", "compare", "summarize"):
        actions.add_argument("--" + flag, type=Path, metavar="DIR")
    args = parser.parse_args()
    files = build()
    if args.build:
        args.build.mkdir(parents=True, exist_ok=False)
        for name, raw in files.items():
            forms.create(args.build / name, raw)
        forms.check_archive(args.build, files)
        return
    forms.check_archive(ARCHIVE, files)
    if args.check:
        print("Two blank sets verified. Four tasks and 148 paired calls per reader. Human review pending.")
    elif args.seal_blind:
        forms.sealed(args.seal_blind, files, "blind")
    elif args.seal_audit:
        forms.sealed(args.seal_audit, files, "audit")
    else:
        directory = args.compare or args.summarize
        records, receipt = forms.sealed(directory, files)
        if args.compare:
            forms.create(directory / "decisions.csv", forms.compare(records)[0])
        else:
            decisions = (directory / "decisions.csv").read_bytes()
            forms.create(directory / "summary.json", summarize(records, receipt, decisions))


if __name__ == "__main__":
    main()
