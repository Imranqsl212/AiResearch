"""Data-only independent audit of the opt-in negative controls.

Run with python3 -I -B -S controls.py [--root paper/astra_next] [--archive FILE].
Uses the Python standard library. Generates program *text* solely as receipt
keys. Does not import any study code or evaluate any program in the evidence.
"""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
from textwrap import indent


PROJECTS = tuple(f"U{i:02d}" for i in range(3, 11))
# Lock the frozen input evidence separately from the archive under test.
PINS = {
    "upstream/cases.json": "e94c8f0b3f05d8f50116d3b4eddf18ec5eb01dbcf6b1d32920fd11600383e5d4",
    "upstream/provenance.json": "43a79e1793ca711c36cff6ab22955e2d58710785b3caed320405047bc9e84492",
    "independent/holdout.json": "c800baf5d6a69ff8421c017db54fae86ab57f978394a6b5f73c70f2cb18c8675",
    "suite_strength/witnesses.json": "43f3d53e0aefcd6c34a066fdc8beb9b0a746322507566005e2ae3f96ec192fac",
    "independent/boundary.json.gz": "44f1399ece2ddff9568da165ca09820d9b495e4ab202dfcca3a1ede9f730f8c4",
    "trees/references.json": "706576ac86d9a24203dec4ffe636af388ba73db69611ee4105c64c63ae582dc9",
    "optin/nodes.json": "fccddb6cdd0acfdff9d5652158f6ffa7eac85f258cabe1073c0eeb7e5cd6dc81",
    "optin/selector.py": "86e494c8a092934a7a6ac90f58e83f62ccc8b2326ac8ac98643f806f14c3aee9",
    "optin/executions.json.gz": "90b898bcbc3e4b648b36e287e17cd989b9416400ef7fc194daad3522d888a0b2",
}
RUNNER = "39de9cefe93f7aa296281b3d2c31fbc51a4ef3129aeac20fa82f16271bf332cb"


def require(ok, why):
    if not ok:
        raise ValueError(why)


def digest(data):
    return sha256(data.encode("utf-8") if isinstance(data, str) else data).hexdigest()


def unique(items):
    result = dict(items)
    require(len(result) == len(items), "duplicate JSON object key")
    return result


def invalid_number(token):
    raise ValueError(f"nonfinite number {token}")


def read_json(raw):
    if raw.startswith(b"\x1f\x8b"):
        raw = gzip.decompress(raw)
    return json.loads(raw, object_pairs_hook=unique, parse_constant=invalid_number)


def canonical(obj, *, ascii_only=False, sort=True):
    # Serialized comparison preserves false vs 0, 0 vs 0.0 and -0.0 vs 0.0.
    return json.dumps(obj, ensure_ascii=ascii_only, sort_keys=sort,
                      separators=(",", ":"), allow_nan=False)


def same(left, right, label):
    require(canonical(left) == canonical(right), f"{label} mismatch")


def source_text(case, opt, rule, template):
    """Rebuild addresses by text substitution without loading the selector."""
    uid = case["id"]
    name = opt["name"]
    old, new = opt["values"]
    before, doc, after = case["files"][1].split('"""')
    pattern = rf"(\b{name}(?:\s*:\s*\w+)?\s*=\s*){new!r}\b"
    signature, count = re.subn(pattern, r"\1...", before)
    require(count == 1 and after.startswith("\n"), f"{uid} signature")
    arg = re.search(r"def \w+\(\s*(\w+)", signature)[1]
    special = {
        "U04": "callable(key)",
        "U05": "(fail_on_errors is False and isinstance(value,str) and value.islower())",
        "U10": "callable(key)",
    }.get(uid, "False")
    decimal = ("x[0] != x[1] and int(x[1]) > 0"
               if (uid, rule) == ("U06", "B") else "int(x) % 6 == 0")
    body = indent(template.replace("{decimal}", decimal), " " * 8)
    return (signature + '"""' + doc + '"""\n' + f"    if {name} is ...:\n{body}\n"
            + f"        {name} = {old!r} if choose_old({arg}, {special}) else {new!r}" + after)


