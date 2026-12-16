"""Independent static recount from pinned source archives.

No release code is imported, installed, compiled to bytecode or run. All syntax
comparisons operate on parsed trees. Archive entries are never written to disk.
"""
import argparse
import ast
import datetime as dt
import gzip
import hashlib
import io
import json
import math
import re
import sys
import tarfile
import tokenize
import warnings
from collections import Counter, defaultdict
from contextlib import contextmanager
from pathlib import Path

STUDY = Path(__file__).resolve().parent
CUTOFFS = (2020, 2023, 2026)
LIMIT = 4 * 1024**2
PROPOSER = "50eaaa80aaf2f8a506455c1373398018ad991ad3c835e606475c5f4c4142a50e"
EXCLUDED_DIRS = frozenset("""
    test tests testing testing_tools testdata test_data fixtures example examples
    demo demos doc docs documentation build dist vendor vendored _vendor
    thirdparty third_party bench benchmark benchmarks scripts tools contrib
    generated _generated
""".split())
DIRECTIONS = ("forward", "reverse")
SCORES = ("any", "defaults", "executable", "full")


def normalized(raw):
    if raw.startswith("/"):
        return
    names = [x for x in raw.split("/") if x and x != "."]
    if ".." in names:
        return
    names = names[1:]
    if names[:1] in (["src"], ["lib"]):
        names = names[1:]
    if not names:
        return
    for directory in names[:-1]:
        if (directory.lower() in EXCLUDED_DIRS or directory.startswith(".")
                or directory.endswith((".egg-info", ".dist-info"))):
            return
    file = names[-1]
    if (not file.endswith(".py") or file in {"setup.py", "conftest.py", "test.py", "tests.py"}
            or file.startswith((".", "test_")) or file.endswith("_test.py")):
        return
    return "/".join(names)


def digest(file):
    with file.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def project_name(name):
    return re.sub(r"[-_.]+", "-", name.lower())


def frame():
    group = {}
    for row in (STUDY / "frame.tsv").read_text().splitlines():
        label, packages = row.split("\t")
        assert len(packages.split()) == 24
        for pkg in map(project_name, packages.split()):
            assert pkg not in group
            group[pkg] = label
    assert len(group) == 96 and len(set(group.values())) == 4
    with gzip.open(STUDY / "selection.json.gz", "rt") as f:
        selected = json.load(f)
    assert set(selected) == set(group)
    for pkg, seq in selected.items():
        assert len(seq) == len(CUTOFFS)
        for cutoff, entry in zip(CUTOFFS, seq):
            if entry is None:
                continue
            filename = entry["name"]
            assert filename.endswith(".tar.gz")
            name, sep, version = filename[:-7].rpartition("-")
            assert sep and project_name(name) == project_name(pkg)
            assert re.fullmatch(r"[0-9]+(?:\.[0-9]+)*", version)
            assert re.fullmatch("[0-9a-f]{64}", entry["sha256"])
            assert entry["size"] > 0
            assert dt.datetime.fromisoformat(entry["utc"]) < dt.datetime(cutoff, 1, 1, tzinfo=dt.timezone.utc)
    return group, selected


def modules(archive, wanted=None):
    total = 0
    with tarfile.open(archive, "r|gz") as tf:
        for member in tf:
            if not member.isfile():
                continue
            path = normalized(member.name)
            if path is None or (wanted is not None and path not in wanted):
                continue
            total += member.size
            if member.size >= 32 * 1024**2 or total >= 192 * 1024**2:
                raise ValueError("Source exceeds the scanner's parse budget")
            with tf.extractfile(member) as stream:
                yield path, stream.read()


def scalar(expr):
    """Tag values explicitly to separate Python's numerically equal types."""
    sign = 1
    unary = isinstance(expr, ast.UnaryOp)
    if unary:
        if type(expr.op) not in (ast.UAdd, ast.USub):
            return None
        sign = -1 if type(expr.op) is ast.USub else 1
        expr = expr.operand
    if type(expr) is not ast.Constant:
        return None
    value = expr.value
    cls = type(value)
    if cls is float and not math.isfinite(value):
        return None
    if cls in (int, float):
        value *= sign
    elif unary or cls not in (str, bytes, bool, type(None)):
        return None
    return cls.__name__, value


