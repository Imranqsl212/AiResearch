"""Count review priorities by response stream. No free text is exported or evaluated."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import gzip
import io
import json
from pathlib import Path
from zipfile import ZipFile

from .cross_files import BASE, files, fingerprint, require, tables

HERE = Path(__file__).resolve().parent
LOCAL = HERE.parents[1] / "output/Intent"
# Surface forms only. A bare label can be invalid under a particular scoring rule.
COMPACT = set("ABXYQ") | {'"' + k + '"' for k in "ABXYQ"} | {"true", "false"}
COLUMNS = ("archive", "stream", "alias", "received", "compact", "blank", "other",
           "over_80", "max_characters", "first_other_line", "stream_sha256")


def inventory(n, source, path):
    counts = Counter()
    first = longest = 0
    with source.open(path) as raw, gzip.open(raw, "rb") as lines:
        for line_no, line in enumerate(lines, 1):
            obj = json.loads(line)
            result = obj.get("result")
            if result is None:
                continue
            text = result["reply"].strip()
            counts["received"] += 1
            if text in COMPACT:
                counts["compact"] += 1
            elif not text:
                counts["blank"] += 1
            else:
                counts["other"] += 1
                first = first or line_no
            counts["long"] += (len(text) > 80)
            longest = max(longest, len(text))
    return (n, path, Path(path).name.split(".")[0], counts["received"], counts["compact"],
            counts["blank"], counts["other"], counts["long"], longest, first or "",
            fingerprint(source, path))


def generate(older):
    paths = files(LOCAL, local=True)
    with ZipFile(paths[4]) as z:
        coverage = tables(z, "coverage.csv")
    found = []
    for n in ([1, 2, 3] if older else [8]):
        prefix = {1: BASE + "records/kaggle/", 8: "Inputs/Runs/"}.get(n, "followup-data/")
        with ZipFile(paths[n]) as z:
            for name in sorted(z.namelist()):
                if name.startswith(prefix) and name.endswith(".jsonl.gz"):
                    entry = inventory(n, z, name)
                    if older:
                        key = "original" if n == 1 else name.split("/")[1]
                        r, = [x for x in coverage if x["group"] == key and x["model"] == entry[2]]
                        require(int(r["received"]) == entry[3], "coverage mismatch")
                        require(n == 1 or entry[-1] == r["archive"], "compressed stream")
                    found.append(entry)
            if n == 8:
                for mode in ("main", "value", "table", "repeat", "reason"):
                    path = "Statistics/Prospective/" + mode + "_ledger.csv"
                    if path not in z.namelist():
                        require(mode == "reason" and not any(x["mode"] == mode for x in
                                tables(z, "Statistics/Prospective/jobs.csv")), "unexpected missing schedule")
                        ledger = []
                        print("Olmo 3 Think output is unavailable in this edition.")
                    else:
                        ledger = tables(z, path)
                    expected = sum(1 for x in ledger if x["state"] in ("valid", "invalid"))
                    loaded = sum(x[3] for x in found if
                                 json.loads(z.read(x[1].split("/result/")[0] + "/local.json"))["mode"] == mode)
                    require(expected == loaded, "supplement accounting " + mode)
    total = sum(x[3] for x in found)
    if older:
        require(len(found) == len(coverage) == 50 and total == 535505, "earlier replies")
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(COLUMNS)
    writer.writerows(found)
    print(len(found), "streams,", total, "replies,", sum(x[6] for x in found),
          "outside compact or blank,", sum(x[7] for x in found), "over 80 characters")
    return buf.getvalue().encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("set", choices=["earlier", "new"])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = HERE / ("reply_inventory_" + args.set + ".csv")
    data = generate(args.set == "earlier")
    if not args.check:
        path.write_bytes(data)
    if path.read_bytes() != data:
        raise SystemExit("Review inventory mismatch")
