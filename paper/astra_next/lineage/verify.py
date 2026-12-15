"""Rebuild task provenance and exact duplicate groups. Reads reference data only."""
import argparse
import ast
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
import warnings

from .history import earlier, fingerprint, require


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PREVIOUS = "d54c78c6cb8c2fb91bd53f3b3f2cee5c8e7eb510687831e9fa72bb0134ee07db"
PUBLIC = "e3cb2d025c0ed95ba12811d5439342ed81b5828be79ec52477198fec1f65a1fb"
ARCHIVES = "b5b2c82738d8c8cc7a1b637e34fc9bac7e5b3f95e9e8c5a4d4c1cf9bfe30ac2f"
FILES = ("cases/initial.json", "cases/js/cases.json", "cases/go_java/cases.json")
RECORDS = (*FILES, "cases/js/package-lock.json", "cases/go_java/jars.lock.json",
           "upstream/cases.json", "upstream/provenance.json", "trees/tree_index.json",
           "independent/holdout.json", "migrations/fixtures.py", "migrations/spec.json",
           "migrations/snapshots.json", "compat_checks/holdout.json")


def sha(data):
    return sha256(data.encode() if isinstance(data, str) else data).hexdigest()


def read(name, pin=None):
    raw = (ROOT / name).read_bytes()
    require(pin is None or sha(raw) == pin, "changed " + name)
    return json.loads(raw)


def normalized(url):
    parsed = urlsplit(url)
    require(parsed.scheme == "https" and not parsed.query and not parsed.fragment, "repository URL")
    host = parsed.netloc.lower()
    path = parsed.path.strip("/").removesuffix(".git")
    if host == "github.com":
        require(len(path.split("/")) == 2 and all(path.split("/")), "owner and repository expected")
        path = path.casefold()
    else:
        require(host == "sqlite.org" and path == "src", "unknown repository host")
    return host + "/" + path


def python_statements(node, abstract=False):
    if isinstance(node, list):
        return [python_statements(x, abstract) for x in node]
    if isinstance(node, ast.Constant) and abstract:
        return ["literal", type(node.value).__name__]
    if isinstance(node, ast.AST):
        skip = {"ctx", "type_comment", "annotation", "type_params", "returns", "kind"}
        return [type(node).__name__, *[[name, python_statements(value, abstract)]
                                      for name, value in ast.iter_fields(node) if name not in skip]]
    return node


# Lexical comparison only for the small, fixed non-Python adapter corpus.
TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|\x60[^\x60]*\x60|'
                   r'//[^\n]*|/\*.*?\*/|\w+|[^\s]', re.S)
FUNCTION = re.compile(r"(?m)^(?:export async function transform|func Transform|"
                      r"    public static [^()\n]+ transform)\(")


def signatures(text, language, entry="transform"):
    if language == "Python":
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", (SyntaxWarning, DeprecationWarning))
            fn, = [node for node in ast.parse(text).body
                   if isinstance(node, ast.FunctionDef) and node.name == entry]
        definition = "".join(text.splitlines(True)[fn.lineno - 1:fn.end_lineno])
        statements = fn.body[int(ast.get_docstring(fn) is not None):]
        forms = [python_statements(statements, abstract) for abstract in (False, True)]
    else:
        match, = FUNCTION.finditer(text)
        tokens, depth = [], 0
        for part in TOKEN.finditer(text, match.start()):
            token = part[0]
            if token.startswith(("//", "/*")):
                continue
            if token == "{":
                depth += 1
            if depth:
                tokens.append(token)
            if token == "}":
                depth -= 1
                if depth == 0:
                    break
        require(depth == 0 and tokens and tokens[-1] == "}", "unbalanced adapter")
        definition = text[match.start():part.end()]
        shape = ["<text>" if t[0] in ("'", '"', "\x60") else "<number>" if t.isdigit()
                 else "<boolean>" if t in ("true", "false") else t for t in tokens]
        forms = [tokens, shape]
    return [sha(text), sha(definition), *[fingerprint([language, form]) for form in forms]]