def record(fn):
    args = fn.args
    signature = []
    simple = {}
    def add(kind, arg, value=None):
        if arg is None:
            return
        signature.append((kind, arg.arg, value is not None))
        literal = scalar(value)
        if literal is not None:
            simple[len(signature) - 1] = literal

    npos = len(args.posonlyargs) + len(args.args)
    values = iter([None] * (npos - len(args.defaults)) + args.defaults)
    for arg in args.posonlyargs:
        add("/", arg, next(values))
    for arg in args.args:
        add("pos", arg, next(values))
    add("*args", args.vararg)
    for arg, value in zip(args.kwonlyargs, args.kw_defaults, strict=True):
        add("kw", arg, value)
    add("**kwargs", args.kwarg)
    return signature, simple


def public(module):
    for stmt in module.body:
        if type(stmt) is ast.FunctionDef and stmt.name[0] != "_":
            yield stmt


def inventory(archive):
    seen = Counter()
    rows, rejected, overloads = {}, {}, {}
    parse_failures = (SyntaxError, ValueError, TypeError, UnicodeError, LookupError,
                      RecursionError, OverflowError)
    for path, source in modules(archive):
        seen[path] += 1
        if seen[path] > 1:
            rows.pop(path, None)
            rejected.pop(path, None)
            overloads.pop(path, None)
            continue
        try:
            tree = ast.parse(source)
        except parse_failures as exc:
            rejected[path] = type(exc).__name__
            continue
        counts = Counter(fn.name for fn in public(tree))
        duplicates = {name: count for name, count in counts.items() if count > 1}
        if duplicates:
            overloads[path] = duplicates
        rows[path] = {fn.name: record(fn) for fn in public(tree) if counts[fn.name] == 1}
        del tree
    collisions = {k: v for k, v in seen.items() if v > 1}
    assert len(rows) + len(rejected) + len(collisions) == len(seen)
    return rows, {
        "files": seen.total(), "parsed": len(rows), "unreadable": len(rejected),
        "duplicate_paths": len(collisions), "duplicate_files": sum(collisions.values()),
        "unique_public_functions": sum(map(len, rows.values())),
        "duplicate_names": sum(map(len, overloads.values())),
        "duplicate_definitions": sum(sum(x.values()) for x in overloads.values()),
        "defects": {"duplicate_paths": collisions, "unreadable": rejected,
                    "duplicate_function_names": overloads}
    }


