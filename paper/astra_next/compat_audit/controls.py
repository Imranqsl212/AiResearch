"""Reconstruct the release controls using data and Python's standard library."""
import argparse
import ast
import doctest
import gzip
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import re
import tarfile
import unicodedata
import warnings


ROOT = Path(__file__).resolve().parents[1]
MIGRATIONS = ROOT / "migrations"
CHECKS = ROOT / "compat_checks"
PINS = "91839ef1a7113da0dcdfeb51fda2b41d313327de67c5afaa646d2d9b9e692c0f"
EXCERPTS = "a9e989fff1f93d31443d3b5488ef84058d1bfdfbe8701564f5e0f9b122eb90b2"
HOLDOUT = "5f83b8f77b807833190588292fea90c6ce647b0e82eafa6d13429fbe0143218b"
RECEIPTS = "5cfe48826aeed453738e9633b320b13454bdb8975a5822c0c36f05323c4841d5"
# Different outputs in the visible, study-hidden and independent-hidden sets.
EXPECTED = {"M01": (1, 7, 14), "M02": (1, 6, 16), "M03": (1, 8, 18), "M04": (1, 5, 12)}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(data):
    return json.dumps(data, separators=(",", ":"), ensure_ascii=False, sort_keys=True,
                      allow_nan=False).encode("utf-8")


def unique(pairs):
    data = dict(pairs)
    require(len(data) == len(pairs), "duplicate JSON key")
    return data


def load(raw):
    return json.loads(raw, object_pairs_hook=unique)


def predict(uid, value, options):
    """Return values for older and newer releases, independently of stored labels."""
    if uid == "M01":
        if options.get("allow_unicode"):
            text = unicodedata.normalize("NFKC", value)
        else:
            text = "".join(c for c in unicodedata.normalize("NFKD", value) if c.isascii())
        words = "".join(c for c in text.lower() if c.isalnum() or c.isspace() or c in "_-")
        # An explicit edge hyphen survives in 3.1 even beside a space.
        old = re.sub(r"[\s-]+", "-", words.strip())
        return [old, old.strip("_-")]
    if uid == "M02":
        return [re.sub(pattern, "_", value) for pattern in (r"[.-]", r"[. -]")]
    if uid == "M03":
        return [re.sub(r"[\[\]]", lambda m: m[0] * 2, value),
                r"\[".join(value.split("["))]
    require(uid == "M04", "unknown project")
    grouped = "," in value
    try:
        number = float("".join(value.split(",")))
    except ValueError:
        return [False, False]
    # The old comma branch exits before the restriction on nonfinite spellings.
    if grouped:
        return [True, False]
    accepted = math.isfinite(number) or value.lower() in {"inf", "-inf", "nan"}
    return [accepted, accepted]


def study_rows(raw):
    """Use only the ROWS literal. Never import or run the fixtures module."""
    assignments = [n.value for n in ast.parse(raw).body if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "ROWS" for t in n.targets)]
    require(len(assignments) == 1, "ambiguous study data")
    return ast.literal_eval(assignments[0])


def calls(uid, study, extra, witness):
    require(len(study) == 13 and len(extra) == 24, "incorrect call counts")
    rows = []
    for item in study:
        require(isinstance(item, tuple) and 2 <= len(item) <= 4, "study row shape")
        rows.append(dict(args=[item[0]], kwargs={"allow_unicode": item[3]} if len(item) == 4 else {},
                         outputs=[item[1], item[2] if len(item) > 2 else item[1]]))
    rows.extend(extra)
    require(rows[0]["args"] == [witness], "visible call mismatch")
    for i, row in enumerate(rows):
        args, opts = row["args"], row["kwargs"]
        require(isinstance(args, list) and len(args) == 1 and type(args[0]) is str, "call shape")
        require(isinstance(opts, dict) and (not opts or (
            uid == "M01" and set(opts) == {"allow_unicode"} and type(opts["allow_unicode"]) is bool
        )), "keyword shape")
        pair = predict(uid, args[0], opts)
        require(canonical(pair) == canonical(row["outputs"]), f"{uid} call {i} label mismatch")
        yield [args, opts], pair


def program(entry, source):
    return f"{source.rstrip()}\n\n\ndef transform(x):\n    return {entry}(*x[0], **x[1])\n"


def byte_id(code, call):
    # This protocol uses ASCII-escaped JSON and preserves input key order.
    return sha(json.dumps([code, call], ensure_ascii=True, separators=(",", ":"),
                          allow_nan=False).encode("ascii"))


def exposed_literals(raw, entry=None):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", (SyntaxWarning, DeprecationWarning))
        tree = ast.parse(raw)
        trees = [tree]
        if entry:
            node, = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == entry]
            for example in doctest.DocTestParser().get_examples(ast.get_docstring(node) or ""):
                trees.append(ast.parse(example.source))
    return {n.value for t in trees for n in ast.walk(t)
            if isinstance(n, ast.Constant) and type(n.value) is str}


