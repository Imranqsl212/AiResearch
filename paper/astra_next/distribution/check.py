"""Offline attribution and dependency check. No code from the study or inputs runs."""
import argparse
import ast
import base64
import hashlib
import json
from pathlib import Path
import re
import tarfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]
INVENTORY = "9c7329b72be4776d550d0c6d44813464fa35278c59ba1aedb47c0d5c43acc372"


def require(ok, label):
    if not ok:
        raise ValueError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check_file(path, expected):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    require(digest.hexdigest() == expected, f"digest changed for {path.name}")


def load(name):
    return json.loads((ROOT / name).read_bytes())


def lines(data, pair):
    first, last = pair
    return b"".join(data.splitlines(keepends=True)[first - 1:last])


def check_archive(path, source, tree, anchors, notice, vendor_pin, page):
    """Hash regular files exactly as trees/acquire.py does. Never extract to disk."""
    wanted = {source["path"], source["license_path"], "NOTICE", *(a["path"] for a in anchors)}
    hashes, selected = {}, {}
    with tarfile.open(path, "r|gz") as archive:
        for entry in archive:
            if not entry.isfile():
                continue
            prefix, _, name = entry.name.partition("/")
            require(prefix.endswith("-" + source["revision"]) and name and name not in hashes,
                    f"unexpected entry in {path.name}")
            require(entry.size <= 32 * 1024**2, "unexpected archive member size")
            data = archive.extractfile(entry).read()
            hashes[name] = sha(data)
            if name in wanted:
                selected[name] = data
    index = "".join(f"{hashes[n]}  {n}\n" for n in sorted(hashes))
    require(sha(index.encode()) == tree["tree_sha256"], f"tree mismatch for {path.name}")
    require(selected[source["license_path"]] == notice, "archive license differs")
    module = selected[source["path"]]
    require(sha(module) == source["module_sha256"] and
            sha(lines(module, source["lines"])) == source["function_sha256"], "archive module differs")
    for anchor in anchors:
        data = selected[anchor["path"]]
        require(sha(data) == anchor["sha256"] and sha(lines(data, anchor["lines"])) ==
                anchor["span_sha256"], "evidence span changed")
    if source["path"] == "markdown/util.py":
        for line in lines(module, (14, 16)).decode().splitlines():
            require(line.removeprefix("# ") in page, "missing Python-Markdown credit")
    if source["path"] == "src/textblob/utils.py":
        require(sha(selected["NOTICE"]) == vendor_pin, "changed TextBlob vendor notice")


def excerpts(data, archives):
    records = load("upstream/provenance.json")
    cases = load("upstream/cases.json")
    evidence = load("independent/sources.json")
    trees = load("trees/tree_index.json")
    page = (ROOT / "distribution/NOTICES.md").read_text(encoding="utf-8")
    ids = [f"U{i:02}" for i in range(1, 11)]
    require([c["id"] for c in cases] == ids and
            set(ids) == records.keys() == evidence.keys() == data["python_excerpts"].keys(), "U census")
    require(len(trees) == 12 and sum(len(x["anchors"]) for x in evidence.values()) == 22,
            "source tree or evidence census")
    for case in cases:
        uid = case["id"]
        record = records[uid]
        item = data["python_excerpts"][uid]
        require(item == {k: case[k] for k in ("project", "entry", "license")}, uid)
        notice_path = "upstream/" + record["notice"]
        notice = (ROOT / notice_path).read_bytes()
        require(f"[{case['license']}](../{notice_path})" in page, f"notice link for {uid}")
        sources = record["sources"]
        require(len(sources) == (2 if uid in ("U01", "U02") else 1), uid)
        for i, source in enumerate(sources):
            tree = trees[f"{uid}-{i}"]
            require(tree["commit"] == source["revision"] and tree["repo"] == record["repository"] and
                    tree["module_sha256"] == source["module_sha256"] and
                    tree["license_sha256"] == source["license_sha256"] == sha(notice), uid)
            require(source["license_url"] in page and source["source"] in page, f"source link for {uid}")
            source["tree_sha256"] = tree["tree_sha256"]
            if archives:
                anchors = [a for a in evidence[uid]["anchors"].values() if a["source_index"] == i]
                check_archive(archives / (source["revision"] + ".tar.gz"), source, tree, anchors,
                              notice, data["textblob_vendor_notice_sha256"], page)
        for i, (code, info) in enumerate(zip(case["files"], record["variants"], strict=True)):
            require(sha(code.encode()) == info["file_sha256"], f"excerpt bytes for {uid}")
            node = ast.parse(code).body[-1]
            require(isinstance(node, ast.FunctionDef) and node.name == case["entry"], uid)
            if i < len(sources):
                require(info["kind"] == "exact" and info["source_index"] == i and
                        sha(lines(code.encode(), (node.lineno, node.end_lineno))) ==
                        sources[i]["function_sha256"], f"released function for {uid}")
            else:
                require(info["kind"] == "counterfactual_default" and info["source_index"] == 0, uid)
        item.update(notice=notice_path, sources=sources, variants=record["variants"])