def tree_key(obj, drop=None):
    """Structural identity including Constant.kind, float signs and scalar types."""
    if isinstance(obj, list):
        return tuple(tree_key(element, drop) for element in obj)
    if isinstance(obj, ast.AST):
        fields = []
        for field, value in ast.iter_fields(obj):
            if drop and isinstance(obj, ast.arg) and field == "annotation":
                value = None
            if drop and isinstance(obj, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if field == "returns":
                    value = None
                if field == "body" and ast.get_docstring(obj, clean=False) is not None:
                    value = value[1:]
            fields.append((field, tree_key(value, drop)))
        return type(obj), tuple(fields)
    return type(obj), repr(obj)


def keys(fn):
    return (tree_key([fn.args.defaults, fn.args.kw_defaults]),
            tree_key(fn, drop=True), tree_key(fn))


def reason(fn):
    a = fn.args
    return [label for label, blocked in (
        ("decorated", fn.decorator_list), ("positional_only", a.posonlyargs),
        ("keyword_only", a.kwonlyargs), ("vararg", a.vararg), ("kwarg", a.kwarg)
    ) if blocked]


def candidates(fn):
    args = fn.args
    for index, default in enumerate(args.defaults, start=len(args.args)-len(args.defaults)):
        if not isinstance(default, ast.Constant):
            continue
        value = default.value
        if type(value) is bool:
            new = not value
        elif type(value) is int and value in {10, 16}:
            new = {16: 10, 10: 16}[value]
        else:
            continue
        yield index, args.args[index].arg, default, new


class UnsupportedCall(Exception):
    pass


def recursive(fn):
    return [node for node in ast.walk(fn) if type(node) is ast.Call
            and type(node.func) is ast.Name and node.func.id == fn.name]


def omission_plan(calls, index, name, segments):
    bindings = []
    for call in calls:
        if (any(type(x) is ast.Starred for x in call.args)
                or any(k.arg is None for k in call.keywords)):
            raise UnsupportedCall("unknown_recursive_bindings")
        if len(call.args) > index or any(k.arg == name for k in call.keywords):
            continue
        # A bare generator expression shares its closing delimiter with
        # the call. Appending a keyword would be a syntax error.
        if (call.args and type(call.args[-1]) is ast.GeneratorExp
                and (call.args[-1].end_lineno, call.args[-1].end_col_offset)
                == (call.end_lineno, call.end_col_offset)):
            raise UnsupportedCall("unparenthesized_generator")
        text = segments[call]
        if not text or not text.endswith(")"):
            raise UnsupportedCall("call_delimiter_missing")
        # A trailing comment can hide an existing comma or the open
        # parenthesis from the text proposer's comma check.
        if not text[:-1].rstrip().endswith(("(", ",")):
            try:
                tokens = tokenize.generate_tokens(io.StringIO(text).readline)
                significant = [tok for tok in tokens if tok.type not in
                    (tokenize.COMMENT, tokenize.NEWLINE, tokenize.NL,
                     tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER)]
                if len(significant) > 1 and significant[-2].string in ("(", ","):
                    raise UnsupportedCall("trailing_comment")
            except (tokenize.TokenError, IndentationError):
                raise UnsupportedCall("call_segment")
        bindings.append(call)
    return bindings


@contextmanager
def edited(node, new, name, calls):
    old = node.value
    node.value = new
    for call in calls:
        call.keywords.append(ast.keyword(arg=name, value=ast.Constant(value=old)))
    try:
        yield
    finally:
        for call in calls:
            call.keywords.pop()
        node.value = old


def score(src, dst):
    fn, segments = src
    target, _ = dst
    result = {key: False for key in SCORES}
    result.update({"blocked": reason(fn), "error": None, "proposals": []})
    if result["blocked"]:
        return result
    choices = list(candidates(fn))
    if not choices:
        result["blocked"] = ["no_flippable_default"]
        return result
    try:
        target_defaults, target_light, target_full = keys(target)
        calls = recursive(fn)
        proposals = []
        for index, name, node, new in choices:
            plan = omission_plan(calls, index, name, segments)
            with edited(node, new, name, plan):
                defaults = tree_key([fn.args.defaults, fn.args.kw_defaults]) == target_defaults
                light = defaults and tree_key(fn, drop=True) == target_light
                full = light and tree_key(fn) == target_full
            proposals.append({"parameter": name, "bindings": len(plan),
                              "defaults": defaults, "executable": light, "full": full})
    except (UnsupportedCall, RecursionError) as exc:
        result["error"] = str(exc) if isinstance(exc, UnsupportedCall) else type(exc).__name__
        return result
    result["proposals"] = proposals
    result["any"] = True
    for level in SCORES[1:]:
        result[level] = any(p[level] for p in proposals)
    return result


def locate(archive, wanted):
    found = {}
    for path, raw in modules(archive, wanted):
        module = ast.parse(raw)
        for fn in public(module):
            if fn.name not in wanted[path]:
                continue
            segments = {}
            if not reason(fn) and list(candidates(fn)):
                calls = recursive(fn)
                if calls:
                    with io.BytesIO(raw) as buf:
                        codec, _ = tokenize.detect_encoding(buf.readline)
                    source = raw.decode(codec).replace("\r\n", "\n").replace("\r", "\n")
                    for call in calls:
                        segments[call] = ast.get_source_segment(source, call)
            found[path, fn.name] = fn, segments
        del module
    assert len(found) == sum(map(len, wanted.values()))
    return found


def line(stream, obj):
    stream.write(json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n")


def compare(package, interval, left, right, before, after, aligned, changed):
    shared = sorted(before.keys() & after.keys())
    totals = Counter(modules=len(shared), same_name=0, aligned=0, aligned_simple_pair=0,
                     changed=0, boolean=0, changed_parameters=0, boolean_parameters=0)
    pending, wanted = {}, defaultdict(set)
    for path in shared:
        for name in sorted(before[path].keys() & after[path].keys()):
            totals["same_name"] += 1
            s0, v0 = before[path][name]
            s1, v1 = after[path][name]
            if s0 != s1:
                continue
            totals["aligned"] += 1
            scalar_pairs = sorted(v0.keys() & v1.keys())
            totals["aligned_simple_pair"] += bool(scalar_pairs)
            differences = [{"parameter": s0[k][1], "kind": s0[k][0],
                            "from_type": v0[k][0], "to_type": v1[k][0]}
                           for k in scalar_pairs if v0[k] != v1[k]]
            unit = dict(package=package, interval=interval, path=path, function=name)
            line(aligned, dict(unit, scalar_pairs=len(scalar_pairs), changed=bool(differences)))
            if not differences:
                continue
            flipped = sum(d["from_type"] == d["to_type"] == "bool" for d in differences)
            totals.update(changed=1, boolean=int(bool(flipped)),
                          changed_parameters=len(differences), boolean_parameters=flipped)
            wanted[path].add(name)
            pending[path, name] = dict(unit, differences=differences, boolean=bool(flipped))
    if pending:
        old, new = locate(left, wanted), locate(right, wanted)
        for key, entry in pending.items():
            entry["forward"] = score(old[key], new[key])
            entry["reverse"] = score(new[key], old[key])
            for direction in DIRECTIONS:
                result = entry[direction]
                for field in SCORES:
                    totals[f"{direction}_{field}"] += int(result[field])
                    totals[f"boolean_{direction}_{field}"] += int(entry["boolean"] and result[field])
                totals[direction + "_errors"] += int(result["error"] is not None)
                totals[direction + "_proposals"] += len(result["proposals"])
                totals[direction + "_preserved"] += sum(x["bindings"] for x in result["proposals"])
                for why in result["blocked"]:
                    totals[direction + "_blocked_" + why] += 1
                if result["error"]:
                    totals[direction + "_error_" + result["error"]] += 1
            line(changed, entry)
    return totals


def summarize(by_package):
    fields = sorted(set().union(*(x.keys() for x in by_package.values())))
    out = {}
    for field in fields:
        contributors = {p: value[field] for p, value in by_package.items() if value[field]}
        high = max(contributors.values(), default=0)
        out[field] = {"total": sum(contributors.values()), "packages": len(contributors),
                      "peak": high, "peak_packages": sorted(p for p in contributors if contributors[p] == high)}
    return out


def inventory_counts(archives, hashes):
    counts = Counter()
    for sha in hashes:
        for key, value in archives[sha].get("inventory", {}).items():
            if key != "defects":
                counts[key] += value
    return counts


def verify(output, report):
    """Read the primary receipts only after writing the independent results."""
    with gzip.open(STUDY / "receipts.json.gz", "rt") as source:
        saved = json.load(source)
    discrepancies = []

    def check(where, observed, expected):
        if observed != expected:
            discrepancies.append([where, observed, expected])

    check("rule", report["sha256"]["rule.py"], saved["rule"])
    check("pins", report["sha256"]["selection.json.gz"], saved["pin"])
    fields = {"files": "files", "parsed": "parsed", "unreadable": "unreadable",
              "duplicate_path": "duplicate_paths", "repeated_name": "duplicate_names",
              "functions": "unique_public_functions"}
    for package, data in saved["packages"].items():
        for sha, expected in data["archives"].items():
            measured = report["archives"][sha].get("inventory", {})
            for field, key in fields.items():
                check((package, sha, field), measured.get(key), expected.get(field, 0))

    changed = {}
    with (output / "changed.jsonl").open() as source:
        for line in source:
            row = json.loads(line)
            key = tuple(row[k] for k in ("package", "interval", "path", "function"))
            assert key not in changed
            changed[key] = row
    checked = 0
    for event in report["intervals"]:
        pkg, interval = event["package"], event["interval"]
        i = CUTOFFS.index(int(interval.split("-")[0]))
        window = saved["packages"][pkg]["windows"][i]
        state = window["state"]
        expected = {"same": "identical", "include": "compared"}.get(
            state, "absent" if "absent" in state else "large")
        check((pkg, interval, "state"), event["status"], expected)
        if event["status"] != "compared" or state != "include":
            continue
        for field, key in (("common", "same_name"), ("aligned", "aligned"),
                           ("comparable", "aligned_simple_pair"), ("changes", "changed")):
            check((pkg, interval, field), event["counts"][key], window["counts"][field])
        for entry in window["changes"]:
            key = (pkg, interval, entry["path"], entry["name"])
            row = changed.pop(key, None)
            if row is None:
                discrepancies.append([key, "missing from recount"])
                continue
            checked += 1
            check((*key, "changes"),
                  {d["parameter"]: [d["from_type"], d["to_type"]] for d in row["differences"]},
                  {k: [a[0], b[0]] for k, (a, b) in entry["changed"].items()})
            for d, direction in enumerate(DIRECTIONS):
                version = entry["versions"][d]
                goal = entry["versions"][1-d]["target"]
                check((*key, direction, "error"), bool(row[direction]["error"]), "error" in version)
                expected = []
                for offer in version["offers"]:
                    matches = [a == b for a, b in zip(offer["target"], goal, strict=True)]
                    expected.append(dict(parameter=offer["option"], bindings=offer["recursion"],
                                         **dict(zip(SCORES[1:], matches, strict=True))))
                check((*key, direction, "proposals"), row[direction]["proposals"], expected)
                for field in SCORES:
                    value = bool(expected) if field == "any" else any(x[field] for x in expected)
                    check((*key, direction, field), row[direction][field], value)
    discrepancies.extend([key, "extra in recount"] for key in changed)
    if discrepancies:
        raise SystemExit(json.dumps(discrepancies, indent=2))
    print(f"Verified inventories, interval counts and {checked} changes in both directions.")


def verify_aligned(cache, output):
    """Rebuild the primary index omitted from receipts, after the independent pass."""
    from .archive import load, pinned_bytes, status
    from .scan import interval, inventory as primary_inventory

    aligned = defaultdict(dict)
    with (output / "aligned.jsonl").open() as source:
        for line in source:
            row = json.loads(line)
            group = aligned[row["package"], row["interval"]]
            key = row["path"], row["function"]
            assert key not in group
            group[key] = (row["scalar_pairs"], row["changed"])
    checked = 0
    for package, sequence in load().items():
        primary = {}
        for item in sequence:
            if status(item) != "available" or item["sha256"] in primary:
                continue
            functions, _ = primary_inventory(pinned_bytes(item, cache))
            primary[item["sha256"]] = {k: (fn.shape, fn.options) for k, fn in functions.items()}
            del functions
        for i, (left, right) in enumerate(zip(sequence, sequence[1:])):
            if interval(left, right) != "include":
                continue
            label = package, f"{CUTOFFS[i]}-{CUTOFFS[i+1]}"
            group = aligned.pop(label, {})
            before, after = primary[left["sha256"]], primary[right["sha256"]]
            for key in before.keys() & after.keys():
                old_shape, old = before[key]
                new_shape, new = after[key]
                if old_shape == new_shape:
                    both = [k for k in old if old[k] is not None and new[k] is not None]
                    expected = len(both), any(old[k] != new[k] for k in both)
                    assert group.pop(key, None) == expected, (label, key)
                    checked += 1
            assert not group, (label, list(group))
    assert not aligned, list(aligned)
    print(f"Verified {checked} aligned identities, scalar pair counts and change indicators.")


def run():
    if sys.implementation.name != "cpython" or sys.version_info[:2] != (3, 11) or not __debug__:
        raise SystemExit("Requires CPython 3.11 without optimization")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="directory of pinned SHA-256.tar.gz files")
    parser.add_argument("output", type=Path, help="new or empty directory for the three derived files")
    parser.add_argument("--check", action="store_true", help="after recounting, check against saved receipts")
    parser.add_argument("--check-aligned", action="store_true",
                        help="also rebuild the primary aligned index after the recount (use -m)")
    args = parser.parse_args()
    if args.check_aligned and not __package__:
        parser.error("--check-aligned requires -m paper.astra_next.release_defaults.recount")
    groups, selections = frame()
    inputs = {p.name: digest(p) for p in [STUDY / name for name in
              ("DESIGN.md", "frame.tsv", "selection.json.gz", "paths.py")]
              + [STUDY.parent / "mechanical" / "rule.py", Path(__file__)]}
    assert inputs["rule.py"] == PROPOSER
    if not args.cache.is_dir():
        parser.error("source archive directory does not exist")
    args.output.mkdir(parents=True, exist_ok=True)
    if any(args.output.iterdir()):
        parser.error("choose an empty output directory")

    def archive(sha):
        return args.cache / (sha + ".tar.gz")

    by_package = defaultdict(Counter)
    intervals, snapshots, files = [], [], {}
    seen_pairs = set()
    outnames = ["changed.jsonl", "aligned.jsonl", "summary.json"]
    tempfiles = [args.output / (n + ".partial") for n in outnames]
    with tempfiles[0].open("w") as changed, tempfiles[1].open("w") as aligned:
        for package, entries in selections.items():
            inventory_by_sha = {}
            sequence = []
            for year, meta in zip(CUTOFFS, entries):
                row = {"package": package, "cutoff": year, "status": "absent",
                       "sha256": meta and meta["sha256"]}
                if meta is not None:
                    sha = meta["sha256"]
                    path = archive(sha)
                    if meta["size"] > LIMIT:
                        row["status"] = "large"
                    else:
                        if sha not in files:
                            files[sha] = {"size": meta["size"], "status": "missing"}
                            if path.is_file():
                                if path.stat().st_size != meta["size"]:
                                    files[sha]["status"] = "bad_size"
                                elif digest(path) != sha:
                                    files[sha]["status"] = "bad_sha256"
                                else:
                                    files[sha]["status"] = "verified"
                        assert files[sha]["size"] == meta["size"]
                        row["status"] = files[sha]["status"]
                        if row["status"] == "verified" and sha not in inventory_by_sha:
                            inventory_by_sha[sha], files[sha]["inventory"] = inventory(path)
                snapshots.append(row)
                sequence.append(row)
            for current, following in zip(sequence, sequence[1:]):
                label = f'{current["cutoff"]}-{following["cutoff"]}'
                pair = current["sha256"], following["sha256"]
                states = [current["status"], following["status"]]
                event = dict(package=package, group=groups[package], interval=label,
                             hashes=pair, snapshots=states)
                if "absent" in states:
                    event["status"] = "absent"
                elif "large" in states:
                    event["status"] = "large"
                elif pair[0] == pair[1]:
                    event["status"] = "identical"
                elif pair in seen_pairs:
                    event["status"] = "duplicate"
                else:
                    seen_pairs.add(pair)
                    if states != ["verified", "verified"]:
                        event["status"] = "pending"
                    else:
                        event["status"] = "compared"
                        counts = compare(package, label, archive(pair[0]), archive(pair[1]),
                                         inventory_by_sha[pair[0]], inventory_by_sha[pair[1]],
                                         aligned, changed)
                        event["counts"] = counts
                        by_package[package].update(counts)
                intervals.append(event)
    metrics = summarize(by_package)

    def statuses(seq):
        return Counter(item["status"] for item in seq)

    archive_counts = statuses(files.values())
    used = [sha for row in intervals if row["status"] == "compared" for sha in row["hashes"]]
    needed = {sha for pair in seen_pairs for sha in pair}
    complete = not any(row["status"] == "pending" for row in intervals)
    for label in ("aligned", "changed", "boolean", "changed_parameters", "boolean_parameters"):
        assert sum(row.get("counts", {}).get(label, 0) for row in intervals) == metrics.get(label, {}).get("total", 0)
    header = {"complete": complete, "packages": len(selections), "packages_compared": len(by_package),
              "snapshots": statuses(snapshots), "archives": archive_counts, "intervals": statuses(intervals),
              "all_archives_verified": archive_counts["verified"] == len(files),
              "needed_for_comparisons": statuses(files[sha] for sha in needed),
              "unique_archive_inventory": inventory_counts(files, files),
              "compared_unique_archive_inventory": inventory_counts(files, set(used)),
              "compared_interval_endpoint_inventory": inventory_counts(files, used),
              "counts": {k: v["total"] for k, v in metrics.items()}}
    report = dict(summary=header, sha256=inputs, metrics=metrics,
                  by_package=by_package, intervals=intervals, snapshots=snapshots, archives=files)
    tempfiles[2].write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    for tmp, final in zip(tempfiles, outnames, strict=True):
        tmp.replace(args.output / final)
    print(json.dumps(header, sort_keys=True, indent=2))
    if args.check or args.check_aligned:
        verify(args.output, report)
    if not header["all_archives_verified"]:
        raise SystemExit(2)
    if args.check_aligned:
        verify_aligned(args.cache, args.output)


if __name__ == "__main__":
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        warnings.simplefilter("ignore", DeprecationWarning)
        run()
