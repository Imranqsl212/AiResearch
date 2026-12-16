"""Reconcile the historical source screen, the selected frame and prompt coverage."""
from collections import Counter
from datetime import datetime, timezone
import gzip
import json

from paper.astra_next.record import obj_hash
from .archive import SIDS, SOURCE, check, read

CAP_MIB = 4
YEARS = (2020, 2023, 2026)


def packed(name):
    return json.loads(gzip.decompress((SOURCE / name).read_bytes()))


def audit(frame):
    original = packed("release_defaults/selection.json.gz")
    extra = packed("release_expansion/extra.json.gz")
    screen = packed("release_expansion/screen.json.gz")
    roster = read("release_expansion/cases.json")
    check(not original.keys() & extra.keys() and set(original) | set(extra) == set(screen), "frames")
    totals = Counter(frame=len(screen), first_list=len(original), second_list=len(extra), cap=CAP_MIB)
    eligible = {}
    for project, versions in (original | extra).items():
        candidates = []
        for version, cutoff in zip(versions, YEARS, strict=True):
            totals["snapshots"] += 1
            if version is None:
                totals["missing"] += 1
                continue
            check(datetime.fromisoformat(version["utc"].replace("Z", "+00:00")) <
                  datetime(cutoff, 1, 1, tzinfo=timezone.utc), "late release")
            if version["size"] > CAP_MIB * 2**20:
                totals["oversize"] += 1
                continue
            candidates.append(version)
        record = screen[project]
        if len({v["sha256"] for v in candidates}) < 2:
            check(not record["archives"] and not record["candidates"], "unexpected pair")
            totals["one" if candidates else "zero"] += 1
            continue
        ends = candidates[0], candidates[-1]
        check(ends[0]["sha256"] != ends[-1]["sha256"], "identical packages")
        totals["pairs"] += 1
        for file, pin in zip(record["archives"], ends, strict=True):
            check(file["sha256"] == pin["sha256"], "pair mismatch")
            totals.update(archives=1, bytes=pin["size"])
            c = Counter(file["counts"])
            check(c["parsed"] + c["unreadable"] + c["too_big"] == c["files"], "file tally")
            totals.update(c)
        totals["excluded"] += len(record["excluded"])
        totals["initial"] += int(bool(record["excluded"] or record["candidates"]))
        totals["candidates"] += len(record["candidates"])
        if record["candidates"]:
            eligible[project] = record["candidates"][0], ends
    totals["eligible"] = len(eligible)
    check([c["project"] for c in roster] == sorted(eligible), "eligibility ordering")
    for i, row in enumerate(roster, 1):
        pin, ends = eligible[row["project"]]
        check(row["id"] == f"R{i:03}" and obj_hash({k: v for k, v in row.items() if k != "id"}) == pin,
              "candidate priority")
        for s, release in zip(SIDS, ends, strict=True):
            check(row[s]["sha256"] == release["sha256"] and row[s]["url"] == release["url"],
                  "release identity")
    ids = [r["id"] for r in roster[:60]]
    check(ids == list(frame), "installation ids")
    totals.update(n=len(ids), namespaces=len({frame[k]["owner"] for k in ids}))
    for c in frame.values():
        totals.update(methods=int("." in c["function"]),
                      constructors=int(c["function"].endswith(".__init__")),
                      none=int("None" in [c[s]["default"] for s in SIDS]),
                      decorated=int(any(c[s]["decorated"] for s in SIDS)),
                      placeholder=int(any("..." in c[s]["signature"] for s in SIDS)),
                      layout=int(c["same_shape"]), tree=int(c["matched_tree"]),
                      overlap=int(c["overlap"]), combined=int(c["combined"]))
    check(totals["archives"] == 2*totals["pairs"] and
          totals["pairs"] + totals["one"] + totals["zero"] == totals["frame"], "screen")
    return dict(totals)