def archive_source(path, spec, version, excerpt, inputs):
    """Rebuild an excerpt by pinned line numbers. No archive member is written to disk."""
    prefix = spec["repo"].split("/")[1] + "-" + version["revision"] + "/"
    module, hashes, examined = None, {}, 0
    with tarfile.open(path, "r:gz") as archive:
        for member in archive:
            if not member.isfile():
                continue
            name = member.name.removeprefix(prefix)
            require(name != member.name and name not in hashes, "unexpected archive member")
            raw = archive.extractfile(member).read()
            hashes[name] = sha(raw)
            target = name == spec["path"]
            if target:
                module = raw
            if target or (name.startswith(("test/", "tests/")) and name.endswith(".py")):
                overlap = inputs & exposed_literals(raw, spec["entry"] if target else None)
                require(not overlap, f"literal overlap with {name} in {version['tag']}")
                examined += 1
    require(hashes.get(spec["path"]) == version["module_sha256"] and
            hashes.get(spec["license"]) == version["license_sha256"], "module or license mismatch")
    manifest = "".join(f"{h}  {name}\n" for name, h in sorted(hashes.items()))
    require(len(hashes) == excerpt["all_files"] and sha(manifest.encode()) == excerpt["tree_sha256"],
            "archive file manifest mismatch")
    directory = PurePosixPath(spec["path"]).parent
    adjacent = [f for f in sorted(hashes) if PurePosixPath(f).parent == directory and f.endswith(".py")
                and f != spec["path"] and not PurePosixPath(f).name.startswith("test")]
    require(sorted([*adjacent[:4], spec["path"]]) == excerpt["tree"], "neighbor mismatch")
    lines = module.decode("utf-8").splitlines(keepends=True)
    first, last = excerpt["lines"]
    body = "".join(lines[first - 1:last])
    context = ""
    if spec["id"] == "M01":
        require(lines[first - 2].strip() == "@keep_lazy_text", "Django decorator mismatch")
        context = "import re\nimport unicodedata\n\n\n"
    if spec["id"] == "M04":
        context = ("import math\n\n_text_type = str\n_binary_type = bytes\n\n\n"
                   + "".join(lines[592:598]) + "\n\n")
    require(body == excerpt["body"] and context == excerpt["context"], "archive excerpt mismatch")
    return context + body, examined


def reconstruct(archives=None):
    spec = load((MIGRATIONS / "spec.json").read_bytes())
    pins = [{k: v for k, v in s.items() if k != "contracts"} for s in spec]
    require(sha(canonical(pins)) == PINS, "release pin mismatch")
    raw = (MIGRATIONS / "snapshots.json").read_bytes()
    require(sha(raw) == EXCERPTS, "excerpt file mismatch")
    excerpts = load(raw)
    study = study_rows((MIGRATIONS / "fixtures.py").read_bytes())
    raw = (CHECKS / "holdout.json").read_bytes()
    require(sha(raw) == HOLDOUT, "holdout file mismatch")
    extra = load(raw)
    require(set(study) == set(extra) == set(EXPECTED), "project set")
    records, strings, examined = {}, set(), 0
    for project in spec:
        uid = project["id"]
        rows = list(calls(uid, study[uid], extra[uid], project["witness"]))
        inputs = {call[0][0] for call, pair in rows}
        require(len(inputs) == 37 and strings.isdisjoint(inputs), "repeated input")
        strings.update(inputs)
        counts = tuple(sum(a != b for _, (a, b) in block)
                       for block in (rows[:1], rows[1:13], rows[13:]))
        require(counts == EXPECTED[uid], f"{uid} unexpected separating counts")
        for side, version in enumerate(project["versions"]):
            excerpt = excerpts[f"{uid}-{side}"]
            require(sha(excerpt["body"].encode()) == excerpt["body_sha256"], "body hash")
            source = excerpt["context"] + excerpt["body"]
            if archives:
                path = archives / (version["revision"] + ".tar.gz")
                source, n = archive_source(path, project, version, excerpt, inputs)
                examined += n
            code = program(project["entry"], source)
            for index, (call, pair) in enumerate(rows):
                key = byte_id(code, call)
                require(key not in records, "duplicate byte id")
                records[key] = dict(project=uid, tag=version["tag"], index=index, call=call,
                                    result=dict(status="ok", output=pair[side]))
    require(len(records) == 296 and (archives is None or examined == 3747), "incomplete audit")
    return records


def compare(records, observed):
    require(set(records) == set(observed), "missing or surplus receipt")
    for key, row in records.items():
        require(canonical(row["result"]) == canonical(observed[key]),
                f"{key} {row['project']} {row['tag']} call {row['index']} receipt mismatch")


def verify(archives=None):
    records = reconstruct(archives)
    raw = gzip.decompress((MIGRATIONS / "controls.json.gz").read_bytes())
    data = load(raw)
    runner = {p.name: sha(p.read_bytes()) for p in (ROOT / "sandbox.py", MIGRATIONS / "execution.py")}
    require(data["runner"] == sha(canonical(runner)) and data["python"] == "3.11.18",
            "control producer mismatch")
    compare(records, data["results"])
    require(sha(raw) == RECEIPTS, "control ledger bytes changed")
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", type=Path, help="Directory of revision.tar.gz source archives")
    parser.add_argument("--list", action="store_true", help="Emit a JSON line for every receipt")
    options = parser.parse_args()
    rows = verify(options.archives)
    if options.list:
        for key, row in sorted(rows.items()):
            print(canonical(dict(byte_id=key, **row)).decode())
    else:
        print(f"{len(rows)} typed controls verified for 148 calls across eight releases")
        if options.archives:
            print("8 source trees verified, no exact input overlap in 3,747 file visits")


if __name__ == "__main__":
    main()
