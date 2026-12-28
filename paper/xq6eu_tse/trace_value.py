"""Look up printed fields by exact display value, PDF page or source key.

This offline reader works from the published tables. It imports no project
code. It opens recorded row numbers and JSON paths, checks each hash and
repeats display rounding with integer arithmetic. It does not rerun inference,
recompute the underlying estimates or parse PDF glyphs.
"""
import argparse
import csv
from collections import Counter
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent


def check(ok, what):
    if not ok:
        raise ValueError(what)


def rows(raw):
    reader = csv.DictReader(io.StringIO(raw.decode("utf8"), newline=""))
    columns = reader.fieldnames
    check(columns and len(columns) == len(set(columns)), "repeated header")
    data = list(reader)
    check(all(None not in r and None not in r.values() for r in data), "CSV width")
    return data


def fields(raw):
    obj = {}
    for key, value in raw:
        check(key not in obj, "duplicate JSON field")
        obj[key] = value
    return obj


def read_value(table, locator):
    if locator.startswith("/"):
        value = table
        for part in locator[1:].split("/"):
            value = value[int(part)] if isinstance(value, list) else value[part]
    else:
        m = re.fullmatch(r"row ([1-9]\d*) / (\w+)", locator)
        check(m and 2 <= int(m[1]) <= len(table) + 1, "CSV data row")
        value = table[int(m[1])-2][m[2]]
    check(type(value) in (str, int, float) and str(value), "non-scalar or empty value")
    return str(value)


def display(raw, rule):
    if rule == "":
        return raw
    if rule == "utc":
        t = datetime.fromisoformat(raw)
        check(t.utcoffset() is not None and not t.utcoffset().total_seconds(), "non-UTC time")
        return t.strftime("%H:%M:%S")
    if rule == "g":
        return format(int(raw), ",")
    if rule == "h":
        check(re.fullmatch("[0-9a-f]{64}", raw), "digest encoding")
        return raw[:12]
    check(rule in ("0", "1", "2", "3", "4", "6"), "unknown display rule")
    v = Fraction(raw)
    digits = int(rule)
    power = 10**digits
    q, r = divmod(abs(v.numerator)*power, v.denominator)
    units = q + int(2*r >= v.denominator)
    sign = "-" if v < 0 and units else ""
    if not digits:
        return sign + str(units)
    return sign + str(units//power) + "." + str(units%power).zfill(digits)


def ledger():
    def entries(name):
        return rows((ROOT/"results"/(name + ".csv")).read_bytes())

    sources = {}
    lines = {file: (ROOT/file).read_text(encoding="utf8").splitlines()
             for file in ("manuscript.tex", "appendix.tex", "results/project_rows.tex")}
    index = entries("statements")
    groups = {r["id"]: r for r in index}
    check(len(groups) == len(index), "duplicate statement ID")
    found = []
    used = set()
    for n, (p, r) in enumerate(zip(entries("printed"), entries("claims"), strict=True), 1):
        key, src = p["key"], r["source"]
        check(re.fullmatch(r"(results|evidence)/[A-Za-z0-9_]+\.(json|csv)", src), "data file")
        check(p["occurrence"] == str(n) and p["source"] == r["document"]
              and all(p[k] == r[k] for k in ("line","column","key")), "index mismatch")
        doc, line, col = p["source"], int(p["line"]), int(p["column"])
        check(doc in lines and line > 0 and col > 0 and (doc,line,col) not in used, "source position")
        used.add((doc,line,col))
        check(lines[doc][line-1][col-1:].startswith(r"\xval{" + key + "}"), "TeX anchor")
        check(p["pdf"] == ("manuscript.pdf" if doc == "manuscript.tex" else "appendix.pdf")
              and int(p["page"]) > 0, "document mismatch")
        if src not in sources:
            path = ROOT/src
            check(path.resolve() == path, "linked data")
            raw = path.read_bytes()
            table = (json.loads(raw, object_pairs_hook=fields) if src.endswith(".json") else rows(raw))
            sources[src] = sha256(raw).hexdigest(), table
        digest, table = sources[src]
        check(r["source_sha256"] == digest, "source digest " + src)
        value = read_value(table, r["location"])
        check(r["value"] == value and p["printed"] == display(value, key.partition(":")[2]),
              f"occurrence {n} differs from {src} {r['location']}")
        statement = groups[p["claim"]]
        check(src in statement["evidence"].split(), "missing source in statement")
        found.append({**p, "section":r["section"], "file":src, "location":r["location"],
                      "value":value, "sha256":digest, "script":r["recompute"], "inputs":r["raw_inputs"],
                      "statement":statement["claim"], "limit":statement["boundary"]})
    counts = Counter(r["claim"] for r in found)
    check(len(found) == sum(line.count(r"\xval{") for text in lines.values() for line in text)
          and all(counts[k] == int(r["selectors"]) for k,r in groups.items()), "selector count")
    return found


def select(data, *, pdf=None, page=None, occurrence=None, key=None, claim=None, value=None):
    target = None if value is None else value.strip().replace("−", "-")
    return [r for r in data if (pdf is None or r["pdf"] == pdf + ".pdf")
            and (page is None or int(r["page"]) == page)
            and (occurrence is None or int(r["occurrence"]) == occurrence)
            and (key is None or r["key"].startswith(key)) and (claim is None or claim == r["claim"])
            and (target is None or target == r["printed"])]


def describe(r):
    return "\n".join([
        f"#{r['occurrence']}   {r['pdf']} p. {r['page']}   {r['section']}   [{r['claim']}]",
        f"  {r['printed']}   ←   {r['value']}   ({r['key']})",
        f"  {r['file']}   {r['location']}",
        f"  {r['source']} line {r['line']}, column {r['column']}   ·   {r['script']}",
        f"  Inputs   {r['inputs']}",
        f"  Context  {r['statement']}",
        f"  Limit    {r['limit']}",
    ])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pdf", choices=("manuscript","appendix"))
    p.add_argument("--page", type=int, help="one-based page number in the chosen PDF")
    p.add_argument("--value", help="exact printed text, including grouping marks, e.g. --value=-0.75")
    p.add_argument("--key", help="prefix of the source key")
    p.add_argument("--claim", help="exact statement group ID")
    p.add_argument("--occurrence", type=int, help="one-based ID in results/printed.csv")
    p.add_argument("--json", action="store_true", help="also include hashes and PDF coordinates")
    filters = vars(p.parse_args())
    export = filters.pop("json")
    data = ledger()
    result = select(data, **filters)
    if export:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif all(v is None for v in filters.values()):
        print("Verified",len(data),"marked fields from",len({r["file"] for r in data}),
              "source files. Use --value, --occurrence or --key to look up a result.")
    elif result:
        print("\n\n".join(map(describe, result)))
    else:
        print("No matching marked field. See results/literal_numbers.csv for literal tokens.",
              file=sys.stderr)
    return 0 if result else 1


if __name__ == "__main__":
    sys.exit(main())