def adapters(data):
    cases = load("cases/initial.json") + load("cases/js/cases.json") + load("cases/go_java/cases.json")
    ids = ["emit", "totals", "row", "count", "middle", "ranks"] + [f"C{i:02}" for i in range(7, 51)]
    groups = {**data["python_adapters"], **data["adapters"]}
    require([c["id"] for c in cases] == ids and len(groups) == 15, "adapter census")
    require(sorted(x for g in groups.values() for x in g["ids"]) == sorted(ids), "adapter map")
    for name, group in groups.items():
        for uid in group["ids"]:
            case = cases[ids.index(uid)]
            require(case["project"] == group.get("project", name) and len(case["files"]) == 2 and
                    all(case[k] == group[k] for k in ("version", "license")), f"adapter {uid}")
            if name in data["adapters"]:
                marker = {"go": "encoding/", "commons-csv": "org.apache.commons.csv.",
                          "guava": "com.google.common.", "jackson-databind": "com.fasterxml.jackson."}
                require(all(marker.get(name, f'from "{name}"') in f for f in case["files"]), uid)


def npm(data, cache):
    lock = load("cases/js/package-lock.json")["packages"]
    direct = load("cases/js/package.json")["dependencies"]
    receipt = load("cases/js/receipt.json")
    graphs = load("js_grading/bundles.json")
    grading = load("js_grading/receipt.json")
    require(direct == lock.pop("")["dependencies"] and len(direct) == 7 and len(lock) == 31,
            "npm census")
    require(direct.keys() == graphs.keys() == receipt["dependencies"].keys() == grading["per_package"].keys()
            and grading["cases_sha256"] == receipt["sha256"]["cases.json"], "JS graph coverage")
    data["npm"] = {}
    for key, item in lock.items():
        name = key.removeprefix("node_modules/")
        version, label, url = item["version"], item["license"], item["resolved"]
        algorithm, encoded = item["integrity"].split("-", 1)
        digest = base64.b64decode(encoded, validate=True).hex()
        require(algorithm == "sha512" and len(digest) == 128 and label and
                url == f"https://registry.npmjs.org/{name}/-/{name}-{version}.tgz", name)
        terms = data["npm_notice_overrides"].get(name, ["LICENSE"])
        row = dict(version=version, license=label, url=url, sha512=digest, notices=terms)
        if name in direct:
            group = data["adapters"][name]
            require(group["version"] == direct[name] == version and group["license"] == label and
                    receipt["dependencies"][name] == dict(version=version, license=label), name)
            row["graph_sha256"] = graphs[name]
        data["npm"][name] = row
        if cache:
            path = cache / "_cacache/content-v2/sha512" / digest[:2] / digest[2:4] / digest[4:]
            require(hashlib.sha512(path.read_bytes()).hexdigest() == digest, f"npm bytes for {name}")
            with tarfile.open(path, "r:gz") as archive:
                manifest = json.loads(archive.extractfile("package/package.json").read())
                require((manifest["name"], manifest["version"], manifest["license"]) ==
                        (name, version, label), f"npm manifest for {name}")
                actual = {p.removeprefix("package/") for p in archive.getnames()
                          if re.search("licen[cs]e|notice|copying|copyright", p, re.I)}
                require(actual == set(terms), f"npm notices for {name}")


def go_java(data, jars, go):
    lock = load("cases/go_java/jars.lock.json")
    require(len(lock) == len(data["maven"]) == 7, "JAR census")
    for url, digest in lock.items():
        name, version, filename = url.split("/")[-3:]
        item = data["maven"][name]
        require(item["version"] == version and filename == f"{name}-{version}.jar" and
                url.startswith("https://repo.maven.apache.org/maven2/"), name)
        if name in data["adapters"]:
            group = data["adapters"][name]
            require(group["version"] == version and group["license"] == item["license"], name)
        item.update(url=url, sha256=digest)
        if jars:
            check_file(jars / filename, digest)
            with zipfile.ZipFile(jars / filename) as archive:
                actual = {p.removeprefix("META-INF/") for p in archive.namelist()
                          if "LICENSE" in p or "NOTICE" in p}
                require(actual == set(item["meta_inf"]), f"JAR notices for {name}")
                license_file = "LICENSE" if "LICENSE" in actual else "LICENSE.txt"
                require(b"Apache License" in archive.read("META-INF/" + license_file), name)
    version = data["adapters"]["go"]["version"]
    require(version in data["go_archive"]["url"] and version in
            load("cases/go_java/receipt.json")["runtime"]["go"], "Go version")
    if go:
        check_file(go, data["go_archive"]["sha256"])
        with tarfile.open(go, "r:gz") as archive:
            require(archive.extractfile("go/VERSION").readline().strip().decode() == version and
                    b"The Go Authors" in archive.extractfile("go/LICENSE").read(), "Go release")


