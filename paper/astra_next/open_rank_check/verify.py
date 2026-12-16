"""Rebuild both BM25 rankings from sealed prompts and local release archives."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import tarfile


BASE = Path(__file__).resolve().parents[1]
INDEX = "trees/tree_index.json"


def _check_digest(data, expected, label):
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch for {label}")


def _locators(wave, index_bytes):
    directory = BASE / "runs" / wave
    seal = json.loads((directory / "seal.json").read_bytes())
    freeze = json.loads((directory / "freeze.json").read_bytes())
    canonical = json.dumps(freeze, sort_keys=True, separators=(",", ":")).encode()
    _check_digest(canonical, seal["freeze"], directory / "freeze.json")
    _check_digest(index_bytes, freeze["sources"][INDEX], INDEX)
    plan = gzip.decompress((directory / "plan.jsonl.gz").read_bytes())
    _check_digest(plan, freeze["plan_sha256"], directory / "plan.jsonl.gz")

    locators = {}
    for line in plan.splitlines():
        row = json.loads(line)
        meta = row["meta"]
        if meta["mode"] != "locate":
            continue
        revision = f"{meta['uid']}-{meta['revision']}"
        key = revision, meta["order"]
        _, behavior, heading, *entries, _ = row["prompt"].splitlines()
        if heading != "All Python files in the package:" or not entries or key in locators:
            raise ValueError(f"Unexpected locator in {wave} for {key}")
        paths = tuple(entry.split(" ", 1)[1] for entry in entries)
        if len(set(paths)) != len(paths):
            raise ValueError(f"Duplicate path in {wave} for {key}")
        locators[key] = (behavior, paths)
    return locators


def _release(root, tree, paths):
    """Hash every regular file and keep only the displayed documents in memory."""
    archive = root / (tree["commit"] + ".tar.gz")
    hashes, source = {}, {}
    with tarfile.open(archive, "r:gz") as stream:
        for member in stream:
            if not member.isfile():
                continue
            path = member.name.split("/", 1)[1]
            if path in hashes:
                raise ValueError(f"Duplicate member {path} in {archive}")
            data = stream.extractfile(member).read()
            hashes[path] = sha256(data).hexdigest()
            if path in paths:
                source[path] = data.decode("utf-8", errors="replace")
    manifest = "".join(f"{hashes[p]}  {p}\n" for p in sorted(hashes))
    _check_digest(manifest.encode(), tree["tree_sha256"], archive)
    if set(source) != set(paths) or tree["path"] not in source:
        raise ValueError(f"Missing locator or target path in {archive}")
    return source


def _tokens(text):
    spaced = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", text)
    return [word.lower() for word in re.findall(r"[A-Za-z0-9]+", spaced)]


def _scores(query, documents):
    terms = dict.fromkeys(_tokens(query))
    counts = {p: Counter(_tokens(doc)) for p, doc in documents.items()}
    n = len(counts)
    lengths = {p: sum(c.values()) for p, c in counts.items()}
    mean = sum(lengths.values()) / n
    scores = dict.fromkeys(counts, 0.0)
    for term in terms:
        hits = {p: c[term] for p, c in counts.items() if term in c}
        f = len(hits)
        weight = math.log(1 + (n - f + 0.5) / (f + 0.5))
        for path, t in hits.items():
            norm = 1.2 * (0.25 + 0.75 * lengths[path] / mean)
            scores[path] += weight * 2.2 * t / (t + norm)
    return {p: round(s, 12) for p, s in scores.items()}


def _positions(scores, target, asc, desc):
    value = scores[target]
    return {
        "best": 1 + sum(s > value for s in scores.values()),
        "worst": sum(s >= value for s in scores.values()),
        "total": len(scores),
        "asc": 1 + sorted(asc, key=scores.get, reverse=True).index(target),
        "desc": 1 + sorted(desc, key=scores.get, reverse=True).index(target),
    }


def rank(root):
    """Return method -> revision -> one-based target ranks and document count."""
    data = (BASE / INDEX).read_bytes()
    trees = json.loads(data)
    prompts = _locators("modules_t", data)
    if prompts != _locators("modules_g", data) or len(prompts) != 22 or len(trees) != 12:
        raise ValueError("Expected matching plans with 22 locators for 12 revisions")
    ranks = {"paths": {}, "source": {}}
    for revision, tree in sorted(trees.items()):
        query, asc = prompts.pop((revision, "asc"))
        desc = asc[::-1]
        if len(asc) > 1 and prompts.pop((revision, "desc")) != (query, desc):
            raise ValueError(f"Conflicting locator orders for {revision}")
        sources = _release(Path(root), tree, asc)
        for method in ranks:
            docs = {p: p if method == "paths" else p + "\n" + sources[p] for p in asc}
            scores = _scores(query, docs)
            ranks[method][revision] = _positions(scores, tree["path"], asc, desc)
    if prompts:
        raise ValueError(f"Unexpected locators {list(prompts)}")
    return ranks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", type=Path, required=True)
    parser.add_argument("--compare", type=Path, help="JSON report with a ranks field")
    args = parser.parse_args()
    result = rank(args.archives)
    if args.compare:
        with args.compare.open(encoding="utf-8") as report:
            expected = json.load(report)["ranks"]
        if json.dumps(result, sort_keys=True) != json.dumps(expected, sort_keys=True):
            raise SystemExit(f"Rank mismatch against {args.compare}")
    print(json.dumps({"ranks": result}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
