"""Keep the early profiles and two JSON samples out of XQ6EU.

A separate analysis of archived fixture loss columns and their group labels.
Do not extract or import any sampled project. The S5 and S9 data represent
different populations of fixtures, selection rules and observation times.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
import gzip
import io
import json
from math import lcm
from pathlib import Path
import posixpath
from random import Random
import re
import sys
from zipfile import ZipFile

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from legacy import anonymous, headline, other_row_order
from records import (HERE, INTENT, S8, S8_SHA, S9, S9_SHA, Source, decode, file_hash,
                     instant, members, pin, pretty, render, require, sha, tabulate)

OUT = INTENT / "output"
ARCHIVES = {
    1: (OUT / "S1_File.zip", "9875a96517fbd90f4780e9d8889f757dce028aadf9ed77c7a3a49eb53fd44e99"),
    2: (OUT / "Combined/S2_File.zip", "e476276bc2637ba77bc1b38d010890c4e48df16764de4c04f31c4678efb3d7f3"),
    3: (OUT / "Combined/S3_File.zip", "588910ff334736c27e94545f250d83a80dc93962d291f2ca0f2e1d4437aff14e"),
    4: (OUT / "Combined/S4_File.zip", "9430ddcd118cd2ca78d85f567f7b6680c806fc1b624b5a714e56077426cd31aa"),
    5: (OUT / "Extended/S5_File.zip", "f7c9057898569db9c8a614bd729c3bd19c1205e83c4b5f5d41d9f60fe88e54f7"),
    6: (OUT / "Expanded/S6_File.zip", "1921c73c210bf37f7aece985ba86d6e6fd7118a12da26c8931083ba1927f10fc"),
    8: (S8, S8_SHA),
    9: (S9, S9_SHA)
}
GITHUB = "paper/caller_study/revision/github_sample/"
RESULTS = HERE / "results"


def checked_archive(number):
    path, checksum = ARCHIVES[number]
    require(file_hash(path) == checksum, f"S{number} archive SHA-256")
    return ZipFile(path)


def rows(archive, name):
    with archive.open(name) as raw, io.TextIOWrapper(raw, encoding="utf8", newline="") as f:
        yield from csv.DictReader(f)


def expect(r, **values):
    for key, value in values.items():
        item = r[key]
        if type(value) is F:
            ok = abs(F(str(item))-value) <= F(1, 10**8)
        else:
            ok = str(item) == str(value)
        require(ok, f"saved {key}={item} vs {value}")


def old_interval(projects):
    """These earlier protocols use choices, whereas XQ6EU uses randrange."""
    vals = [projects[repo] for repo in sorted(projects)]
    scale = lcm(*(v.denominator for v in vals))
    units = [int(v*scale) for v in vals]
    n = len(units)
    rng = Random(20261222)
    draws = sorted(sum(rng.choices(units, k=n)) for _ in range(10000))
    return [F(draws[idx], n*scale) for idx in (249, 9749)]


def rounded(value):
    return round(float(value), 8)


def payloads(scores):
    """Hold out the entire normalized payload before fitting the two-encoder rule."""
    projects = defaultdict(dict)
    for r in scores:
        repo = r["repo"]
        require(r["fixture"] not in projects[repo], "duplicate fixture " + repo)
        require(all(re.fullmatch("[0-9a-f]{64}", r[k]) for k in ("fixture", "payload")), "content ID")
        require(all(r[k] in ("0", "1") for k in ("C", "L")) and int(r["occurrences"]) > 0,
                "binary loss or multiplicity")
        projects[repo][r["fixture"]] = r
    output = {}
    for repo, data in projects.items():
        groups = {r["payload"] for r in data.values()}
        eligible = len(groups) >= 2
        stats = Counter()
        for r in data.values():
            training = [q for q in data.values() if q["payload"] != r["payload"]]
            l, c = (sum(int(q[k]) for q in training) for k in ("L", "C"))
            rule = "L" if l < c else "C"
            local, fixed = int(r[rule]), int(r["C"])
            expect(r, choice=rule, train_L_errors=l, train_C_errors=c, adaptive=local, tie=int(l == c))
            if "training" in r:
                expect(r, training=len(training))
            if "eligible" in r:
                expect(r, eligible=eligible)
            stats.update(dict(compact=fixed, selected=local, gain=int(local < fixed), loss=int(local > fixed)))
        if eligible:
            output[repo] = dict(stats, n=len(data), groups=len(groups))
    return output


def headline_fixture(label, facts, expected):
    effects = {repo: F(100*(r["compact"]-r["selected"]), r["n"]) for repo, r in facts.items()}
    n = len(facts)
    total = sum(x["n"] for x in facts.values())
    lo, hi = old_interval(effects)
    def risk(name):
        return sum(F(100*x[name], x["n"]) for x in facts.values())/n
    summary = dict(projects=n, unique=total, C_pct=risk("compact"), adaptive_pct=risk("selected"),
                   mean_reduction_pp=sum(effects.values())/n, q025_pp=lo, q975_pp=hi)
    expect(expected, **summary)
    return dict(series=label, **{k: rounded(v) if type(v) is F else v for k, v in summary.items()},
                gains=sum(x["gain"] for x in facts.values()), losses=sum(x["loss"] for x in facts.values()),
                wins=sum(v > 0 for v in effects.values()), ties=sum(v == 0 for v in effects.values()),
                defeats=sum(v < 0 for v in effects.values()))


def extension(f):
    manifest = f.read("S5/SHA256SUMS").decode().splitlines()
    index = {}
    for line in manifest:
        h, path = line.split("  ", 1)
        require(path not in index, "S5 repeat")
        pin(f.read("S5/"+path), h, path)
        index[path] = h
    require(len(f.namelist()) == len(index)+1, "S5 inventory")
    part = "S5/Statistics/external/"
    data = decode(f.read(part+"summary.json"))
    roster = list(rows(f, part+"inventory.csv"))
    require(len(roster) == len({r["repo"] for r in roster}) == data["project_count"] == 14, "S5 projects")
    for r in roster:
        require(r["tag"] and re.fullmatch(r"[a-f0-9]{40}", r["commit"]) and
                all(re.fullmatch(r"[a-f0-9]{64}", r[k]) for k in ("archive_sha256", "sources_sha256")), "S5 pins")
    fixtures = list(rows(f, part+"A_scores.csv"))
    facts = payloads(fixtures)
    for r in rows(f, part+"A_projects.csv"):
        expect(r, eligible=r["repo"] in facts)
        if r["repo"] in facts:
            x = facts[r["repo"]]
            expect(r, n=x["n"], groups=x["groups"], gained=x["gain"], lost=x["loss"],
                   adaptive_errors=x["selected"], C_errors=x["compact"])
    b = list(rows(f, part+"B_scores.csv"))
    require(len(fixtures) == data["A_before_filter"] and len(b) == data["B"]["n"], "S5 denominators")
    for k in ("byte_diff", "decoded_diff"):
        expect(data["B"], **{k: sum(int(r[k]) for r in b)})
    extra = dict(projects=len(roster), files=sum(int(r["files"]) for r in roster),
                 parse_failures=sum(int(r["files_parse_failed"]) for r in roster), A_before=len(fixtures),
                 B_inputs=len(b), B_changed=data["B"]["byte_diff"], B_decoded_changed=data["B"]["decoded_diff"],
                 inventory_sha256=sha(f.read(part+"inventory.csv")))
    return headline_fixture("S5 released packages", facts, data["A"]), extra


def evidence(f, interim, root=None):
    members(f, "SHA256SUMS")
    members(interim, "SHA256SUMS")
    names = set(f.namelist())
    require(len(names) == len(f.namelist()), "duplicate S9 name")
    prefix = [n for n in interim.namelist() if n.startswith("inputs/")]
    for name in prefix:
        new = "inputs/interim-373.json" if name == "inputs/cutoff.json" else name
        require(interim.read(name) == f.read(new), "changed S6 input " + name)
    require(len([n for n in prefix if n.startswith("inputs/facts/")]) == 373, "interim coverage")
    extraction = decode(f.read("inputs/extraction.json"))
    for k, digest in extraction["sha256"].items():
        path = "inputs/roster.csv" if k == "roster.csv" else posixpath.normpath(GITHUB+k)
        pin(f.read(path), digest, "extraction " + k)
    for line in f.read("inputs/lock.sha").decode().splitlines():
        digest, path = line.split("  ", 1)
        pin(f.read(path), digest, "early lock " + path)
    roster = list(rows(f, "inputs/roster.csv"))
    inv = list(rows(f, "results/inventory.csv"))
    timeline = decode(f.read("results/timeline.json"))
    require(len({r["repo_id"] for r in roster}) == len({r["repo"].lower() for r in roster}) ==
            len(roster) == len(inv) == 700, "roster coverage")
    require(sum(instant(r["finished"]) <= instant(timeline["posted"]) for r in inv) == 373,
            "public posting chronology")
    all_ids = {r["repo_id"]: r for r in inv}
    commits = {}
    saved = []
    requests = list(rows(f, "results/attempts.csv"))
    logged = {(t["repo"], int(t["attempt"])): t for t in requests}
    require(len(logged) == len(requests), "repeat download index")
    for selection, record in zip(roster, inv, strict=True):
        rid = selection["repo_id"]
        filename = "inputs/facts/"+rid+".json.gz"
        raw = f.read(filename)
        if root:
            require((root/"facts"/(rid+".json.gz")).read_bytes() == raw, "author evidence " + rid)
        fact = decode(gzip.decompress(raw))
        require(fact["row"] == selection and fact["status"] == record["status"]
                and instant(fact["started"]) <= instant(fact["finished"]), "fact " + rid)
        expect(record, repo=selection["repo"], frame=selection["frame"], attempts=len(fact["attempts"]),
               repo_id=rid, started=fact["started"], finished=fact["finished"])
        prior_time = instant(fact["started"])
        for n, item in enumerate(fact["attempts"], 1):
            entry = logged.pop((record["repo"], n))
            require(prior_time <= instant(item["utc"]) <= instant(fact["finished"]), "attempt timestamp")
            prior_time = instant(item["utc"])
            expect(entry, frame=selection["frame"], **item)
            require(all(not v for k, v in entry.items() if k not in {*item, "repo", "frame", "attempt"}),
                    "unmatched attempt detail")
        if fact["status"] == "ok":
            commit = fact["commit"]
            require(re.fullmatch("[0-9a-f]{40}", commit) and commit not in commits
                    and fact["facts"]["commit"] == commit and re.fullmatch("[a-f0-9]{64}", fact["archive_sha256"]),
                    "duplicate or malformed commit")
            # This earlier study explicitly escapes non-ASCII in its digest.
            canonical = json.dumps(fact["facts"], sort_keys=True, separators=(",", ":"),
                                   ensure_ascii=True, allow_nan=False).encode("ascii")
            pin(canonical, fact["facts_sha256"], "facts " + rid)
            expect(record, commit=commit, facts_sha256=fact["facts_sha256"], archive_sha256=fact["archive_sha256"])
            commits[commit] = rid
        elif fact["status"] == "duplicate_commit":
            prior = str(fact["duplicate_of"])
            require(prior in all_ids and commits[fact["commit"]] == prior and record["duplicate_of"] == prior,
                    "duplicate commit not accounted for")
        saved.append(fact.get("previous_uncommitted_attempts", 0))
    statuses = Counter(x["status"] for x in inv)
    cap = sum(int(x["at_byte_cap"]) for x in inv)
    attempts = sum(int(x["attempts"]) for x in inv)
    s = decode(f.read("results/summary.json"))
    require(statuses == s["status"] and cap == s["at_byte_cap"] and
            attempts == len(requests) and not logged, "coverage counts")
    report = dict(prefix_files=len(prefix), selection=len(roster), unique_owners=len({r["repo"].split("/")[0].lower()
                  for r in roster}), roster_sha256=sha(f.read("inputs/roster.csv")), unique_scans=len(commits),
                  statuses=dict(statuses), attempts=attempts, earlier_attempts_count_only=sum(saved), byte_cap=cap,
                  http_statuses=dict(Counter(t["http"] for t in requests)),
                  incomplete_transfers=sum(t["incomplete_at_cap"] == "True" for t in requests),
                  at_cap_transient=sum(x["status"] == "transient" and int(x["at_byte_cap"]) for x in inv),
                  parse_failures=sum(int(r[k] or 0) for r in inv for k in ("tests_parse_failures", "other_parse_failures")),
                  timing=timeline, prefix_last=inv[372]["finished"], following_first=inv[373]["started"],
                  repeated_test_blobs=sum(1 for _ in rows(f, "results/shared_test_blobs.csv")),
                  extraction_pins=len(extraction["sha256"]))
    return inv, s, report


def repository_studies(f, interim, root=None):
    raw, s, report = evidence(f, interim, root)
    prefix = {r["repo"] for r in raw[:373]}
    eligible = {r["repo"] for r in raw if r["status"] == "ok"}
    source = {r["repo"]: r for r in raw}
    rows_by_frame = defaultdict(list)
    for r in rows(f, "results/A_fixtures.csv"):
        if r["split"] == "payload":
            require(r["repo"] in eligible and r["frame"] == source[r["repo"]]["frame"], "foreign fixture")
            rows_by_frame[r["frame"]].append(r)
    data = {k: payloads(v) for k, v in rows_by_frame.items()}
    for r in rows(f, "results/A_projects.csv"):
        if r["split"] != "payload":
            continue
        item = data[r["frame"]].get(r["repo"])
        expect(r, eligible=bool(item))
        if item:
            expect(r, n=item["n"], groups=item["groups"], gained=item["gain"], lost=item["loss"],
                   adaptive_errors=item["selected"], C_errors=item["compact"])
    project_rows = [headline_fixture(f"S9 frame {frame}", data[frame], s["frames"][frame]["A"])
                    for frame in "RET"]
    continuation = {x["scope"]: x for x in rows(f, "results/continuation.csv") if x["condition"] == "original"}
    for earlier, scope in ((True, "first_E"), (False, "later_E")):
        keep = {k: v for k, v in data["E"].items() if (k in prefix) == earlier}
        a = headline_fixture("S9 "+scope, keep, continuation[scope])
        expect(continuation[scope], gains=a["gains"], losses=a["losses"])
        if earlier:
            require(a == headline_fixture("S9 first_E", keep,
                    decode(interim.read("results/summary.json"))["frames"]["E"]["A"]), "S6 continuity")
        project_rows.append(a)
    splits = list(rows(f, "results/matched_file_projects.csv"))
    file_contrast = {r["repo"]: F(100*(int(r["compact"])-int(r["file"])), int(r["n"])) for r in splits}
    lo, hi = old_interval(file_contrast)
    file_case = dict(projects=len(splits), fixtures=sum(int(r["n"]) for r in splits),
                     reduction_pp=sum(file_contrast.values())/len(splits))
    expect(s["frames"]["E"]["A"]["sensitivity"]["file"], **file_case)
    file_case["reduction_pp"] = rounded(file_case["reduction_pp"])
    file_case.update(low_pp=rounded(lo), high_pp=rounded(hi))
    report["file"] = file_case
    report["E_attrition"] = s["frames"]["E"]["A"]["attrition"]
    report["frames"] = {frame: dict(scheduled=sum(r["frame"] == frame for r in raw),
                  scanned=sum(r["frame"] == frame and r["status"] == "ok" for r in raw))
                  for frame in "RET"}
    return report, project_rows


def run(root=None):
    with Source() as src:
        previous = headline(src)
        anonymous_counts, sheet = anonymous(src)
        order = other_row_order(src)
    with checked_archive(5) as ext:
        a, json_sample = extension(ext)
    with checked_archive(6) as interim, checked_archive(9) as expanded:
        github, comparisons = repository_studies(expanded, interim, root)
    result = dict(prior_letter=previous, check_7b=anonymous_counts, separate_display=order,
                  extension=json_sample, repository_sample=github)
    return result, sheet, [a, *comparisons]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--author-continuation", type=Path, help="optional local raw GitHub collection")
    ap.add_argument("--results", type=Path, default=RESULTS)
    args = ap.parse_args()
    result, sheet, comparisons = run(args.author_continuation)
    render(args.results / "history.json", pretty(result), args.write)
    render(args.results / "anonymous.csv", tabulate(sheet), args.write)
    render(args.results / "fixtures.csv", tabulate(comparisons), args.write)
    print("Earlier samples checked independently. No prior record enters H1.")
    for a in comparisons:
        print(a["series"], a["projects"], a["unique"], a["mean_reduction_pp"], a["q025_pp"], a["q975_pp"])
    print("Matched file analysis", result["repository_sample"]["file"])


if __name__ == "__main__":
    main()
