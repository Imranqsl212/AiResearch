"""Static census of default-change menus. Never import or run an upstream file."""
import argparse
import ast
from collections import Counter
from fractions import Fraction
import gzip
from hashlib import sha256
import io
import json
from pathlib import Path, PurePosixPath
import sys
import tarfile
import tokenize
import warnings

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SCOPE = "88986a7289c693d351cd591ece201cf9c7b5faddcc9ad59d20d48b71df3b94ed"
RULE = "50eaaa80aaf2f8a506455c1373398018ad991ad3c835e606475c5f4c4142a50e"
ROOTS = {
    "U01": "pydantic/", "U02": "src/click/", "U03": "inflection/",
    "U04": "more_itertools/", "U05": "markdown/", "U06": "src/jinja2/",
    "U07": "src/textblob/", "U08": "colour.py", "U09": "slugify/", "U10": "boltons/",
}
POPULATIONS = ("public", "all_top_level", "public_boolean")
SHAPES = ("async", "decorated", "positional_only", "keyword_only", "varargs", "kwargs")
PROBLEMS = ("unknown_binding", "delimiter", "syntax")
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
EVIDENCE = HERE / "structure.json.gz"
REPORT = HERE / "summary.json"
PINS = HERE / "bindings.json"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return sha256(raw.encode() if isinstance(raw, str) else raw).hexdigest()


