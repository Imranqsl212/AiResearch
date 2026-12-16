"""Verify the design proof numerically without answers or local models."""
import argparse
import json
from pathlib import Path
from .proof import verify
from ..record import create, check


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    path = Path(__file__).with_name("sizes.json")
    report = [verify(m) for m in (3,5,7,9)]
    text = json.dumps(report, indent=2, sort_keys=True)+"\n"
    if args.write:
        create(path,text)
    check(text==path.read_text(),"different group sizes")
    print("Mixed projections with a verified collision",sum(v["sets_checked"] for v in report))


if __name__=="__main__":
    main()
