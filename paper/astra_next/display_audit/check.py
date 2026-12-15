"""Recount equal expected outputs in the 64 static two-contract tasks."""
import argparse
import ast
from bisect import bisect_left
import gzip
from hashlib import sha256
import json
from pathlib import Path
from statistics import median_high, median_low


PINS = {
    "lineage/history.json": "d54c78c6cb8c2fb91bd53f3b3f2cee5c8e7eb510687831e9fa72bb0134ee07db",
    "cases/initial.json": "1c1f49dd404b0d5700b5d163beee48d500ce0de9d4ed20147baf0d6fdfff083a",
    "cases/js/receipt.json": "54276616ae5a18c079f2f2894f11ebbab94053204be07ad52196294a65258461",
    "js_grading/receipt.json": "eb0d502afe0ed772f56bfc02f8a0d0119e6eb191caa69690bbb4c4361cda4c22",
    "js_evidence/receipt.json": "8d3a0a3353b91b89e5a19816eafeff4cc9e0dfb117de6959d3560690e8b370ca",
    "cases/go_java/receipt.json": "5c069bf8b1c8623129afcb8e5493874c42e91f73094291c4621ec1bcc45fcc5f",
    "upstream/verification.json": "6da0cc452303297a9344273e21f6b8324b7c90e49de6cc62c5b80a79401a5b5b",
    "independent/verification.json": "cc3bfd1058596307269ead29a4134ee160766af5ab1b5d153e20a98ccf7dc542",
    "transfer/controls.json.gz": "edb371b08a8dc017ff8beb07b8d0fb73cd5cd45042b8b00fd961a5a58a07f427",
    "migrations/spec.json": "5734249a2bf9d283575b5a29da5d3b5fb7a07c79eb84cbee2cc6761bc3325d06",
    "migrations/snapshots.json": "a9e989fff1f93d31443d3b5488ef84058d1bfdfbe8701564f5e0f9b122eb90b2",
    "migrations/controls.json.gz": "2004a5b0076cdd3becb57e4b097130e668b99ff4f7f401f2058f1e1701d32382",
    "migrations/fixtures.py": "92fb49a62160831756e43419ad34f932ba59995d08f2e79b148a67bfb035b874",
    "compat_checks/sources.json": "fd55a4c91f4af39931b50da6a5ef0fcac7ed6b6abd824734cf6a80daafe0068d",
}
LEGACY = {
    "checks.json": "d479499d445016ac23a1e7ccd4c6f59a722c30841da4ba523796d93754c96d3b",
    "checks-alt.json": "84a0939427936776d9690c117b103cbc0dfb212f308ca49d73bc5fcd0ff32e17",
}
GROUPS = ("display", "ordinary", "keywords")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sha(b):
    return sha256(b).hexdigest()


def canonical(x, *, sort=True, ascii=False):
    return json.dumps(x, ensure_ascii=ascii, allow_nan=False, sort_keys=sort,
                      separators=(",", ":")).encode()


def unique(items):
    obj = dict(items)
    require(len(obj) == len(items), "duplicate JSON member")
    return obj


def read(path, pin):
    raw = path.read_bytes()
    require(sha(raw) == pin, f"changed bytes in {path.name}")
    if path.suffix == ".py":
        return raw
    if path.suffix == ".gz":
        raw = gzip.decompress(raw)
    return json.loads(raw, object_pairs_hook=unique)


def summarize(calls):
    """Input is a sequence of (positional arguments, named arguments, paired outputs)."""
    by_group = {name: [] for name in GROUPS}
    used = set()
    for i, (args, kw, outputs) in enumerate(calls):
        require(type(args) is list and type(kw) is dict and type(outputs) is list
                and len(outputs) == 2, "malformed call")
        key = canonical([args, kw])
        require(key not in used, "repeated call within task")
        used.add(key)
        same = canonical(outputs[0]) == canonical(outputs[1])
        require(i or (not kw and not same), "ambiguous or named display")
        by_group["display" if i == 0 else "keywords" if kw else "ordinary"].append(same)
    require(by_group["display"] and False in by_group["ordinary"], "missing separator")
    return {name: (sum(flags), len(flags)) for name, flags in by_group.items()}


def pilot_outputs(name, x):
    """Small restricted-domain recalculations for the six initial fixtures."""
    if name == "emit":
        return [json.dumps(x, sort_keys=s) for s in (True, False)]
    if name == "totals":
        sums = [sum(x[:j]) for j in range(len(x)+1)]
        return [sums, sums[1:]]
    if name == "row":
        quoted = ['"' + s.replace('"', '""') + '"' for s in x]
        minimal = [q if len(x) == 1 and not s or set(s) & set(',"\n\r') else s
                   for s, q in zip(x, quoted)]
        return [",".join(fields)+"\r\n" for fields in (quoted, minimal)]
    if name == "count":
        present = [n for n in x if n is not None]
        return [len(set(present)), len(present)]
    if name == "middle":
        return [median_low(x), median_high(x)]
    require(name == "ranks", "unrecognized initial fixture")
    return [[1.0 + bisect_left(base, n) for n in x] for base in (sorted(set(x)), sorted(x))]


