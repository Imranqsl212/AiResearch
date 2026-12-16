"""Recount these releases independently from source. No imports from the study."""
import argparse
import ast
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import tarfile
import warnings


HERE = Path(__file__).resolve().parent
ROOTS = ("pydantic/", "src/click/", "inflection/", "more_itertools/", "markdown/",
         "src/jinja2/", "src/textblob/", "colour.py", "slugify/", "boltons/")


def same(actual, expected, context):
    if actual != expected:
        raise ValueError(f"mismatch at {context} ({actual} vs {expected})")


def candidates(function):
    """Count defaults using rendered AST values. Fail if recursive binding is needed.

    No eligible held-in definition in these releases needs a binding inserted.
    This shortcut is specific to this cross-check of the frozen inputs.
    """
    args = function.args
    booleans = {"True", "False"}
    radices = {"10", "16"}
    defaults = [ast.unparse(v) for v in [*args.defaults, *args.kw_defaults] if v is not None]
    n_bool = sum(v in booleans for v in defaults)
    n_int = sum(v in radices for v in defaults)
    if (type(function) != ast.FunctionDef or function.decorator_list or args.vararg
            or args.kwarg or args.kwonlyargs or args.posonlyargs):
        return n_bool, n_int, False
    positions = range(len(args.args) - len(defaults), len(args.args))
    for i, value in zip(positions, defaults, strict=True):
        if value not in booleans | radices:
            continue
        for node in ast.walk(function):
            if isinstance(node, ast.Call) and ast.unparse(node.func) == function.name:
                if any(type(a) is ast.Starred for a in node.args) or None in {k.arg for k in node.keywords}:
                    raise ValueError("starred recursive call")
                if i >= len(node.args) and args.args[i].arg not in {k.arg for k in node.keywords}:
                    raise ValueError("recursive call needs a binding")
    return n_bool, n_int, True


def classify(module, node, hold):
    if node.name == hold:
        return "held_task"
    path = module.removesuffix("/__init__.py")
    if "/_" in path:
        return "private_module"
    if node.name.startswith("_"):
        return "private_name"
    names = [ast.unparse(d).partition("(")[0].split(".")[-1] for d in node.decorator_list]
    if "overload" in names:
        return "overload"
    return "public"


def recount(path, root, hold):
    counts = Counter()
    sets = {"all_top_level": Counter(), "public": Counter(), "public_boolean": Counter()}
    files = {}
    with tarfile.open(path) as archive:
        for member in archive:
            if not member.isfile() or not member.name.endswith(".py"):
                continue
            name = member.name.partition("/")[2]
            if not (name == root or root.endswith("/") and name.startswith(root)):
                counts["outside_python_files"] += 1
                continue
            counts["package_files"] += 1
            raw = archive.extractfile(member).read()
            files[name] = sha256(raw).hexdigest()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", SyntaxWarning)
                module = ast.parse(raw, feature_version=(3, 11))
            for node in ast.walk(module):
                if type(node) not in (ast.AsyncFunctionDef, ast.FunctionDef):
                    continue
                if node not in module.body:
                    counts["other_function_nodes"] += 1
                    continue
                counts["top_level_definitions"] += 1
                kind = classify(name, node, hold)
                counts[kind] += 1
                if kind == "held_task":
                    continue
                nb, ni, supported = candidates(node)
                menu = nb + ni if supported else 0
                for group, tally in sets.items():
                    if group != "all_top_level" and kind != "public":
                        continue
                    if group == "public_boolean" and not nb:
                        continue
                    tally["denominator"] += 1
                    tally["supported"] += int(supported)
                    tally["boolean_defaults"] += nb
                    tally["integer_defaults"] += ni
                    tally["boolean_proposals"] += nb if supported else 0
                    tally["integer_proposals"] += ni if supported else 0
                    tally[("zero", "one", "multiple")[min(2, menu)]] += 1
                    tally["any"] += int(menu > 0)
    fingerprint = sha256()
    for name, digest in sorted(files.items()):
        fingerprint.update(f"{digest}  {name}\n".encode())
    return counts, sets, fingerprint.hexdigest()


def verify(cache):
    upstream = HERE.parent / "upstream"
    provenance = json.loads((upstream / "provenance.json").read_bytes())
    names = {case["id"]: case["entry"] for case in json.loads((upstream / "cases.json").read_bytes())}
    projects = json.loads((HERE / "summary.json").read_bytes())["projects"]
    checked = set()
    for index, root in enumerate(ROOTS, 1):
        uid = f"U{index:02d}"
        for j, source in enumerate(provenance[uid]["sources"]):
            key = f"{uid}-{j}"
            project = projects[key]
            archive = cache / (source["revision"] + ".tar.gz")
            counts, sets, fingerprint = recount(archive, root, names[uid])
            same(fingerprint, project["package_sha256"], key)
            for field, expected in project["coverage"].items():
                same(counts[field], expected, (key, field))
            for kind, group in sets.items():
                expected = project[kind]
                for k in ("denominator", "supported", "boolean_defaults", "integer_defaults"):
                    same(group[k], expected[k], (key, kind, k))
                for policy in ("preserve", "literal"):
                    for k in ("zero", "one", "multiple", "any", "boolean_proposals", "integer_proposals"):
                        same(group[k], expected[policy][k], (key, kind, policy, k))
                    same(expected[policy]["recursive_bindings"], 0, (key, kind, policy))
            checked.add(key)
    same(checked, set(projects), "release coverage")
    return len(checked)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True, help="verified local source archives")
    print("Matched", verify(parser.parse_args().cache), "release tables in all three populations.")
