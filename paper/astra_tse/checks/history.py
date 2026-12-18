"""Distinguish locally dated design records from analyses written during or after collection.

The default command checks the delivered files against the saved object list.
An optional Git comparison requires the original local history and reads only
the named commits. Git timestamps are statements in the archive, not attestations.
"""
from argparse import ArgumentParser
import ast
from difflib import unified_diff
from datetime import datetime, timezone
from hashlib import sha1, sha256
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT.parent/"astra_next"
TOP = ROOT.parents[1]
RECORD = ROOT/"reference"/"checkpoints.json"
EARLY = RECORD.parent/"score-before-release.txt"
MIDWAY = RECORD.parent/"sensitivity-before-stop.txt"
MILESTONES = {
    "literal": "a20f73b9ac0f20c64a9aefb6b91c8285c98beec3",
    "rosters": "c09534227cb6e27491d2585a86707683669809c7",
    "calls": "f6ae316a2f69f91bde04126729fb1f2ecd66cbe1",
    "closure": "352e3c88eed000fefc9362020c9506821f005f05",
    "reference": "7f2add772386d7574539f4e7be00d926339ef4be"}
DESIGN = ("binding/protocol.md", "binding/plan.py", "binding/recovery.md",
          "binding/recover_value.py", "binding/switch.md", "binding/switch.py",
          "release_expansion/cases.json", "collect.py", "record.py")
METHODS = ("classify", "project", "metrics", "intervals", "record")
SENSITIVITY = ("strict", "letter", "project", "tally", "endpoint", "aggregate", "contrast")
CALLS = ("runtime_pairs/plan.md", "runtime_pairs/calls.json", "runtime_pairs/results.json")
FINAL = ("binding/closure.json", "binding/results.json", "binding/score.py",
         "binding_sensitivity/results.json", "binding_sensitivity/analysis.py")


def check(ok, what):
    if not ok:
        raise ValueError(f"Archive timeline mismatch for {what}")


def git(*args):
    return subprocess.check_output(["git", "--no-pager", *args], cwd=TOP, timeout=25)


def objects(tag, *paths):
    names = ["paper/astra_next/"+path for path in paths]
    output = git("ls-tree", "-r", "-z", MILESTONES[tag], "--", *names)
    listing = {}
    for part in output.split(b"\0"):
        if part:
            mode, kind, rest = part.decode().split(" ", 2)
            oid, path = rest.split("\t", 1)
            check(kind == "blob" and mode == "100644", path)
            listing[path.removeprefix("paper/astra_next/")] = oid
    return listing


def blob(data):
    return sha1(f"blob {len(data)}\0".encode()+data).hexdigest()


def function_hashes(data, methods=METHODS):
    text = data.decode("utf-8")
    result = {}
    for node in ast.parse(text).body:
        if isinstance(node, ast.FunctionDef) and node.name in methods:
            source = ast.get_source_segment(text, node)
            result[node.name] = sha256(source.encode()).hexdigest()
    check(set(result) == set(methods), "missing function")
    return result


def paths():
    summary = json.loads((ROOT/"results"/"summary.json").read_bytes())
    rosters = []
    later = []
    for name, row in summary["inventory"].items():
        prefix = "binding/runs/"+name+"/"
        rosters.extend([prefix+"freeze.json", prefix+"plan.jsonl.gz"])
        if row["responses"] == row["planned"]:
            records = [prefix+"events.jsonl.gz", prefix+"seal.json"]
        elif row["responses"]:
            records = [prefix+"prefix.jsonl.gz"]
        else:
            records = []
        if "dev" in name:
            rosters.extend(records)
        else:
            later.extend(records)
    return {"literal": ["binding/protocol.md", "binding/runs/dev_t/freeze.json",
                        "binding/runs/dev_t/plan.jsonl.gz"],
            "rosters": list(DESIGN)+rosters, "calls": list(CALLS),
            "closure": list(FINAL)+later}


