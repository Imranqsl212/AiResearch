"""Verify the saved static counts offline without importing the scanner or any release."""
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
CUTOFFS = (2020, 2023, 2026)
METRICS = ("common", "aligned", "comparable", "changes", "boolean")
LEVELS = ("any", "defaults", "executable", "full")


def check(ok, where):
    if not ok:
        raise ValueError(f"Receipt mismatch at {where}")


def status(item):
    if item is None:
        return "absent"
    return "too_large" if item["size"] > 4 * 1024**2 else "available"


def summarize():
    pins = (HERE / "selection.json.gz").read_bytes()
    releases = json.loads(gzip.decompress(pins))
    data = gzip.decompress((HERE / "receipts.json.gz").read_bytes())
    saved = json.loads(data)
    check(saved["pin"] == sha256(pins).hexdigest(), "selection")
    check(saved["rule"] == sha256((HERE.parent / "mechanical/rule.py").read_bytes()).hexdigest(), "rule")
    names = [re.sub(r"[._-]+", "-", s.lower()) for row in (HERE / "frame.tsv").read_text().splitlines()
             for s in row.split()[1:]]
    check(len(names) == 96 and set(names) == releases.keys() == saved["packages"].keys(), "frame")
    snapshots, intervals, inventory = Counter(), Counter(), Counter(duplicate_path=0)
    included, pairs, archives, errors = set(), set(), set(), []
    totals = defaultdict(Counter)
    for pkg in sorted(releases):
        picked = releases[pkg]
        receipt = saved["packages"][pkg]
        check(len(picked) == 3 and len(receipt["windows"]) == 2, pkg)
        snapshots.update(map(status, picked))
        hashes = {x["sha256"] for x in picked if status(x) == "available"}
        check(hashes == receipt["archives"].keys(), (pkg, "archives"))
        for h, counts in receipt["archives"].items():
            if h not in archives:
                archives.add(h)
                inventory.update(counts)
        for index, window in enumerate(receipt["windows"]):
            a, b = picked[index:index + 2]
            where = (pkg, CUTOFFS[index], CUTOFFS[index + 1])
            if status(a) == status(b) == "available":
                pair = (a["sha256"], b["sha256"])
                state = "same" if pair[0] == pair[1] else "include"
            else:
                state = status(a) + "-" + status(b)
            check(window["state"] == state, where)
            intervals[state] += 1
            if state != "include":
                continue
            check(pair not in pairs, where)
            pairs.add(pair)
            included.add(pkg)
            c, rows = window["counts"], window["changes"]
            check(c["common"] >= c["aligned"] >= c["comparable"] >= c["changes"] == len(rows), where)
            check(len({(r["path"], r["name"]) for r in rows}) == len(rows), where)
            totals[pkg].update(c)
            for row in rows:
                unit = (*where, row["path"], row["name"])
                changed = list(row["changed"].values())
                check(changed and all(a != b for a, b in changed) and len(row["versions"]) == 2, unit)
                boolean = sum(a[0] == b[0] == "bool" for a, b in changed)
                radix = sum(a[0] == b[0] == "int" and {a[1], b[1]} == {10, 16} for a, b in changed)
                totals[pkg].update(boolean=int(bool(boolean)), parameters=len(changed),
                                   boolean_parameters=boolean, radix_parameters=radix)
                for side, direction in enumerate(("forward", "reverse")):
                    source = row["versions"][side]
                    target = row["versions"][1-side]["target"]
                    offers = source["offers"]
                    if "error" in source:
                        check(not offers, unit)
                        errors.append([*unit, direction, source["error"]])
                    check(len(target) == 3 and all(len(o["target"]) == 3 for o in offers), unit)
                    levels = [bool(offers)] + [any(o["target"][i] == target[i] for o in offers)
                                               for i in range(3)]
                    check(levels == sorted(levels, reverse=True), unit)
                    totals[pkg][direction + "_proposals"] += len(offers)
                    totals[pkg][direction + "_preserved_calls"] += sum(o["recursion"] for o in offers)
                    for label, success in zip(LEVELS, levels):
                        totals[pkg][direction + "_" + label] += success
                        if boolean:
                            totals[pkg]["boolean_" + direction + "_" + label] += success

    def distribution(key):
        positive = {p: c[key] for p, c in totals.items() if c[key]}
        result = {"functions": sum(positive.values()), "packages": len(positive)}
        if key in ("changes", "boolean") or key.endswith("_full"):
            result["by_package"] = positive
        return result

    units = list(METRICS) + [prefix + d + "_" + k for prefix in ("", "boolean_")
                             for d in ("forward", "reverse") for k in LEVELS]
    other = ("parameters", "boolean_parameters", "radix_parameters", "forward_proposals", "reverse_proposals",
             "forward_preserved_calls", "reverse_preserved_calls")
    return dict(selection_sha256=saved["pin"], rule_sha256=saved["rule"],
                receipts_json_sha256=sha256(data).hexdigest(), packages=len(names),
                snapshots=snapshots, archives=len(archives), inventory=inventory,
                intervals=intervals, packages_compared=len(included), errors=errors,
                metrics={key: distribution(key) for key in units},
                counts={key: sum(c[key] for c in totals.values()) for key in other})


if __name__ == "__main__":
    report = summarize()
    check(report == json.loads((HERE / "counts.json").read_bytes()), "saved counts.json")
    print(json.dumps(report, indent=2, sort_keys=True))
