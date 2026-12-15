"""Index 50 authored adapter cases. First example only is visible."""
from collections import Counter
from pathlib import Path
import json
from .record import ROOT, check, digest, dump

SOURCES = ["cases/initial.json", "cases/js/cases.json", "cases/go_java/cases.json"]
ORIGINAL = ["emit", "totals", "row", "count", "middle", "ranks"]


def load(root=ROOT):
    cases = {}
    for name in SOURCES:
        for item in json.loads((root/name).read_bytes()):
            key = item["id"]
            check(key not in cases, "duplicate case")
            check(len(item["files"]) == len(set(item["files"])) == len(set(item["contracts"])) == 2, key)
            tests = item["examples"]
            check(len(tests) >= 5 and len({dump(e["input"]) for e in tests}) == len(tests), key)
            check(all(len(e["outputs"]) == 2 for e in tests), key)
            mask = [dump(e["outputs"][0]) != dump(e["outputs"][1]) for e in tests]
            check(mask[0] and any(mask[1:]), "insufficient diagnostic or hidden separation")
            cases[key] = item
    check(list(cases)==ORIGINAL+[f"C{i:02d}" for i in range(7,51)], "case census")
    check(len({item["project"] for item in cases.values()}) == 15, "lineage count")
    return cases


def verify():
    cases = load()
    for path in ("js", "go_java"):
        src = ROOT/"cases"/path
        receipt = json.loads((src/"receipt.json").read_bytes())
        for name, sha in receipt["sha256"].items():
            check(digest((src/name).read_bytes()) == sha, "stale reference verification " + name)
    stats = {}
    for label, group in (("original", list(cases.values())[:6]), ("added", list(cases.values())[6:])):
        hidden = [e for c in group for e in c["examples"][1:]]
        stats[label] = dict(tasks=len(group), lineages=len({c["project"] for c in group}),
                            languages=dict(Counter(c["language"] for c in group)),
                            additional=len(hidden),
                            separating=sum(dump(e["outputs"][0]) != dump(e["outputs"][1]) for e in hidden))
    return stats


if __name__ == "__main__":
    print(verify())