def adapters(data):
    original, js, gj = (data[f] for f in ("cases/initial.json", "cases/js/cases.json",
                                         "cases/go_java/cases.json"))
    require((len(original), len(js), len(gj)) == (6, 28, 16), "adapter counts")
    reg = data["lineage/history.json"]["tasks"]
    node = data["cases/js/receipt.json"]
    embedded = data["js_grading/receipt.json"]
    selected = data["js_evidence/receipt.json"]
    require(embedded["cases_sha256"] == selected["pins"]["../cases/js/cases.json"] == node["sha256"]["cases.json"]
            and embedded["comparisons"] == 448 and len(selected["records"]) == 14
            and selected["records"].keys() <= {c["id"] for c in js}, "JS reference metadata")
    jvm = data["cases/go_java/receipt.json"]
    require(node["diagnostics"] == 28 and node["comparisons"] == 448 and
            jvm["counts"]["reference_matches"] == 320, "adapter reference coverage")
    for i, task in enumerate(original+js+gj, 1):
        uid = f"C{i:02d}"
        name = task["id"]
        require(reg[uid]["id"] == name and (i <= 6 or uid == name), "registry order")
        calls = [([r["input"]], {}, r["outputs"]) for r in task["examples"]]
        require(len(calls) == (5 if i <= 6 else 8 if i <= 34 else 10), "adapter size")
        counts = summarize(calls)
        equal, n = counts["ordinary"]
        if i <= 6:
            old = reg[uid]["pilot"]
            examples = [[x, *y] for [x], _, y in calls]
            require(sha(canonical(examples, sort=False)) == old["examples"] and
                    [sha(t.encode()) for t in task["files"]] == old["bodies"], "pilot mapping")
            for [x], _, y in calls:
                require(canonical(pilot_outputs(name, x)) == canonical(y), "initial oracle "+uid)
        elif i <= 34:
            require(node["hiddenSeparatingByCase"][uid] == n-equal, "JS reference "+uid)
            if uid in selected["records"]:
                for (_, _, y), actual in zip(calls, selected["records"][uid][:8], strict=True):
                    require(canonical(y) == canonical(actual[:2]), "JS baseline outputs "+uid)
        else:
            meta = jvm["results"][i-35]
            pairs = [y for _, _, y in calls]
            by_mode = list(zip(*pairs))
            require(meta["id"] == uid and meta["reference_matches"] == 20 and
                    meta["invariant_additional"] == equal and meta["separating_additional"] == n-equal
                    and sha(canonical(by_mode, ascii=True)) == meta["reference_outputs_sha256"],
                    "Go/Java reference "+uid)
        yield uid, counts


def migrations(data):
    expr, = (s.value for s in ast.parse(data["migrations/fixtures.py"]).body if isinstance(s, ast.Assign)
             and any(isinstance(n, ast.Name) and n.id == "ROWS" for n in s.targets))
    base = ast.literal_eval(expr)
    for spec in data["migrations/spec.json"]:
        uid = spec["id"]
        source = data["compat_checks/sources.json"]["projects"][uid]
        require(all(spec[k] == source[k] for k in ("repo", "entry", "path")), "source mapping")
        files = []
        for i, (version, side) in enumerate(zip(spec["versions"], source["versions"], strict=True)):
            snap = data["migrations/snapshots.json"][f"{uid}-{i}"]
            require(all(version[k] == side[k] for k in ("revision", "tag")) and
                    version["module_sha256"] == side["audit"]["module_sha256"] and
                    snap["lines"] == side["audit"]["lines"] and
                    sha(snap["body"].encode()) == snap["body_sha256"], "source revision "+uid)
            files.append(snap["context"]+snap["body"])
        calls = []
        for item in base[uid]:
            require(len(item) in (2, 3, 4), "migration row shape")
            kw = {"allow_unicode": item[3]} if len(item) == 4 else {}
            calls.append(([item[0]], kw, [item[1], item[2] if len(item) > 2 else item[1]]))
        require(calls[0][0] == [spec["witness"]], "migration display")
        yield uid, spec["entry"], files, calls


def upstream(data):
    for task, meta in zip(data["upstream/cases.json"], data["upstream/verification.json"]["cases"], strict=True):
        uid = task["id"]
        require(meta["id"] == uid and bool(task.get("unpack")) == (uid == "U09"), "upstream mapping")
        variants = data["upstream/provenance.json"][uid]["variants"]
        require([sha(t.encode()) for t in task["files"]] == [r["file_sha256"] for r in variants],
                "upstream variants "+uid)
        calls = [(e["input"] if uid == "U09" else [e["input"]], {}, e["outputs"]) for e in task["examples"]]
        same, n = summarize(calls)["ordinary"]
        require(meta["hidden_common"] == same and meta["hidden_separating"] == n-same and
                meta["default_calls"] == 26, "upstream base "+uid)
        yield uid, task["entry"], task["files"], calls