def prior(cases, history):
    for i, task in enumerate(cases, 1):
        uid = f"C{i:02d}"
        record = history["tasks"][uid]
        project = history["projects"][record["project"]]
        require(task["project"] == record["project"] and task["id"] == record["id"]
                and task["source"] == record["api_doc"] and task["license"] == project["license_label"],
                "registry drift " + uid)
        if i <= 6:
            examples = [[e["input"], *e["outputs"]] for e in task["examples"]]
            expected = dict(contracts=fingerprint(task["contracts"]), examples=fingerprint(examples),
                            bodies=list(map(sha, task["files"])))
            require(record["pilot"] == expected and record["stage"] == "existing technical adapter",
                    "earlier pilot changed " + uid)
        else:
            require(record["stage"] == "candidate only" and uid == task["id"], "unexpected prior stage")
        yield uid, record, project


def migration_calls(extras):
    source = ast.parse((ROOT / "migrations/fixtures.py").read_bytes())
    table, = [ast.literal_eval(n.value) for n in source.body if isinstance(n, ast.Assign)
              and any(isinstance(t, ast.Name) and t.id == "ROWS" for t in n.targets)]
    for uid, data in table.items():
        rows = []
        for item in data:
            opts = {"allow_unicode": item[3]} if len(item) == 4 else {}
            rows.append(([item[0]], opts, [item[1], item[2] if len(item) >= 3 else item[1]]))
        yield uid, rows + [(e["args"], e["kwargs"], e["outputs"]) for e in extras[uid]]


def examples(task, meta=None, extra=()):
    base = [(r["input"] if task.get("unpack") else [r["input"]], {}, r["outputs"])
            for r in task["examples"]]
    rows = list(base)
    if meta and "option" in meta:
        opt = meta["option"]
        rows.extend((args, {opt["name"]: v}, [ans, ans]) for args, _, pair in base
                    for v, ans in zip(opt["values"], pair, strict=True))
    return rows + [(e["args"], e["kwargs"], e["outputs"]) for e in extra]


def tasks(history):
    adapters, paths = [], []
    for path in FILES:
        records = read(path)
        adapters.extend(records)
        paths.extend(f"/paper/astra_next/{path}#/{i}/files" for i in range(len(records)))
    for task, path, (uid, row, project) in zip(adapters, paths, prior(adapters, history), strict=True):
        yield (uid, task, path, project["upstream"], row["mechanism"], examples(task), None, [])
    upstream = read("upstream/provenance.json")
    extra = read("independent/holdout.json")
    for i, task in enumerate(read("upstream/cases.json")):
        uid = task["id"]
        meta = upstream[uid]
        for file, variant in zip(task["files"], meta["variants"], strict=True):
            require(sha(file) == variant["file_sha256"], "variant bytes " + uid)
        path = f"/paper/astra_next/upstream/cases.json#/{i}/files"
        yield (uid, task, path, "https://github.com/" + meta["repository"], task["entry"],
               examples(task, meta, extra[uid]), "upstream/" + meta["notice"], meta["sources"])
    snapshots = read("migrations/snapshots.json")
    calls = dict(migration_calls(read("compat_checks/holdout.json")))
    for record in read("migrations/spec.json"):
        uid = record["id"]
        pair = [snapshots[f"{uid}-{side}"] for side in (0, 1)]
        files = [item["context"] + item["body"] for item in pair]
        task = dict(language="Python", files=files, contracts=record["contracts"],
                    entry=record["entry"], license=record["terms"])
        sources = [dict(v, path=record["path"], license_path=record["license"],
                        lines=item["lines"], function_sha256=item["body_sha256"])
                   for v, item in zip(record["versions"], pair, strict=True)]
        path = f"/paper/astra_next/migrations/snapshots.json#/{uid}-"
        yield (uid, task, path, "https://github.com/" + record["repo"], task["entry"],
               calls[uid], f"migrations/notices/{uid}.txt", sources)


