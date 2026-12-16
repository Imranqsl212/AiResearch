"""Optional independent check of both possible source destinations.

Run under Python 3.11 with one or more read-only caches of pinned source
archives. This program uses no network, import of target code or model client.
"""
import argparse
import ast
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import tarfile
import tokenize
import warnings

ROOT = Path(__file__).resolve().parents[2] / "astra_next"
CASES = "23d3964b1bbc2fe5e392baffe7bb5efb60f568a92c33b212c46a087e5d3e8b2e"
RECEIPTS = "ff53859a1706530c4484725edb235907c66441d1e64f7893e95d7ae4ccef01f3"
MIB = 2**20
TAGS = ("old", "new")
DEFS = (ast.FunctionDef, ast.AsyncFunctionDef)
TERMS = re.compile(rb"\b(?:defaults?|changed?|instead|formerly|previously|now|versionchanged|deprecated)\b",
                   flags=re.I)
HISTORY = re.compile(r"(^|/)(?:docs?|history|changelog|changes|news|releases?|readme|migration|whatsnew)"
                     r"(?=[./_-]|$)", flags=re.I)
DOCUMENT = re.compile(r"\.(?:md|rst|txt|adoc|py)$|/[^./]+$", flags=re.I)


def require(test, message):
    if not test:
        raise ValueError(message)


def checksum(raw):
    return sha256(raw).hexdigest()


def pinned(rel, digest):
    data = (ROOT / rel).read_bytes()
    require(checksum(data) == digest, "changed input " + rel)
    return json.loads(data)


def stream(pin, caches):
    """Read bounded regular members. Nothing is unpacked to disk."""
    paths = [p / (pin["sha256"] + ".tar.gz") for p in caches]
    path = next((p for p in paths if p.is_file()), None)
    if path is None:
        raise FileNotFoundError(pin["sha256"] + ".tar.gz")
    require(path.stat().st_size <= 4 * MIB, "archive size")
    raw = path.read_bytes()
    require(checksum(raw) == pin["sha256"], "wrong archive")
    with tarfile.open(fileobj=BytesIO(raw), mode="r|gz") as tar:
        nbytes = 0
        for member in tar:
            nbytes += member.size
            require(0 <= member.size and nbytes < 192 * MIB, "expanded size")
            if member.isfile() and member.size <= 2 * MIB:
                yield member, tar


def leads(parameter, member, data):
    """Return locations, never a judgment about documentation of the change."""
    pattern = re.compile(rb"(?<![a-z0-9])" + re.escape(parameter.encode()) + rb"(?![a-z0-9])", re.I)
    if not pattern.search(data):
        return []
    lines = data.splitlines()
    sha = checksum(data)
    matches = []
    for i, line in enumerate(lines):
        if pattern.search(line) and any(TERMS.search(x) for x in lines[max(0, i-3):i+4]):
            matches.append(dict(member=member, line=i+1, sha256=sha))
    return matches


def extract(case, side, caches, search):
    pin = case[side]
    target, refs = None, []
    for mem, tar in stream(pin, caches):
        wanted = mem.name == pin["member"]
        if not wanted and not (search and side == "new" and HISTORY.search(mem.name)
                               and DOCUMENT.search(mem.name)):
            continue
        content = tar.extractfile(mem).read()
        require(len(content) == mem.size, "truncated member")
        if wanted:
            require(target is None and checksum(content) == pin["source_sha256"], "wrong file")
            target = content
        if search and side == "new":
            refs.extend(leads(case["parameter"], mem.name, content))
    require(target is not None, "missing member")
    return target, refs


def scalar(node):
    val = ast.literal_eval(node)
    require(type(val) in (bool, int, float, str, type(None)), "unexpected type")
    return type(val), val


def arguments(args):
    regular = args.posonlyargs + args.args
    values = [None] * (len(regular)-len(args.defaults)) + args.defaults
    named = dict()
    for kind, names, defs in (("pos", regular, values), ("kwonly", args.kwonlyargs, args.kw_defaults)):
        for name, value in zip(names, defs, strict=True):
            require(name.arg not in named, "ambiguous parameter")
            named[name.arg] = kind, value
    return named