def snapshot(write=False):
    rows = {}
    previous = None
    for tag, rev in MILESTONES.items():
        raw = git("show", "-s", "--format=%cI", rev)
        date = datetime.fromisoformat(raw.decode().strip()).astimezone(timezone.utc).isoformat()
        if previous is not None:
            git("merge-base", "--is-ancestor", previous, rev)
        rows[tag] = dict(commit=rev, utc=date)
        previous = rev
    required = paths()
    for tag, names in required.items():
        entries = objects(tag, *names)
        check(set(entries) == set(names), tag)
        check(entries == objects("reference", *names), "byte continuity "+tag)
        rows[tag]["files"] = entries
    # Compare the entire runs/ tree, including the absence of release response files.
    expected = {name: oid for name, oid in rows["rosters"]["files"].items()
                if name.startswith("binding/runs/")}
    check(objects("rosters", "binding/runs") == expected, "extra records before release")
    before = git("show", MILESTONES["rosters"]+":paper/astra_next/binding/score.py")
    after = git("show", MILESTONES["reference"]+":paper/astra_next/binding/score.py")
    check(before != after, "reporting rule must be disclosed")
    check(function_hashes(before) == function_hashes(after), "unchanged grading")
    rows["rosters"].update(reporting_file=blob(before), grading_functions=function_hashes(before))
    sensitivity = "paper/astra_next/binding_sensitivity/analysis.py"
    earlier = git("show", MILESTONES["calls"]+":"+sensitivity)
    current = git("show", MILESTONES["reference"]+":"+sensitivity)
    check(b"Need all six release blocks" in earlier, "former requirement")
    check(function_hashes(earlier, SENSITIVITY) == function_hashes(current, SENSITIVITY),
          "unchanged sensitivity scoring")
    rows["calls"]["sensitivity_before_closure"] = blob(earlier)
    rows["calls"]["grading_functions"] = function_hashes(earlier, SENSITIVITY)
    for path, contents in ((EARLY, before), (MIDWAY, earlier)):
        if write:
            path.write_bytes(contents)
        check(path.read_bytes() == contents, path.name)
    return rows


def check_record(rows):
    for tag, commit in MILESTONES.items():
        check(rows[tag]["commit"] == commit, tag)
    for tag, locations in paths().items():
        pins = rows[tag]["files"]
        check(set(locations) == set(pins), tag)
        for name in locations:
            check(blob((STUDY/name).read_bytes()) == pins[name], name)
    source = (STUDY/"binding"/"score.py").read_bytes()
    before = EARLY.read_bytes()
    check(blob(before) == rows["rosters"]["reporting_file"] and
          function_hashes(before) == function_hashes(source), "pre-release definitions")
    check(rows["rosters"]["grading_functions"] == function_hashes(source), "grade definitions")
    check(rows["rosters"]["reporting_file"] != blob(source), "reporting changed")
    interim = MIDWAY.read_bytes()
    latest = (STUDY/"binding_sensitivity"/"analysis.py").read_bytes()
    check(interim != latest and b"Need all six release blocks" in interim and
          blob(interim) == rows["calls"]["sensitivity_before_closure"], "sensitivity baseline")
    check(function_hashes(interim, SENSITIVITY) == rows["calls"]["grading_functions"]
          == function_hashes(latest, SENSITIVITY), "sensitivity definitions")
    inventory = json.loads((ROOT/"results"/"summary.json").read_bytes())["inventory"]
    roles = ["dev", "release"]
    times = {stage: [(datetime.fromisoformat(r["first"]), datetime.fromisoformat(r["last"]))
                     for k, r in inventory.items() if stage in k and r["first"]] for stage in roles}
    epochs = [datetime.fromisoformat(rows[k]["utc"]) for k in MILESTONES]
    a, b, c, d, last = epochs
    check(a < min(t for t, _ in times["dev"]) and max(t for _, t in times["dev"]) < b,
          "fixture window")
    check(b < min(t for t, _ in times["release"]) < c < max(t for _, t in times["release"]) < d <= last,
          "release window")
    return sum(len(r.get("files", {})) for r in rows.values())


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--git", action="store_true", help="also read the original Git objects")
    p.add_argument("--show", action="store_true", help="print both reporting changes offline")
    p.add_argument("--write", action="store_true", help="write the history receipt, requires --git")
    args = p.parse_args()
    if args.write and not args.git:
        p.error("--write needs --git")
    saved = None if args.write else json.loads(RECORD.read_bytes())
    if args.git:
        actual = snapshot(args.write)
        if args.write:
            check_record(actual)
            RECORD.write_text(json.dumps(actual, indent=2, sort_keys=True)+"\n", encoding="utf-8")
            saved = actual
        check(saved == actual, "Git objects")
    count = check_record(saved)
    if args.show:
        for location, target in ((EARLY, "binding/score.py"),
                                 (MIDWAY, "binding_sensitivity/analysis.py")):
            print("".join(unified_diff(location.read_text().splitlines(True),
                                       (STUDY/target).read_text().splitlines(True),
                                       fromfile=location.name, tofile=target)))
    print("Checked", count, "file references and two earlier sources.",
          len(METHODS), "primary and", len(SENSITIVITY), "sensitivity definitions.",
          "Compared original Git objects." if args.git else "Used archived object identifiers.")


if __name__ == "__main__":
    main()