def compact(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def pretty(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def metadata():
    check(sha((HERE / "SCOPE.md").read_bytes()) == SCOPE, "scope changed")
    check(sha((ROOT / "mechanical/rule.py").read_bytes()) == RULE, "mechanical rule changed")
    cases = json.loads((ROOT / "upstream/cases.json").read_bytes())
    names = {c["id"]: c["entry"] for c in cases}
    sources = json.loads((ROOT / "upstream/provenance.json").read_bytes())
    trees = json.loads((ROOT / "trees/tree_index.json").read_bytes())
    check(set(ROOTS) == set(names) == set(sources), "project coverage")
    registry = {}
    for uid, task in sorted(sources.items()):
        check(len(task["sources"]) == (2 if uid in ("U01", "U02") else 1), "release count")
        for index, info in enumerate(task["sources"]):
            key = f"{uid}-{index}"
            tree = trees[key]
            check(tree["repo"] == task["repository"] and tree["commit"] == info["revision"]
                  and all(tree[k] == info[k] for k in ("path", "module_sha256", "license_sha256")),
                  "pinned release mismatch")
            registry[key] = dict(uid=uid, repo=task["repository"], name=names[uid], source=info, tree=tree)
    check(set(registry) == set(trees), "tree coverage")
    return registry


def inside(uid, name):
    root = ROOTS[uid]
    return name.endswith(".py") and (name.startswith(root) if root.endswith("/") else name == root)


def public_module(path):
    parts = PurePosixPath(path).parts
    return (all(not p.startswith("_") for p in parts[:-1]) and
            (parts[-1] == "__init__.py" or not parts[-1].startswith("_")))


def syntax(source):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        warnings.simplefilter("ignore", DeprecationWarning)
        return ast.parse(source, feature_version=(3, 11))


def shape(node):
    args = node.args
    flags = (isinstance(node, ast.AsyncFunctionDef), node.decorator_list,
             args.posonlyargs, args.kwonlyargs, args.vararg, args.kwarg)
    return next((s for s, flag in zip(SHAPES, flags, strict=True) if flag), "supported")


def overload(node):
    for expr in node.decorator_list:
        if isinstance(expr, ast.Call):
            expr = expr.func
        if (isinstance(expr, ast.Name) and expr.id == "overload" or
                isinstance(expr, ast.Attribute) and expr.attr == "overload"):
            return True
    return False


def flip(expr):
    if isinstance(expr, ast.Constant):
        if type(expr.value) is bool:
            return not expr.value
        if type(expr.value) is int and expr.value in (10, 16):
            return 26 - expr.value
    return None


def menu(raw, preserve):
    """Return error category and count of inserted bindings. No evaluation."""
    target = syntax(raw).body[0]
    check(shape(target) == "supported", "structural gate required")
    offsets = [0]
    for line in raw.splitlines(keepends=True):
        offsets.append(offsets[-1] + len(line))
    calls = [n for n in ast.walk(target) if isinstance(n, ast.Call)
             and isinstance(n.func, ast.Name) and n.func.id == target.name] if preserve else []
    required = len(target.args.args) - len(target.args.defaults)
    inserts = 0
    for i, expr in enumerate(target.args.defaults, start=required):
        value = flip(expr)
        if value is None:
            continue
        left = offsets[expr.lineno - 1] + expr.col_offset
        right = offsets[expr.end_lineno - 1] + expr.end_col_offset
        edits = [(left, right, repr(value).encode())]
        name = target.args.args[i].arg
        for call in calls:
            if any(isinstance(a, ast.Starred) for a in call.args) or any(k.arg is None for k in call.keywords):
                return "unknown_binding", 0
            if len(call.args) > i or any(k.arg == name for k in call.keywords):
                continue
            pos = offsets[call.end_lineno - 1] + call.end_col_offset - 1
            if raw[pos:pos + 1] != b")":
                return "delimiter", 0
            sep = b"" if raw[:pos].rstrip().endswith((b"(", b",")) else b", "
            edits.append((pos, pos, sep + name.encode() + b"=" + repr(expr.value).encode()))
        revised = raw
        for a, b, token in sorted(edits, reverse=True):
            revised = revised[:a] + token + revised[b:]
        try:
            syntax(revised)
        except SyntaxError:
            return "syntax", 0
        inserts += len(edits) - 1
    return None, inserts


def module_record(name, raw):
    encoding = tokenize.detect_encoding(io.BytesIO(raw).readline)[0]
    text = io.TextIOWrapper(io.BytesIO(raw), encoding=encoding, newline=None).read()
    tree = syntax(text)
    lines = text.encode().splitlines(keepends=True)
    direct = []
    for node in tree.body:
        if not isinstance(node, FUNCTIONS):
            continue
        args = node.args
        possible = [flip(x) for x in args.defaults + args.kw_defaults]
        bools = sum(type(v) is bool for v in possible)
        ints = sum(type(v) is int for v in possible)
        body = b"".join(lines[node.lineno - 1:node.end_lineno])
        form = shape(node)
        failure = plain_error = None
        changes = 0
        if form == "supported" and bools + ints:
            plain_error, _ = menu(body, False)
            failure, changes = menu(body, True)
        direct.append(dict(line=node.lineno, end=node.end_lineno, name_sha256=sha(node.name),
                           private=node.name.startswith("_"), overload=overload(node), shape=form,
                           required=len(args.posonlyargs) + len(args.args) - len(args.defaults),
                           booleans=bools, integers=ints, literal_error=plain_error,
                           preserve_error=failure, recursive_bindings=changes))
    outside = sum(isinstance(n, FUNCTIONS) for n in ast.walk(tree)) - len(direct)
    return dict(path=name, sha256=sha(raw), other_function_nodes=outside, definitions=direct)


def tree_digest(files):
    return sha("".join(f"{files[p]}  {p}\n" for p in sorted(files)))


def archive(cache, pin):
    """Authenticate all regular-file bytes before parsing the selected Python sources."""
    uid, src, tree = pin["uid"], pin["source"], pin["tree"]
    rev = src["revision"]
    hashes, bodies = {}, {}
    size = 0
    with tarfile.open(cache / (rev + ".tar.gz"), mode="r:gz") as stream:
        for item in stream:
            if not item.isfile():
                continue
            path = PurePosixPath(item.name)
            check(not path.is_absolute() and ".." not in path.parts and len(path.parts) >= 2 and
                  path.parts[0].endswith("-" + rev), "archive member")
            p = "/".join(path.parts[1:])
            size += item.size
            check(p not in hashes and 0 <= item.size <= 32 * 1024**2 and size <= 256 * 1024**2,
                  "duplicate path or archive size")
            raw = stream.extractfile(item).read()
            hashes[p] = sha(raw)
            if inside(uid, p):
                bodies[p] = raw
    check(len(hashes) == tree["all_files"] and tree_digest(hashes) == tree["tree_sha256"],
          "archive changed")
    check(hashes[src["path"]] == src["module_sha256"] and hashes[src["license_path"]] == src["license_sha256"],
          "wrong module or license")
    a, b = src["lines"]
    check(sha(b"".join(bodies[src["path"]].splitlines(keepends=True)[a - 1:b])) == src["function_sha256"],
          "held-out function changed")
    check(sum(k.endswith(".py") for k in hashes) == tree["python_files"], "archive Python count")
    return [module_record(p, bodies[p]) for p in sorted(bodies)]


def partition(pin, modules):
    """Audit the structural records and form the disjoint exclusion counts."""
    uid, src = pin["uid"], pin["source"]
    check([m["path"] for m in modules] == sorted(set(m["path"] for m in modules)), "module order")
    paths = {m["path"]: m["sha256"] for m in modules}
    check(paths.get(src["path"]) == src["module_sha256"], "task module missing")
    public, broad = [], []
    excluded = dict(held_task=0, held_other=0, private_module=0, private_name=0, overload=0)
    for module in modules:
        name = module["path"]
        check(inside(uid, name) and module["other_function_nodes"] >= 0, "package membership")
        previous = 0
        for d in module["definitions"]:
            check(previous < d["line"] <= d["end"], "overlapping definitions")
            previous = d["end"]
            check(d["shape"] in SHAPES + ("supported",) and all(type(d[k]) is int and d[k] >= 0
                  for k in ("booleans", "integers", "required", "recursive_bindings")), "function metadata")
            check(type(d["private"]) is bool and type(d["overload"]) is bool, "visibility flags")
            check(not d["overload"] or d["shape"] in ("decorated", "async"), "overload flag")
            eligible = d["shape"] == "supported" and d["booleans"] + d["integers"] > 0
            for key in ("preserve_error", "literal_error"):
                check(d[key] is None or (eligible and d[key] in PROBLEMS), "invalid rejection")
            check(not d["recursive_bindings"] or (eligible and not d["preserve_error"]), "invalid insertions")
            if d["name_sha256"] == sha(pin["name"]):
                task = name == src["path"] and [d["line"], d["end"]] == src["lines"]
                excluded["held_task" if task else "held_other"] += 1
                continue
            broad.append(d)
            if not public_module(name):
                excluded["private_module"] += 1
            elif d["private"]:
                excluded["private_name"] += 1
            elif d["overload"]:
                excluded["overload"] += 1
            else:
                public.append(d)
    check(excluded["held_task"] == 1, "missing task definition")
    positions = sum(len(m["definitions"]) for m in modules)
    check(positions == len(public) + sum(excluded.values()), "definition partition")
    coverage = dict(package_files=len(modules), outside_python_files=pin["tree"]["python_files"] - len(modules),
                    top_level_definitions=positions,
                    other_function_nodes=sum(m["other_function_nodes"] for m in modules), **excluded)
    check(coverage["outside_python_files"] >= 0, "source coverage")
    return coverage, dict(public=public, all_top_level=broad,
                          public_boolean=[d for d in public if d["booleans"]])


def share(k, n):
    return round(k / n, 8) if n else None


def population(rows):
    n = len(rows)
    shape_counts = Counter(d["shape"] for d in rows)
    supported = [d for d in rows if d["shape"] == "supported"]
    available = [d for d in supported if d["booleans"] + d["integers"]]
    data = dict(denominator=n, unsupported={k: shape_counts[k] for k in SHAPES},
                supported=len(supported), no_literal=len(supported) - len(available),
                boolean_defaults=sum(d["booleans"] for d in rows),
                integer_defaults=sum(d["integers"] for d in rows))
    for policy in ("preserve", "literal"):
        outcomes = Counter(d[policy + "_error"] for d in available)
        accepted = [d for d in available if not d[policy + "_error"]]
        any_count = len(accepted)
        one = sum(d["booleans"] + d["integers"] == 1 for d in accepted)
        many = any_count - one
        zero = n - any_count
        rejected = {k: outcomes[k] for k in PROBLEMS}
        check(zero == sum(data["unsupported"].values()) + data["no_literal"] + sum(rejected.values()),
              "unaccounted zero menus")
        data[policy] = dict(zero=zero, one=one, multiple=many, any=any_count,
                            any_share=share(any_count, n), multiple_share=share(many, n), rejected=rejected,
                            boolean_proposals=sum(d["booleans"] for d in accepted),
                            integer_proposals=sum(d["integers"] for d in accepted),
                            recursive_bindings=sum(d["recursive_bindings"] for d in accepted)
                            if policy == "preserve" else 0)
    return data


def frames(registry, records):
    check(set(registry) == set(records), "release inventory")
    cohorts, projects = {}, {}
    for key, pin in registry.items():
        files = records[key]
        coverage, cohorts[key] = partition(pin, files)
        src = pin["source"]
        projects[key] = dict(tag=src["tag"], revision=src["revision"], repository=pin["repo"],
                             package=ROOTS[pin["uid"]], tree_sha256=pin["tree"]["tree_sha256"],
                             package_sha256=tree_digest({m["path"]: m["sha256"] for m in files}),
                             coverage=coverage, **{k: population(v) for k, v in cohorts[key].items()})
    result = {}
    for frame in ("primary", "alternate"):
        chosen = [u + ("-1" if frame == "alternate" and u in ("U01", "U02") else "-0") for u in ROOTS]
        counts = Counter()
        for key in chosen:
            counts.update(projects[key]["coverage"])
        data = dict(releases=chosen, coverage=dict(counts))
        for kind in POPULATIONS:
            pooled = population([d for key in chosen for d in cohorts[key][kind]])
            groups = [projects[key][kind] for key in chosen if projects[key][kind]["denominator"]]
            pooled["nonempty_projects"] = len(groups)
            for policy in ("preserve", "literal"):
                for metric in ("any", "multiple"):
                    total = sum(Fraction(g[policy][metric], g["denominator"]) for g in groups)
                    pooled[policy]["mean_project_" + metric + "_share"] = (
                        round(float(total / len(groups)), 8) if groups else None)
            data[kind] = pooled
        result[frame] = data
    return dict(projects=projects, frames=result)


def collect(cache, registry):
    return {k: archive(Path(cache), pin) for k, pin in registry.items()}


def bindings():
    paths = ["option_census/" + f for f in (
        "SCOPE.md", "census.py", "structure.json.gz", "summary.json")]
    paths += ["mechanical/rule.py", "upstream/provenance.json", "upstream/cases.json", "trees/tree_index.json"]
    return {k: sha((ROOT / k).read_bytes()) for k in sorted(paths)}


def verify(cache=None):
    registry = metadata()
    check(pretty(bindings()) == PINS.read_bytes(), "census binding changed")
    raw = gzip.decompress(EVIDENCE.read_bytes())
    records = json.loads(raw)
    check(compact(records) == raw, "noncanonical structure")
    if cache is not None:
        check(compact(collect(cache, registry)) == raw, "package recount changed")
    result = frames(registry, records)
    check(pretty(result) == REPORT.read_bytes(), "census totals changed")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="also verify and parse all local release archives")
    args = parser.parse_args()
    check(sys.version_info >= (3, 11), "Python 3.11 or newer required")
    result = verify(args.cache)
    for frame, report in result["frames"].items():
        for kind in POPULATIONS:
            item = report[kind]
            m = item["preserve"]
            print(frame, kind, item["denominator"], "functions", m["zero"], "zero",
                  m["one"], "one", m["multiple"], "multiple", m["any_share"], "any")


if __name__ == "__main__":
    main()
