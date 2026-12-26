"""Link distinct S9 file content to every pinned location used by the receiver check.

Offline by default. --requests prints public connector parameters. --measure
is an optional bounded byte retrieval using only immutable raw GitHub URLs.
Never interpret, import, execute or retain the downloaded text.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.parse import quote

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from history import checked_archive, rows
from records import HERE, Source, decode, file_hash, instant, pin, pretty, render, require, sha, tabulate, wire

RECEIPT = HERE/"evidence/locations.jsonl"
REPLAY = HERE/"evidence/public_replay.json"
PLAN = HERE/"LOCATIONS_PLAN.md"
LIMIT = 512*1024


@dataclass(frozen=True, order=True)
class Location:
    repo: str
    revision: str
    path: str
    slot: int
    content: str
    size: int

    def __post_init__(self):
        require(re.fullmatch("[a-zA-Z0-9_-]+/[a-zA-Z0-9_.-]+", self.repo) and
                self.repo.split("/")[1] not in (".", ".."), "repository")
        require(re.fullmatch("[0-9a-f]{40}", self.revision) and
                re.fullmatch("[0-9a-f]{64}", self.content), "commit or file digest")
        require(self.path.endswith(".py") and "\\" not in self.path and
                all(k not in ("", ".", "..") for k in self.path.split("/")) and
                all(x.isprintable() for x in self.path), "source path")
        require(1 <= self.slot <= 700 and 0 < self.size <= LIMIT, "position or expected size")

    def request(self):
        return dict(repository_full_name=self.repo, ref=self.revision, path=self.path, encoding="base64")

    def key(self):
        return self.slot, sha(self.path.encode()), self.content

    def seal(self):
        return sha(wire(self.request()))

    def url(self):
        return f"https://raw.githubusercontent.com/{self.repo}/{self.revision}/"+quote(self.path, safe="/")


def layout(fixture, expectation):
    # A mismatch is one. No conversion of the expected bytes to a dictionary.
    measured = (int(fixture != expectation["input_sha256"]),
                int(fixture != expectation["legacy_sha256"]))
    require(measured == (int(expectation["earlier_C"]), int(expectation["earlier_L"])),
            "mismatch with the record of two serializers")
    return measured


def catalog(src, archive):
    original = src.obj("Statistics/PublicBodies/sources.json")
    follow = decode(REPLAY.read_bytes())["sources"]
    require(original["s9"] == follow["s9"], "wrong S9 tables")
    for filename, digest in original["s9"].items():
        pin(archive.read("results/"+filename), digest, "S9 "+filename)
    sizes = {}
    for d, attempts in original["receipts"].items():
        a, b = attempts[-1], follow["receipts"][d][-1]
        require(a[1:]==b[1:] and a[1:4] == [0,"200",0] and a[5] and
                instant(a[0]) < instant(b[0]), "first locations")
        sizes[d] = b[4]
    inventory = {r["repo"]:(i, r) for i, r in enumerate(rows(archive, "results/inventory.csv"), 1)}
    expected = {r["uid"]:r for r in src.csv("Statistics/PublicBodies/expected.csv") if r["panel"]=="A"}
    require(len(expected) == 504 and len(inventory) == 700, "eligibility")
    sites = defaultdict(set)
    locations = defaultdict(set)
    lookup = {}
    fixtures = {}
    aliases = {}
    for r in rows(archive, "results/A_fixtures.csv"):
        if r["eligible"] != "True" or r["split"] != "payload":
            continue
        slot, info = inventory[r["repo"]]
        fixture = r["fixture"]
        uid = f"A{slot:03d}-{fixture}"
        e = expected[uid]
        require(info["frame"] == r["frame"] == e["frame"] and e["payload"] == r["payload"]
                and e["rank"] == str(slot), "fixture identity")
        loss = layout(fixture, e)
        require(loss == (int(r["C"]), int(r["L"])) and (slot,fixture) not in fixtures, "S9 losses")
        fixtures[slot,fixture] = loss
    require(len(fixtures) == len(expected), "fixture coverage")
    for site in rows(archive, "results/sites.csv"):
        if site["panel"] != "A":
            continue
        repo = site["repo"]
        slot, info = inventory[repo]
        fixture = site["key"]
        if (slot,fixture) not in fixtures:
            continue
        key = site["file_sha256"]
        require(site["subset"] == "tests" and info["status"] == "ok", "non-test source")
        loc = Location(repo, info["commit"], site["path"], slot, key, sizes[key])
        require(aliases.setdefault((slot,loc.path), key) == key, "content alias")
        locations[key].add(loc)
        sites[loc.key()].add(fixture)
        lookup[loc.key()] = loc
    before, missing = set(), []
    for digest in sorted(locations):
        primary, *copies = sorted(locations[digest])
        before.add(primary.key())
        missing.extend(copies)
    require(len(before) == len(sizes) == 249 and len(missing) == 76 and
            len(sites) == len(lookup) == 325 and set(locations) == set(sizes), "source set")
    require(sum(len(x)>1 for x in locations.values()) == 22, "copied file content")
    content_ids = defaultdict(set)
    for (slot, _, d), matches in sites.items():
        for key in matches:
            content_ids[slot,key].add(d)
    require(set(content_ids) == set(fixtures), "unmapped expected string")
    for (slot, key), hashes in content_ids.items():
        e = expected[f"A{slot:03d}-{key}"]
        require(e["source"] == min(hashes) and int(e["file_count"]) == len(hashes),
                "source provenance in the earlier receiver replay")
    return before, missing, lookup, sites, fixtures


def git_blob(body):
    return hashlib.sha1(b"blob "+str(len(body)).encode()+b"\0"+body, usedforsecurity=False).hexdigest()


def raw_check(location):
    start = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
    try:
        proc = subprocess.run(["/usr/bin/curl", "-q", "--proto", "=https", "--fail", "--silent",
                               "--max-filesize", str(LIMIT), "--connect-timeout", "6", "--max-time", "15",
                               "--write-out", "%{http_code}", location.url()],
                              stdin=subprocess.DEVNULL, env={"PATH":"/usr/bin:/bin"},
                              capture_output=True, timeout=22)
        raw, http = proc.stdout[:-3], proc.stdout[-3:].decode("ascii", "replace")
        record = dict(transport="raw", start=start, status=http, rc=proc.returncode)
        if http == "200" and proc.returncode == 0:
            record.update(size=len(raw), digest=sha(raw), blob=git_blob(raw))
    except subprocess.TimeoutExpired:
        record = dict(transport="raw", start=start, status="timeout", rc=None)
    record.update(end=datetime.now(timezone.utc).isoformat(timespec="milliseconds"))
    return record


def measure(missing, dest):
    require(not dest.exists(), "provide a new path")
    require(len(missing) == 76 and sum(x.size for x in missing) == 2303604, "location scope")
    with dest.open("xb") as target:
        for i, loc in enumerate(missing):
            if i:
                time.sleep(6)
            result = raw_check(loc)
            item = dict(seal=loc.seal(), plan=file_hash(PLAN), attempts=[result])
            target.write(wire(item)+b"\n")
            target.flush()
            os.fsync(target.fileno())
            require(result["status"] not in ("403", "429"), "stop at service limit")


def requests(missing):
    return [dict(seal=t.seal(), expected=t.content, size=t.size, request=t.request(),
                 plan=file_hash(PLAN)) for t in missing]


def verify_receipts(missing, receipt):
    lookup = {}
    records = list(map(decode, receipt.read_bytes().splitlines()))
    require(len(records) == len(missing) and len(set(missing)) == len(missing), "incomplete location ledger")
    prev = None
    blobs = {}
    for r, loc in zip(records, missing, strict=True):
        require(r["seal"] == loc.seal() and r["plan"] == file_hash(PLAN) and
                r["attempts"] and loc.key() not in lookup, "location binding")
        matched = None
        for event in r["attempts"]:
            require(matched is None, "duplicate terminal attempt")
            start, end = instant(event["start"]), instant(event["end"])
            require(start <= end and (prev is None or start >= prev), "attempt clock")
            prev = end
            channel = event["transport"]
            require(channel in ("raw", "github"), "unknown transport")
            if "digest" not in event:
                require(event["status"] not in ("ok", "403", "429"), "unresolved attempt")
                continue
            require(re.fullmatch(r"[0-9a-f]{40}", event["blob"]), "Git blob")
            if channel == "github":
                require(event["blob"] == event["reported"] and event["status"] == "ok", "GitHub blob")
            else:
                require(event["status"] == "200" and event["rc"] == 0, "raw transport")
            require(event["digest"] == loc.content and event["size"] == loc.size, "source change")
            require(blobs.setdefault(loc.content,event["blob"]) == event["blob"], "inconsistent Git blob")
            matched = channel
        lookup[loc.key()] = matched or "missing"
    return lookup


def claims(lookup, sites, fixtures, first, extra):
    index = {}
    for key, loc in lookup.items():
        rank, path, digest = key
        status = "earlier" if key in first else extra[key]
        index[key] = dict(slot=rank, path_sha256=path, commit=loc.revision,
                          file_sha256=digest, bytes=loc.size, location=loc.seal(), route=status,
                          expectations=len(sites[key]), pairs=0, added=0, corrected=0)
    with (HERE/"results/file_pairs.csv").open(encoding="utf8", newline="") as source:
        cases = [r for r in csv.DictReader(source) if r["scope"] == "full"]
    counts = Counter(r["blob"] for r in cases)
    largest = max(counts, key=counts.get)
    partitions = defaultdict(Counter)
    found = set()
    for r in cases:
        key = (int(r["slot"]), r["path_sha256"], r["file_sha256"])
        fixture = r["fixture"]
        require(fixture in sites[key] and (key, fixture) not in found, "paired case")
        found.add((key, fixture))
        require(fixtures[key[0], fixture] == (int(r["compact"]), int(r["legacy"])), "paired layout")
        inc = int(r["file"]) - int(r["payload"])
        measures = dict(pairs=1, added=int(inc>0), corrected=int(inc<0))
        for k, v in measures.items():
            index[key][k] += v
        for scope in ("all", "largest" if r["blob"] == largest else "others"):
            partitions[scope, index[key]["route"]].update(measures)
    require(len(found) == 477 and counts[largest] == 144, "paired cases")
    require(partitions["all","earlier"]["pairs"] == 342 and
            partitions["largest","earlier"]["pairs"] == 37, "earlier coverage")
    scope_rows = [dict(scope=s, route=r, **dict(c)) for (s,r), c in sorted(partitions.items())]
    summary = dict(all_paths=len(index), unique_contents=len(first),
                   route=dict(Counter(r["route"] for r in index.values())),
                   sizes=dict(earlier=sum(lookup[k].size for k in first),
                              other=sum(lookup[k].size for k in extra)),
                   compact_only=sum(k == (0,1) for k in fixtures.values()),
                   legacy_only=sum(k == (1,0) for k in fixtures.values()),
                   both=sum(k == (0,0) for k in fixtures.values()),
                   neither=sum(k == (1,1) for k in fixtures.values()), partitions=scope_rows)
    return [index[k] for k in sorted(index)], summary


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    act = cli.add_mutually_exclusive_group()
    act.add_argument("--requests", action="store_true")
    act.add_argument("--measure", type=Path, help="new JSONL path for an independent transport check")
    act.add_argument("--compare", type=Path, help="separate optional measurement")
    act.add_argument("--write", action="store_true")
    args = cli.parse_args()
    with Source() as src, checked_archive(9) as z:
        first, needed, objects, sites, fixtures = catalog(src,z)
    if args.requests:
        print(json.dumps(requests(needed)))
    elif args.measure:
        measure(needed, args.measure)
    else:
        extra = verify_receipts(needed, args.compare or RECEIPT)
        index, summary = claims(objects, sites, fixtures, first, extra)
        if not args.compare:
            render(HERE/"results/locations.csv", tabulate(index), args.write)
            render(HERE/"results/locations.json", pretty(summary), args.write)
        print(pretty(summary).decode(), end="")
