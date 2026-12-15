"""Recompute and verify the archived static exposure census offline."""
import argparse
import json
from pathlib import Path

from . import digest, require
from .audit import build


SNAPSHOT = Path(__file__).with_name("snapshot.json")


def serialize(report):
    return json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--json", action="store_true", help="Print the recomputation without verifying the snapshot")
    p.add_argument("--archives", type=Path, help="Also reconstruct portable pytest facts from pinned public tarballs")
    args = p.parse_args()
    report = build(args.archives)
    text = serialize(report)
    if args.json:
        print(text, end="")
        return
    require(SNAPSHOT.read_bytes() == text.encode(), "snapshot differs from fresh audit")
    print("Exposure snapshot verified", digest(text))
    print("Reference nodes", dict(report["references"]))
    print("Pytest nodes by call path", dict(report["pytest"]["called"]))
    if args.archives is not None:
        print("Public archive trees and static pytest facts verified")
    for group, values in report["groups"].items():
        print(group, values["calls"], "calls,", values["separate"], "separating,",
              values.get("typed", 0), "typed doc matches,", values.get("rgb_channels", 0), "RGB equivalents")
    for name, groups in report["plans"]["per_profile"].items():
        print(name, sum(v["prompts"] for v in groups.values()), "Python prompts per profile,",
              sum(v["matched_groups"] for v in groups.values()), "verified matched groups")


if __name__ == "__main__":
    main()