def wheels(data, root):
    seen = set()
    for name in ("requirements-macos-arm64.txt", "pydantic-2.5.3.txt", "pydantic-2.6.4.txt"):
        for line in (ROOT / "trees" / name).read_text(encoding="utf-8").splitlines():
            project, version, digest = re.fullmatch(r"([\w.-]+)==([\w.]+) --hash=sha256:([0-9a-f]{64})",
                                                    line).groups()
            normalized = re.sub(r"[-_.]+", "-", project.lower())
            key = normalized + "==" + version
            row = data["wheel_notices"][key]
            require(key not in seen and row["license"] and row["dist_info_sha256"], key)
            row.update(sha256=digest, url=f"https://pypi.org/project/{normalized}/{version}/#files")
            seen.add(key)
            if root:
                base = root / (f"core-{version}" if normalized == "pydantic-core"
                               else "verify-env/lib/python3.11/site-packages")
                directory = base / (project.replace("-", "_") + f"-{version}.dist-info")
                for path, expected in row["dist_info_sha256"].items():
                    check_file(directory / path, expected)
    require(len(seen) == 18 and seen == data["wheel_notices"].keys(), "wheel census")


def runtimes(data):
    tools = data["external_tools"]
    jvm = load("cases/go_java/receipt.json")["runtime"]
    js = load("js_grading/receipt.json")
    require(jvm["python"] == tools["python"]["version"] and
            jvm["javac"] == "javac " + tools["openjdk"]["version"] and
            js["v8"] == tools["v8"]["version"] and js["node"] == tools["node"]["version"] and
            load("cases/js/receipt.json")["node"] == "v" + js["node"], "tool versions")
    freeze, = (n for n in ast.parse((ROOT / "record.py").read_bytes()).body
               if isinstance(n, ast.FunctionDef) and n.name == "freeze")
    require(ast.literal_eval(freeze.args.defaults[-1]) == tools["ollama"]["version"], "Ollama version")
    profiles = {}
    for name, symbol in (("interfaces.py", "MODELS"), ("profiles.py", "PROFILES")):
        node, = (n.value for n in ast.parse((ROOT / name).read_bytes()).body
                 if isinstance(n, ast.Assign) and n.targets[0].id == symbol)
        for key, value in zip(node.keys, node.values, strict=True):
            if key is not None:  # PROFILES begins with **MODELS.
                profiles[ast.literal_eval(key)] = ast.literal_eval(value)
    require(profiles == {k: (m["tag"], m["manifest_sha256"]) for k, m in data["models"].items()},
            "model identity")


def migrations(data):
    page = (ROOT / "distribution/NOTICES.md").read_text(encoding="utf-8")
    records = load("migrations/spec.json")
    require([r["id"] for r in records] == ["M01", "M02", "M03", "M04"], "migration census")
    for r in records:
        uid = r["id"]
        notice = f"migrations/notices/{uid}.txt"
        text = (ROOT / notice).read_bytes() + (b"\n" if uid == "M03" else b"")
        require(f"[{r['terms']}](../{notice})" in page and len(r["versions"]) == 2, uid)
        for entry in r["versions"]:
            url = f"https://github.com/{r['repo']}/blob/{entry['revision']}/{r['license']}"
            require(url in page and sha(text) == entry["license_sha256"], "migration terms "+uid)
    data["additional_pairs"] = records


def audit(args):
    check_file(ROOT / "distribution/inventory.json", INVENTORY)
    data = load("distribution/inventory.json")
    for path, digest in data["sha256"].items():
        check_file(ROOT / path, digest)
    for receipt in ("upstream/verification.json", "cases/js/receipt.json", "cases/go_java/receipt.json"):
        for path, digest in load(receipt)["sha256"].items():
            check_file((ROOT / receipt).parent / path, digest)
    excerpts(data, args.archives)
    migrations(data)
    adapters(data)
    npm(data, args.npm_cache)
    go_java(data, args.jars, args.go_archive)
    wheels(data, args.wheel_env)
    runtimes(data)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", type=Path, help="directory of 12 commit-named .tar.gz files")
    parser.add_argument("--npm-cache", type=Path, help="npm cache containing _cacache")
    parser.add_argument("--jars", type=Path, help="directory of seven pinned Maven JARs")
    parser.add_argument("--go-archive", type=Path, help="Go 1.27.5 darwin-arm64 .tar.gz file")
    parser.add_argument("--wheel-env", type=Path, help="trees work directory with installed wheel notices")
    parser.add_argument("--json", action="store_true", help="print the expanded inventory to stdout")
    args = parser.parse_args()
    try:
        data = audit(args)
    except (ValueError, OSError, KeyError, tarfile.TarError, zipfile.BadZipFile) as exc:
        parser.exit(1, f"Distribution check failed. {exc}\n")
    if args.json:
        print(json.dumps(data, sort_keys=True, indent=2))
    else:
        print("Checked 10 Python notices, 12 releases, 20 variants and 22 evidence references.")
        print("Checked 4 further notices against license digests for 8 releases.")
        print("Checked 6 Python and 44 cross-language adapters, 31 npm packages, 7 JARs, "
              "Go, 18 wheel pins and 3 model identities.")
        optional = [k.replace("_", "-") for k, v in vars(args).items() if isinstance(v, Path)]
        print("External checks covered " + ", ".join(optional) + "." if optional
              else "Checked local metadata only. No external files read.")


if __name__ == "__main__":
    main()
