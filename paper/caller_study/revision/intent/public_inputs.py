"""Recheck recorded public JSON literals against their S9 digests.

The optional collection step reads pinned public Python files as data only.
It retains compact JSON in a private work folder. Publication copies use only
the digests of the inputs and the measured HTTP request bodies.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import time
from urllib.parse import quote
import warnings

from .stats import check

LIMIT = 512 * 1024


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def digest(b):
    return sha256(b).hexdigest()


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def lines(path):
    with path.open("r", encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def identify(root):
    inventory = {r["repo"]: (i, r) for i, r in enumerate(lines(root/"inventory.csv"), 1)}
    check(len(inventory) == 700, "S9 inventory")
    base = {(r["repo"], r["fixture"]): r for r in lines(root/"A_fixtures.csv")
            if r["split"] == "payload" and r["eligible"] == "True"}
    check(len(base) == 504 and len({repo for repo, _ in base}) == 85, "eligible projects")
    cases = {}
    sources = defaultdict(set)
    paths = set()
    targets = defaultdict(set)
    for panel in ("A", "B"):
        for s in lines(root/"sites.csv"):
            if s["panel"] != panel:
                continue
            repo, key, path, h = (s[k] for k in ("repo", "key", "path", "file_sha256"))
            src = repo, path, h
            if panel == "A":
                if (repo, key) not in base:
                    continue
                paths.add(src)
            elif src not in paths:
                continue
            rank, row = inventory[repo]
            commit = row["commit"]
            check(row["status"] == "ok" and row["frame"] == s["frame"] and
                  s["subset"] == "tests", "eligible source")
            check(re.fullmatch(r"[a-zA-Z0-9_-]+/[a-zA-Z0-9_.-]+", repo)
                  and re.fullmatch("[a-f0-9]{40}", commit)
                  and re.fullmatch("[a-f0-9]{64}", h) and re.fullmatch("[a-f0-9]{64}", key),
                  "source identity")
            check(path.endswith(".py") and all(part not in ("", ".", "..") for part in path.split("/"))
                  and "\\" not in path and not any(ord(x) < 32 for x in path), "source path")
            sources[h].add((repo, commit, path))
            uid = f"{panel}{rank:03d}-{key}"
            cases.setdefault(uid, (panel, rank, s["frame"], repo, key))
            targets[h].add((uid, int(s["line"]), int(s["col"])))
    check(len(sources) == 249 and len(paths) == 325, "source grouping")
    check(Counter(c[0] for c in cases.values()) == {"A":504, "B":79}, "co-located cases")
    return cases, sources, targets


def requested(sources, wanted):
    """Exactly one GET, with no local curl configuration or redirects."""
    repo, commit, path = sorted(sources)[wanted]
    url = "https://raw.githubusercontent.com/" + repo + "/" + commit + "/" + quote(path, safe="/")
    p = subprocess.run(["curl","-q","--proto","=https","--fail","--max-filesize",str(LIMIT),
                        "--silent","--max-time","15","--connect-timeout","6",
                        "--write-out","%{http_code}",url],
                       capture_output=True, timeout=22, check=False)
    status = p.stdout[-3:].decode("ascii", "replace")
    body = p.stdout[:-3]
    return status, p.returncode, body


def extract(body, nodes):
    """Read positions only. Check value hashes from the earlier extraction."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tree = ast.parse(body)
    slots = defaultdict(list)
    for u, line, column in nodes:
        slots[line,column].append(u)
    values = {}
    for node in ast.walk(tree):
        loc = getattr(node, "lineno", -1), getattr(node, "col_offset", -1)
        for u in slots.get(loc, ()):
            if u[0] == "A":
                if not isinstance(node, ast.Constant) or not isinstance(node.value, (str,bytes)):
                    continue
                expected = node.value.encode() if isinstance(node.value,str) else node.value
                if digest(expected) != u[5:]:
                    continue
                x = json.loads(expected.decode())
            else:
                if not isinstance(node,(ast.Dict, ast.List)):
                    continue
                x = ast.literal_eval(node)
                if digest(compact(x)) != u[5:]:
                    continue
            check(type(x) in (list,dict), "JSON container")
            data = compact(x)
            check(len(data) < 65536, "payload too large")
            check(values.setdefault(u,data) == data, "inconsistent duplicate")
    check(set(values) == {u for u, _, _ in nodes}, "could not recover all stored inputs")
    return {u: json.loads(b) for u,b in values.items()}


def raw(item):
    # Preserve object order in values.
    return json.dumps(item,ensure_ascii=True,allow_nan=False,separators=(",",":")).encode()


def fetch(h, nodes, locations, path):
    records = []
    recovered = {}
    for i in range(len(locations)):
        for retry in range(2):
            at = stamp()
            status, rc, body = requested(locations, i)
            match = rc == 0 and status == "200" and len(body) <= LIMIT and digest(body) == h
            records.append([at, i, status, rc, len(body), match])
            if match:
                recovered = extract(body, nodes)
                break
            if status in ("403", "429"):
                raise RuntimeError("Service limit. Stop the public check.")
            if status not in ("000", "502", "503", "504") or retry:
                break
            time.sleep(8)
        if recovered:
            break
        time.sleep(2)
    # No source files or original body strings persist.
    document = {"sha256":h,"attempts":records,"values":recovered}
    buf = raw(document)
    with path.open("xb") as f:
        f.write(buf)


def collect(root, out, guard=None, limit=None):
    cases, sources, targets = identify(root)
    out.mkdir(parents=True,exist_ok=True,mode=0o700)
    ok = tasks = 0
    for i,h in enumerate(sorted(sources),1):
        path = out/(h+".json")
        if not path.exists():
            if guard:
                from .resources import ready, slot
                with slot(guard):
                    ready(guard,"httpx-public")
                    fetch(h,targets[h],sources[h],path)
            else:
                if tasks:
                    time.sleep(6)
                fetch(h,targets[h],sources[h],path)
            tasks += 1
        obj = json.loads(path.read_bytes())
        check(obj["sha256"] == h,"record identity")
        ok += bool(obj["values"])
        if i%25 == 0 or i == len(sources) or ok < i or tasks == limit:
            print(i, "of", len(sources), "matched", ok, "locations with different bytes kept separate", flush=True)
        if tasks == limit:
            return


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("s9",type=Path)
    p.add_argument("work",type=Path)
    p.add_argument("--guard",type=Path)
    p.add_argument("--limit",type=int)
    args=p.parse_args()
    collect(args.s9,args.work,args.guard,args.limit)
