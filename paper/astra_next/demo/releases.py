"""Refresh or verify the self-contained release decision lab."""
import argparse
import json
from pathlib import Path
import re

from ..record import check
from ..usage_evidence.releases import pools, words

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "usage_evidence"
PAGE = HERE / "versions.html"
TAG = '<script id="data" type="application/json">'
VERSIONS = ["2.5.3", "2.6.4", "2.8.0", "2.8.1"]


def data():
    profiles = json.loads((BASE / "releases.json").read_bytes())
    matrix = json.loads((BASE / "matrix.json").read_bytes())["summary"]["counts"]
    check(len(profiles["tags"]) == len(profiles["flags"]) == 4, "group count")
    check(list(matrix) == VERSIONS, "unexpected suite order")
    for i, v in enumerate(VERSIONS):
        check(v in profiles["tags"][i], "unexpected order")
        check(len(matrix[v]) == 4 and max(matrix[v]) == matrix[v][i], "suite control")
    extra = sorted(pools()[0] - set(words("aA0_-", 6)))
    check(len(extra) == 65, "release cases")
    return {"versions": VERSIONS, "flags": profiles["flags"], "matrix": matrix, "extra": extra}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    before = PAGE.read_text(encoding="utf-8")
    body = json.dumps(data(), separators=(",", ":"), ensure_ascii=True)
    check("<" not in body and ">" not in body, "unsafe script text")
    after, n = re.subn(re.escape(TAG) + "[^<]*</script>", TAG + body + "</script>", before)
    check(n == 1, "expected one data block")
    if parser.parse_args().write:
        PAGE.write_text(after, encoding="utf-8")
    else:
        check(before == after, "release lab has stale data")


if __name__ == "__main__":
    main()