def normalize(raw, case, side, expected):
    """Find a unique definition, compare names and defaults, then mask its literal."""
    pin = case[side]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=DeprecationWarning)
        warnings.simplefilter("ignore", category=SyntaxWarning)
        tree = ast.parse(raw)
    parts = case["function"].split(".")
    scope = tree
    for i, part in enumerate(parts):
        kinds = DEFS if i == len(parts)-1 else (ast.ClassDef,)
        found = [n for n in scope.body if isinstance(n, kinds) and n.name == part]
        require(len(found) == 1, "definition lookup")
        scope = found[0]
    require(scope.lineno == pin["def_line"], "source line")
    sig = ast.parse("def example" + pin["signature"] + ": pass").body[0].args
    actual = arguments(scope.args)
    shown = arguments(sig)
    require(list(actual) == list(shown), "argument names")
    for label in ("vararg", "kwarg"):
        names = [getattr(getattr(a, label), "arg", None) for a in (scope.args, sig)]
        require(names[0] == names[1], "variadic argument")
    require(len(scope.args.posonlyargs) == len(sig.posonlyargs), "positional-only parameters")
    for name, (kind, node) in actual.items():
        form, shown_node = shown[name]
        require(form == kind and (node is None) == (shown_node is None), "kind or optionality")
        if name == case["parameter"]:
            require(kind == pin["kind"] and scalar(node) == expected, "wrong parameter or binding")
            require(scalar(shown_node) == scalar(pin["default"]), "wrong displayed value")
        elif node is not None and not (isinstance(shown_node, ast.Constant) and shown_node.value is Ellipsis):
            require(scalar(shown_node) == scalar(node), "unrelated displayed value")
    chosen = actual[case["parameter"]][1]
    require(chosen.lineno == pin["line"], "literal line")
    # Replace only the located object. Other occurrences of the same value stay intact.
    for attr in ("defaults", "kw_defaults"):
        nodes = getattr(scope.args, attr)
        setattr(scope.args, attr, [ast.Constant(value=...) if n is chosen else n for n in nodes])
    return chosen, checksum(ast.dump(tree).encode())


def verify(case, side, record, raw):
    pin = case[side]
    other = case[TAGS[1 - TAGS.index(side)]]
    old, new = scalar(pin["default"]), scalar(other["default"])
    require(old != new, "collapsed alternatives")
    require(pin["member"] == record["member"] and pin["version"] == record["version"] and
            pin["sha256"] == record["archive_sha256"], "different release")
    require(checksum(raw) == pin["source_sha256"] == record["source_sha256"] ==
            record["keep_sha256"], "keep destination")
    origin, before = normalize(raw, case, side, old)
    encoding, _ = tokenize.detect_encoding(BytesIO(raw).readline)
    text = raw.decode(encoding)
    selected = ast.get_source_segment(text, origin)
    start, stop = record["start"], record["stop"]
    prefix, fragment, suffix = raw[:start], raw[start:stop], raw[stop:]
    require(0 <= start < stop <= len(raw) and fragment.decode(encoding) == selected, "span text")
    # The text may appear more than once. Check the coordinates independently.
    u8 = prefix.decode(encoding).replace("\r\n", "\n").replace("\r", "\n").split("\n")
    require((len(u8), len(u8[-1].encode("utf-8"))) == (origin.lineno, origin.col_offset),
            "span start")
    require(checksum(prefix) == record["prefix_sha256"] and
            checksum(suffix) == record["suffix_sha256"], "unselected region")
    new_bytes = ascii(new[1]).encode("ascii")
    changed = prefix + new_bytes + suffix
    dest, after = normalize(changed, case, side, new)
    require(before == after and origin.col_offset == dest.col_offset, "nonlocal change")
    require(start + len(new_bytes) == record["patched_stop"] and
            checksum(changed) == record["patched_sha256"], "switch destination")
    return dict(case=case["id"], base=side, start=start, bytes_replaced=len(fragment),
                bytes_inserted=len(new_bytes), before=checksum(raw), after=checksum(changed))


def run(caches, start, stop, search=False):
    items = pinned("release_expansion/cases.json", CASES)[:60]
    receipts = pinned("source_patch/receipts.json", RECEIPTS)
    expected = json.loads(Path(__file__).with_name("verified_sources.json").read_bytes())
    notes = json.loads((Path(__file__).resolve().parents[1] / "reference/releases.json").read_bytes())
    require(1 <= start <= stop <= len(items), "slice must be between 1 and 60 inclusive")
    checked, index = [], {}
    for case in items[start-1:stop]:
        record = receipts[case["project"]]
        require(record["case"] == case["id"], "incorrect case")
        for side in TAGS:
            raw, refs = extract(case, side, caches, search)
            checked.append(verify(case, side, record[side], raw))
            if search and side == "new":
                index[case["id"]] = sorted(refs, key=lambda row: (row["member"], row["line"]))
                if case["id"] in notes:
                    ref = notes[case["id"]]
                    require(case["project"] == ref["project"] and any(
                        r["sha256"] == ref["sha256"] and r["member"] == ref["member"] and
                        ref["lines"][0] <= r["line"] <= ref["lines"][1] for r in refs
                    ), "release note location")
    require(checked == expected[2*(start-1):2*stop], "source audit changed")
    return dict(checked=checked, leads=index)


def main():
    flags = argparse.ArgumentParser(description=__doc__)
    flags.add_argument("cache", nargs="+", type=Path)
    flags.add_argument("--start", type=int, default=1)
    flags.add_argument("--stop", type=int, default=60)
    flags.add_argument("--search", action="store_true", help="index possible documentation leads")
    flags.add_argument("--json", action="store_true", help="write the full report to stdout")
    args = flags.parse_args()
    result = run(args.cache, args.start, args.stop, args.search)
    if args.json:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        print(len(result["checked"]), "modules verified for both choices")
        if args.search:
            print(sum(map(len, result["leads"].values())), "candidate lines for inspection")


if __name__ == "__main__":
    main()