def duplicate_groups(items):
    groups = defaultdict(list)
    for name, key in items.items():
        groups[key].append(name)
    return sorted(sorted(group) for group in groups.values() if len(group) > 1)


def snapshot_pins(uid, repository, notice, sources, signatures):
    rows = []
    for j, source in enumerate(sources):
        license_bytes = (ROOT / notice).read_bytes()
        recovered = license_bytes + (b"\n" if uid == "M03" else b"")
        require(sha(recovered) == source["license_sha256"], "notice bytes " + uid)
        require(signatures[j][1] == source["function_sha256"], "function bytes " + uid)
        first, last = source["lines"]
        url = repository + "/blob/" + source["revision"] + "/"
        rows.append(dict(tag=source["tag"], module=url + source["path"] + f"#L{first}-L{last}",
                         license=url + source["license_path"]))
    return rows


def public_ids(data):
    ids = {}
    for name, meta in data.items():
        key = normalized("https://github.com/" + name)
        require(meta["name"] == name and meta["owner"] == name.partition("/")[0]
                and meta["api"] == "https://api.github.com/repos/" + name, "name drift")
        require(meta["fork"] is False and meta["parent"] is None and meta["source"] is None,
                "fork metadata changed")
        require(key not in ids and type(meta["id"]) is type(meta["owner_id"]) is int
                and meta["owner_type"] in ("User", "Organization"), "repository ID")
        ids[key] = meta
    require(len(ids) == len({m["id"] for m in ids.values()}) == 28, "duplicate or missing repository")
    return ids


def archive_links(history, assets):
    js = read("cases/js/package-lock.json")["packages"]
    jars = read("cases/go_java/jars.lock.json")
    require(set(js[""]["dependencies"]) == set(assets["javascript"]) and len(assets["javascript"]) == 7,
            "direct package coverage")
    require(jars.keys() == assets["java"].keys() and len(jars) == 7, "Java classpath")
    aliases = {"Papa Parse": "papaparse", "node-semver": "semver", "Prettier": "prettier",
               "Commons CSV": "commons-csv", "Jackson": "jackson-databind", "Guava": "guava"}
    for name in FILES[1:]:
        for item in read(name):
            label = item["project"]
            project = aliases.get(label, label)
            version = item["version"]
            if item["language"] == "JS":
                pin = js["node_modules/" + project]
                package = assets["javascript"][project]
                require(package["license"] == pin["license"] == item["license"]
                        and pin["version"] == version == package["version"]
                        and pin["resolved"] == package["url"], "npm release " + item["id"])
            elif item["language"] == "Go":
                require(assets["go"]["release"] == version, "Go release")
            else:
                require(sum(u.endswith(f"/{project}-{version}.jar") for u in jars) == 1, "Java artifact")
    notices = (ROOT / "distribution/NOTICES.md").read_text(encoding="utf-8")
    credit = re.search(r"^Copyright 2007-2023 [^\n]+\nCopyright [^\n]+\nCopyright [^\n]+\n", notices, re.M)
    require(credit and sha(credit[0]) == "da3467e9a25087e40cb4bf4d27900dfc68f604db2a197ea52553243023eef88a",
            "U05 additional source credit")
    pins = assets["python"]["releases"]
    covered = set()
    for uid, _, _, _, _, _, notice, sources in tasks(history):
        if notice:
            require(f"](../{notice})" in notices, "unlinked notice " + uid)
        for j, source in enumerate(sources):
            key = f"{uid}-{j}"
            row = pins[key]
            require(row["revision"] == source["revision"] and row["module"] == source["module_sha256"]
                    and row["license"] == source["license_sha256"], "archive links " + key)
            covered.add(key)
    require(covered == set(pins) and len(covered) == 20, "archive census")