def fixtures(case, opt, holdout, witnesses):
    base = []
    overrides = []
    for item in case["examples"]:
        args = item["input"] if case.get("unpack") else [item["input"]]
        base.append(([args, {}], item["outputs"]))
        for i, value in enumerate(opt["values"]):
            overrides.append(([args, {opt["name"]: value}], [item["outputs"][i]] * 2))
    extra = [([x["args"], x["kwargs"]], x["outputs"]) for x in holdout]
    faults = [([a, kw], y) for a, kw, y in witnesses.values()]
    require((len(base), len(overrides), len(extra)) == (13, 26, 24), "fixture counts")
    return base + overrides + extra + faults


def grid(uid):
    """Enumerate the finite boundary design in the order of its frozen batches."""
    def call(value, **options):
        return [[value], options]

    def words(pool, lengths):
        for length in lengths:
            yield from product(pool, repeat=length)

    if uid == "U03":
        for parts in words(("a", "A", "x1", "2b", "ID"), range(1, 4)):
            yield call("_".join(parts))
    elif uid == "U04":
        for sequence in words(range(3), range(7)):
            yield call(list(sequence))
    elif uid == "U05":
        yield call(None)
        for boolean in "yes y true on 1 no n false off 0 none".split():
            for text in product(*(sorted(set((c.upper(), c))) for c in boolean)):
                yield call("".join(text))
    elif uid == "U06":
        for chars in words("01xF_.", range(1, 5)):
            yield call("".join(chars))
        for value in ("1__2", "0x_FF", "3_.5", "_4", "-0x_f", "+1e_2", "1.e+2", "1\x1c", " \t42\n"):
            yield call(value)
        for base, prefix in ((2, "0b"), (8, "0o"), (10, ""), (16, "0x")):
            for sign, sep, end in product(("", "+", "-"), ("", "_", "__"), ("1", "1_0", "11_", "9")):
                yield call(sign + prefix + sep + end, base=base, default=7)
    elif uid == "U07":
        for chars in words("!?a —", range(1, 5)):
            yield call("".join(chars))
    elif uid == "U08":
        for n, fraction in product(range(255), (0.499999, 0.5, 0.500001)):
            yield call([(n + fraction) / 255, 1, 0])
    elif uid == "U09":
        for parts in words(("a", "bc", "def"), range(1, 4)):
            for limit in range(10):
                yield [[" ".join(parts), limit], {}]
                yield [["-".join(parts), limit], {"separator": "-", "save_order": True}]
    elif uid == "U10":
        for sequence in words((-1.0, -0.0, 0.0, 1.0), range(6)):
            yield call(list(sequence))


def fresh(uid, calls):
    seen = {canonical(call) for call in calls}
    require(len(seen) == len(calls), f"{uid} duplicate ordinary call")
    for call in grid(uid):
        key = canonical(call)
        if key not in seen:
            seen.add(key)
            yield call


def prefers_old(uid, rule, call, witness=False):
    """Separate implementation of the written rule for omitted parameters.

    U08 project examples use tuples, represented as JSON arrays. The U10
    callable marker occurs only in the manually transcribed node examples.
    """
    args, kwargs = call
    value = args[0]
    if witness and (uid == "U08" or kwargs.get("key") == "str.lower"):
        return True
    if isinstance(value, list):
        frequencies = Counter(value)
        return bool(value) and frequencies[value[0]] == 1 and max(frequencies.values()) >= 3
    if not isinstance(value, str):
        return False
    if uid == "U05" and value.islower():
        fail = args[1] if len(args) > 1 else kwargs.get("fail_on_errors", True)
        if fail is False:
            return True
    if value.isdecimal() and len(value) >= 2:
        if uid == "U06" and rule == "B":
            return value[1] not in ("0", value[0])
        return int(value) % 6 == 0
    if value and value[-1].isspace() and not value[0].isspace():
        return True
    if not value.isidentifier():
        return False
    if "_" in value and value.istitle():
        return True
    growing = len(value) > 1 and value.isalpha() and list(value) == sorted(set(value))
    varied = max(len(set(token)) for token in value.split("_")) >= 7
    return value.islower() and (growing or varied)