def reference_keys(entry, files, calls, bank, space):
    """Only recompute receipt addresses. Source text remains inert."""
    require(len(files) == 2, "source count")
    for j, body in enumerate(files):
        text = body.rstrip()+"\n"*space+"def transform(x):\n    return "+entry+"(*x[0], **x[1])\n"
        for args, kw, y in calls:
            key = sha(canonical([text, [args, kw]], sort=False, ascii=True))
            require(canonical(bank[key]) == canonical({"status": "ok", "output": y[j]}),
                    "reference receipt mismatch "+entry)
            yield key


def python_tasks(data, release):
    source = "migrations" if release else "transfer"
    controls = data[source+"/controls.json.gz"]["results"]
    extra = data[("compat_checks" if release else "independent")+"/holdout.json"]
    task_rows = migrations(data) if release else upstream(data)
    seen = set()
    for uid, entry, files, original in task_rows:
        independent = [(r["args"], r["kwargs"], r["outputs"]) for r in extra[uid]]
        require(len(original) == 13 and len(independent) == 24, "fixture partition "+uid)
        calls = original+independent
        counts = summarize(calls)
        if release:
            require(all(len(x) == 1 and type(x[0]) is str and
                        all(type(y) is (bool if uid == "M04" else str) for y in out)
                        and (not kw or uid == "M01" and set(kw) == {"allow_unicode"}
                             and type(kw["allow_unicode"]) is bool) for x, kw, out in calls), "release types")
        else:
            meta = data["independent/verification.json"]["cases"][uid]
            base = summarize(original)["ordinary"][0]
            common, total = counts["ordinary"]
            same, named = counts["keywords"]
            require(common-base == meta["default_same"] and total-common-(12-base) == meta["default_different"]
                    and same == named == meta["keyword_same"], "independent labels "+uid)
        seen.update(reference_keys(entry, files, calls, controls, 3 if release else 2))
        yield uid, counts
    require((len(seen), len(controls)) == ((296, 296) if release else (740, 1156)), "receipt coverage")


def rows(root):
    """Return equal counts and denominators per task and display/ordinary/keywords stratum."""
    root = Path(root)
    data = {name: read(root/name, pin) for name, pin in PINS.items()}
    for key in ("cases/js/receipt.json", "cases/go_java/receipt.json",
                "upstream/verification.json", "independent/verification.json"):
        for name, pin in data[key]["sha256"].items():
            directory = "upstream" if name in ("cases.json", "provenance.json") and key.startswith(
                "independent/") else key.rsplit("/", 1)[0]
            path = directory+"/"+name
            require(sha((root/path).read_bytes()) == pin, "reference metadata "+path)
            if name in ("cases.json", "provenance.json", "holdout.json"):
                data[path] = read(root/path, pin)
    data["compat_checks/holdout.json"] = read(root/"compat_checks/holdout.json",
                                              data["compat_checks/sources.json"]["holdout_sha256"])
    require(sha((root/"js_grading/verify.py").read_bytes()) == data["js_grading/receipt.json"]["verifier"]
            and sha((root/"js_evidence/measure.mjs").read_bytes()) ==
            data["js_evidence/receipt.json"]["pins"]["measure.mjs"], "JS verifier identity")
    sandbox = sha((root/"sandbox.py").read_bytes())
    runners = {"sandbox.py": sandbox, "execution.py": sha((root/"migrations/execution.py").read_bytes())}
    require(data["transfer/controls.json.gz"]["runner"] == sandbox and
            data["migrations/controls.json.gz"]["runner"] == sha(canonical(runners)), "control identity")
    entries = [*adapters(data), *python_tasks(data, False), *python_tasks(data, True)]
    expected = [f"{prefix}{i:02d}" for prefix, n in (("C", 50), ("U", 10), ("M", 4)) for i in range(1, n+1)]
    require([uid for uid, _ in entries] == expected, "task inventory")
    return dict(entries)


def legacy(folder, root, counted):
    """Optional checks for the two original CPython/library environments in the source checkout."""
    history = read(root/"lineage/history.json", PINS["lineage/history.json"])
    for name, pin in LEGACY.items():
        receipt = read(folder/name, pin)
        require(receipt["source_sha256"] == history["pilot"] and receipt["sides_per_input"] == 2
                and receipt["mismatches"] == 0, "historical adapter receipt")
        for uid in list(counted)[:6]:
            old = receipt["tasks"][history["tasks"][uid]["id"]]
            require(old["fixture_inputs"] == 5 and old["fixture_separating"] == 5-counted[uid]["ordinary"][0],
                    "historical adapter separation "+uid)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot-receipts", type=Path, help="optional path to paper/astra/corpus")
    parser.add_argument("--all", action="store_true", help="also list per-task counts")
    args = parser.parse_args()
    base = Path(__file__).resolve().parents[1]
    results = rows(base)
    if args.pilot_receipts:
        legacy(args.pilot_receipts, base, results)
        print("Both historical receipts agree")
    for label in ("C", "U", "M", "all"):
        ids = [k for k in results if k.startswith(label) or label == "all"]
        totals = {g: tuple(map(sum, zip(*(results[k][g] for k in ids)))) for g in GROUPS}
        print(label, len(ids), totals)
    if args.all:
        for uid, groups in results.items():
            print(uid, groups)
