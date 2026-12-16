"""Derive repository namespace proxies from distribution metadata only."""
import argparse
from collections import defaultdict
from email.parser import BytesHeaderParser
from io import BytesIO
import json
from pathlib import Path
import re
import tarfile

from ..record import check, create
from ..release_defaults import archive
from .acquire import HERE, endpoints, load

SAVE = HERE / "owner_groups.json"
REPO = re.compile(
    r"https?://(?:www\.)?((?:github\.com|gitlab\.com|bitbucket\.org)/"
    r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)", re.IGNORECASE
)


def repositories(raw):
    urls = set()
    metadata = BytesHeaderParser().parsebytes(raw)
    for key, field in metadata.items():
        if key.lower() not in ("home-page", "project-url", "download-url"):
            continue
        for path in REPO.findall(str(field)):
            path = path.lower().removesuffix(".git")
            if path.split("/")[1] != "sponsors":
                urls.add(path)
    return sorted(urls)


def metadata(raw):
    found = []
    with tarfile.open(fileobj=BytesIO(raw), mode="r|gz") as stream:
        for m in stream:
            if m.isfile() and m.name.count("/") == 1 and m.name.endswith("/PKG-INFO"):
                check(m.size <= 2*1024**2, "metadata too large")
                found.append(repositories(stream.extractfile(m).read()))
    check(len(found) == 1, "missing or ambiguous metadata")
    return found[0]


def proxy(old, new):
    labels = {x.rsplit("/", 1)[0] for x in new or old}
    check(len(labels) == 1, "missing or ambiguous namespace")
    return next(iter(labels))


def collect(cases, cache, existing=None):
    frame = load()
    data = {}
    for case in cases:
        project = case["project"]
        pair = []
        for pin in endpoints(frame[project]):
            dest = cache
            if existing and (existing / (pin["sha256"] + ".tar.gz")).exists():
                dest = existing
            pair.append(metadata(archive.pinned_bytes(pin, dest)))
        old, new = pair
        data[case["id"]] = dict(project=project, owner=proxy(old, new), old=old, new=new)
    return data


def groups(cases, data):
    result = defaultdict(list)
    check({x["id"] for x in cases} == data.keys(), "incomplete namespace file")
    for case in cases:
        row = data[case["id"]]
        check(case["project"] == row["project"], "wrong project")
        check(row["owner"] == proxy(row["old"], row["new"]), "owner mismatch")
        result[row["owner"]].append(case["project"])
    return dict(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, nargs="?")
    parser.add_argument("--existing", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    cases = json.loads((HERE / "cases.json").read_bytes())
    if args.cache:
        rebuilt = collect(cases, args.cache, args.existing)
        if args.write:
            create(SAVE, json.dumps(rebuilt, indent=2) + "\n")
        check(rebuilt == json.loads(SAVE.read_bytes()), "namespace extraction changed")
    else:
        check(not args.write, "archive cache required")
    data = json.loads(SAVE.read_bytes())
    for subset in [cases, cases[:60]]:
        table = groups(subset, {row["id"]: data[row["id"]] for row in subset})
        print(len(subset), "cases,", len(table), "proxies,", {k:v for k,v in table.items() if len(v)>1})


if __name__ == "__main__":
    main()