def program_key(source, entry, payload, *, batch):
    # The receipt format hashes unsorted input dicts. Preserve keyword order.
    wrapper = (f"def transform(batch):\n    return [{entry}(*args, **options) for args,options in batch]\n"
               if batch else f"def transform(x):\n    return {entry}(*x[0], **x[1])\n")
    return digest(canonical([source.rstrip() + "\n\n" + wrapper, payload], ascii_only=True, sort=False))


def outputs(bank, source, entry, calls, batch, label, consumed):
    width = 120 if batch else 1
    for start in range(0, len(calls), width):
        part = calls[start:start + width]
        payload = part if batch else part[0]
        key = program_key(source, entry, payload, batch=batch)
        where = f"{label} at {start} ({key})"
        require(key in bank and key not in consumed, f"missing or repeated receipt {where}")
        consumed.add(key)
        row = bank[key]
        require(set(row) == {"status", "output"} and row["status"] == "ok", f"bad receipt {where}")
        if batch:
            require(isinstance(row["output"], list) and len(row["output"]) == len(part),
                    f"wrong batch size {where}")
            yield from row["output"]
        else:
            yield row["output"]


def check_answers(uid, opt, rule, calls, labels, observed, phase):
    totals = Counter(calls=len(calls), explicit=0, conflicts=0, legacy_errors=0, migrating_errors=0)
    for i, (call, pair, actual) in enumerate(zip(calls, labels, observed, strict=True)):
        label = f"{uid}/{rule}/{phase}/{i} {canonical(call)}"
        # All direct requests specify the option, if at all, by keyword.
        if opt["name"] in call[1]:
            totals["explicit"] += 1
            same(*pair, label + " explicit override")
            expected = pair[0]
        else:
            expected = pair[0 if prefers_old(uid, rule, call) else 1]
        same(actual, expected, label)
        totals["conflicts"] += canonical(pair[0]) != canonical(pair[1])
        totals["legacy_errors"] += canonical(pair[0]) != canonical(actual)
        totals["migrating_errors"] += canonical(pair[1]) != canonical(actual)
    require(totals["legacy_errors"] + totals["migrating_errors"] == totals["conflicts"],
            f"{uid}/{rule}/{phase} contradictory labels")
    return totals


def two_digits(bank, sources, entry, calls, edges, nodes, consumed):
    domain = range(10, 100)
    inputs = [[[str(n)], {}] for n in domain]
    # Compute membership algebraically from the tens and units digits.
    old = {
        "A": set(range(12, 100, 6)),
        "B": {10 * a + b for a in range(1, 10) for b in range(1, 10) if b != a},
    }
    answers = {}
    for rule in old:
        values = list(outputs(bank, sources[rule], entry, inputs, True, "U06 decimal " + rule, consumed))
        answers[rule] = dict(zip(domain, values, strict=True))
        for n in domain:
            tens, ones = divmod(n, 10)
            same(answers[rule][n], n if n in old[rule] else 16 * tens + ones, f"U06 {rule}/{n}")
    changed = {n for n in domain if answers["A"][n] != answers["B"][n]}
    require(changed == old["A"] ^ old["B"], "decimal contrast")
    groups = {"ordinary": calls, "project": [[w["args"], w["kwargs"]] for w in nodes], "grid": edges}
    overlap = {}
    for name, group in groups.items():
        existing = set(map(canonical, group))
        overlap[name] = [n for n, call in zip(domain, inputs, strict=True) if canonical(call) in existing]
    outside = set(domain).difference(*overlap.values())
    return {
        "both_old": sorted(old["A"] & old["B"]),
        "both_new": sorted(set(domain) - old["A"] - old["B"]),
        "A_only_old": sorted(old["A"] - old["B"]),
        "B_only_old": sorted(old["B"] - old["A"]),
        "different": len(changed), "overlap": overlap,
        "outside": len(outside), "different_outside": len(changed & outside),
        "examples_A_B": {n: [answers[r][n] for r in "AB"] for n in (13, 60)},
    }