def build(history, public):
    ids = public_ids(public)
    by_project, index, keys = defaultdict(list), {}, defaultdict(dict)
    for uid, task, path, repository, mechanism, calls, notice, sources in tasks(history):
        root = normalized(repository)
        by_project[root].append(uid)
        language = task["language"]
        sigs = [signatures(text, language, task.get("entry", "transform")) for text in task["files"]]
        require(len(sigs) == 2 and sigs[0][0] != sigs[1][0], "identical alternatives " + uid)
        for j, hashes in enumerate(sigs):
            label = f"{uid}.{j}"
            for field, value in zip(("files", "definitions", "logic", "abstract"), hashes, strict=True):
                keys[field][label] = value
            keys["locator"][label] = path + ("" if uid.startswith("M") else "/") + str(j)
        keys["unordered_programs"][uid] = tuple(sorted(h[0] for h in sigs))
        keys["contracts"][uid] = tuple(sorted(" ".join(x.casefold().split()) for x in task["contracts"]))
        keys["identity"][uid] = (root, mechanism.casefold())
        article = snapshot_pins(uid, repository, notice, sources, sigs)
        for j, record in enumerate(article):
            keys["upstream_locations"][f"{uid}.{j}"] = record["module"].split("#")[0].casefold()
        require(len({fingerprint([args, kw]) for args, kw, _ in calls}) == len(calls), "duplicate within " + uid)
        for i, (args, kw, values) in enumerate(calls):
            call = f"{uid}.{i}"
            keys["arguments"][call] = fingerprint([args, kw])
            keys["examples"][call] = fingerprint([args, kw, values])
        # Compare entire typed example tables under arbitrary row order and a global side swap.
        keys["paired_table"][uid] = min(tuple(sorted(fingerprint([a, k, v[::direction]])
                                                     for a, k, v in calls)) for direction in (1, -1))
        require(uid not in index, "duplicate task")
        if root in ids:
            require(ids[root]["license"] in (task["license"], None, "NOASSERTION"), "license review " + uid)
        index[uid] = dict(repository=root, locators=[keys["locator"][f"{uid}.{j}"] for j in (0, 1)],
                          mechanism=mechanism, license=task["license"],
                          language=language, calls=len(calls), **(dict(sources=article, notice=notice)
                                                               if notice else dict(version=task["version"])))
    expected = {f"{b}{i:02d}" for b, n in (("C", 50), ("U", 10), ("M", 4)) for i in range(1, n + 1)}
    require(set(index) == expected and set(by_project) == {*ids, "sqlite.org/src"}, "incomplete scope")
    groups = {name: duplicate_groups(items) for name, items in keys.items()}
    require(not any(groups[k] for k in ("locator", "identity", "upstream_locations", "contracts",
                                        "paired_table", "unordered_programs")), "unexpected task overlap")
    owners = {v["owner_id"]: v["owner_type"] for v in ids.values()}
    return dict(tasks=index, projects=dict(by_project), github_accounts=dict(Counter(owners.values())),
                input_sha256={name: sha((ROOT / name).read_bytes()) for name in RECORDS},
                common_github_owners=duplicate_groups({r: m["owner_id"] for r, m in ids.items()}),
                public_license_unresolved=sorted(r for r, m in ids.items() if m["license"] in (None, "NOASSERTION")),
                license_counts=dict(Counter(v["license"] for v in index.values())),
                sizes={name: [len(items), len(set(items.values()))] for name, items in keys.items()},
                duplicates=groups)


def verify(history_root=None):
    history = read("lineage/history.json", PREVIOUS)
    if history_root:
        require(earlier(history_root) == history, "historical registry or adapters changed")
    archive_links(history, read("lineage/archives.json", ARCHIVES))
    return build(history, read("lineage/public.json", PUBLIC))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", type=Path, help="Path of the previous paper/astra directory")
    parser.add_argument("--report", action="store_true", help="Print the complete reconstructed inventory")
    args = parser.parse_args()
    report = verify(args.history)
    if args.report:
        print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        require(report == read("lineage/report.json"), "lineage report changed")
        print("64 tasks, 29 project roots, 28 distinct GitHub IDs and one Fossil repository")
        print(json.dumps(report["sizes"], sort_keys=True))


if __name__ == "__main__":
    main()