def verify(root, archive):
    def pinned(name):
        raw = (root / name).read_bytes()
        require(digest(raw) == PINS[name], f"changed evidence {name}")
        return raw.decode() if name.endswith(".py") else read_json(raw)

    cases = {c["id"]: c for c in pinned("upstream/cases.json")}
    provenance = pinned("upstream/provenance.json")
    holdout = pinned("independent/holdout.json")
    witnesses = pinned("suite_strength/witnesses.json")
    edge_bank = pinned("independent/boundary.json.gz")["results"]
    references = pinned("trees/references.json")
    nodes = pinned("optin/nodes.json")
    baseline = pinned("optin/executions.json.gz")
    # Read literal text only. The oracle above never invokes this template.
    template = pinned("optin/selector.py").split("BODY = '''")[1].split("'''")[0]
    raw = archive.read_bytes()
    data = read_json(raw)
    require(set(data) == {"runner", "python", "trees", "tests"} and data["runner"] == RUNNER
            and data["python"] == "3.11.18", "archive header")
    trees, bank = data["trees"], data["tests"]
    tree_keys, modules, consumed, ref_batches = set(), set(), set(), set()
    rows = {}
    historical = {p: Counter() for p in ("keep", "global", "optin")}
    report = {"archive_sha256": digest(raw), "projects": rows}
    totals = {rule: {k: Counter() for k in ("ordinary", "grid", "project")} for rule in "AB"}

    for uid in PROJECTS:
        case = cases[uid]
        meta = provenance[uid]
        opt = meta["option"]
        entry = case["entry"]
        for source, pin in zip(case["files"], meta["variants"], strict=True):
            require(pin["file_sha256"] == digest(source) and pin["source_index"] == 0, f"{uid} pin")
        known = fixtures(case, opt, holdout[uid], witnesses[uid])
        calls = [call for call, _ in known]
        edges = list(fresh(uid, calls))
        columns = [list(outputs(edge_bank, s, entry, calls + edges, True, uid + " pinned", ref_batches))
                   for s in case["files"]]
        labels = list(zip(*columns, strict=True))
        same(labels[:len(calls)], [y for _, y in known], uid + " frozen labels")
        old, new = references[uid + "-0"]
        selected = old["tests"]
        require(old["status"] == new["status"] == "ok" and selected.keys() == new["tests"].keys(),
                uid + " reference support")
        require(all(t["result"] == "passed" for t in selected.values()), uid + " legacy statuses")
        affected = {name for name, t in new["tests"].items() if t["result"] != "passed"}
        examples = [w for w in nodes if w["uid"] == uid]
        require(affected == {w["node"] for w in examples} and len(examples) == len(affected),
                uid + " changed nodes")
        # Independently check the two pinned installations in both collection orders.
        for policy, ref, mode in (("keep", old, 0), ("global", new, 1), ("optin", old, None)):
            records = [r for r in baseline if r["uid"] == uid and r["policy"] == policy]
            require(sorted(r["order"] for r in records) == [0, 1], uid + " baseline order")
            expected_pairs = {}
            for call, pair in known:
                key = digest(canonical(call, ascii_only=True))
                expected_pairs[key] = [
                    {"added": mode is None and client == 1 and opt["name"] not in call[1],
                     "status": "ok", "output": pair[client if mode is None else mode]}
                    for client in (0, 1)]
            for record in records:
                require(record["status"] == "ok" and record["module"] == ref["module"],
                        uid + " baseline installation")
                same(record["tests"], ref["tests"], uid + " " + policy + " project")
                same(record["pairs"], expected_pairs, uid + " " + policy + " client")
            # Count the first order only after both orders match the labels.
            observed = records[0]
            mismatches = [0, 0]
            for call, pair in known:
                results = observed["pairs"][digest(canonical(call, ascii_only=True))]
                for i in (0, 1):
                    mismatches[i] += canonical(results[i]["output"]) != canonical(pair[i])
            historical[policy].update(
                legacy_errors=mismatches[0], migrating_errors=mismatches[1],
                project_failures=sum(t["result"] != "passed" for t in observed["tests"].values()))

        sources = {r: source_text(case, opt, r, template) for r in "AB"}
        require((sources["A"] != sources["B"]) == (uid == "U06"), uid + " file sharing")
        if uid == "U06":
            report["two_digit"] = two_digits(bank, sources, entry, calls, edges, examples, consumed)
            report["U06_grid_differences"] = [
                call for call, pair in zip(edges, labels[len(calls):], strict=True)
                if opt["name"] not in call[1] and canonical(pair[0]) != canonical(pair[1])
                and prefers_old(uid, "A", call) != prefers_old(uid, "B", call)]
        for rule in ("AB" if uid == "U06" else "A"):
            source = sources[rule]
            label = uid + (rule if uid == "U06" else "")
            key = digest(canonical([uid, 0, source]))
            require(key in trees and key not in tree_keys, label + " project receipt")
            tree_keys.add(key)
            tree = trees[key]
            require(set(tree) == {"status", "module", "tests"} and tree["status"] == "ok",
                    label + " collection")
            require(re.fullmatch("[0-9a-f]{64}", tree["module"]) and tree["module"] not in modules
                    and tree["module"] not in (old["module"], new["module"]), label + " module label")
            modules.add(tree["module"])
            same(tree["tests"], selected, label + " exact node IDs, results and exposure flags")
            for w in examples:
                require(prefers_old(uid, rule, [w["args"], w["kwargs"]], witness=True),
                        label + " unrecognized project witness " + w["node"])
            row = {
                "project": Counter(passed=len(selected), exposed=sum(t["called"] for t in selected.values()),
                                   global_failures=len(affected)),
                "ordinary": check_answers(uid, opt, rule, calls, labels[:len(calls)],
                                          outputs(bank, source, entry, calls, False, label, consumed), "ordinary"),
                "grid": check_answers(uid, opt, rule, edges, labels[len(calls):],
                                      outputs(bank, source, entry, edges, True, label, consumed), "grid"),
            }
            rows[label] = row
            for policy in (rule if uid == "U06" else "AB"):
                for group in row:
                    totals[policy][group].update(row[group])

    require(tree_keys == trees.keys() and consumed == bank.keys(), "unaccounted receipts")
    require(len(tree_keys) == 9 and len(nodes) == 15, "file or project witness count")
    for rule, counts in totals.items():
        require(counts["ordinary"]["calls"] == 561 and counts["ordinary"]["migrating_errors"] == 0
                and counts["project"]["passed"] == 562, f"counterexample criterion {rule}")
    report["policies"] = totals
    report["historical"] = historical
    report["distinct"] = {
        "trees": len(trees), "control_receipts": len(consumed), "reference_batches": len(ref_batches),
        "ordinary_calls": sum(r["ordinary"]["calls"] for r in rows.values()),
        "grid_calls": sum(r["grid"]["calls"] for r in rows.values()),
        "decimal_calls": 180, "project_tests": sum(r["project"]["passed"] for r in rows.values()),
        "exposed": sum(r["project"]["exposed"] for r in rows.values()),
    }
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("paper/astra_next"))
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--sealed", action="store_true")
    args = parser.parse_args()
    result = verify(args.root, args.archive or args.root / "optin/controls.json.gz")
    if args.sealed:
        same(result,read_json((args.root / "optin_audit/controls.json").read_bytes()),"independent totals")
        print(result["distinct"])
    else:
        print(json.dumps(result,indent=2,sort_keys=True))
