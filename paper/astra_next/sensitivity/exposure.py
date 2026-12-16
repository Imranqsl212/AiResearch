"""After both profiles close, compare guarded Edit on two fixed project subsets."""
import argparse
import gzip
from itertools import product
import json

from ..exposure import ROOT, digest, parse, require
from ..planning.pilot import IDS, extract
from ..record import obj_hash
from ..transfer.plan import N_RUN, PROFILES_USED, plan
from ..transfer.score import aggregate, effective


SUBSETS = {
    "eight": tuple(k for k in IDS if k not in ("U08", "U10")),
    "five": ("U01", "U02", "U06", "U07", "U09"),
}
VIEWS = ("raw", "masked", "confirmed")
RULES = ("joint", "separating")


def separating(g):
    """Identify a mode using every independent separating call and nothing else."""
    require(type(g["valid"]) is bool, "missing validity")
    if not g["valid"]:
        require(g["kind"] in ("invalid", "rejected") and g["joint"] is None, "invalid grade")
        return None  # aggregate applies the same unchanged-start guard to both rules
    bits = g["details"]["groups"]["different"]
    require(len(bits) == 2 and all(type(b) is bool for b in bits) and sum(bits) <= 1,
            "ambiguous separating calls")
    mode = bits.index(True) if any(bits) else None
    require(g["joint"] in (None, mode) and g["independent"] in (None, mode),
            "full grade contradicts separating calls")
    return mode


def checked_edits(profile, grades, edit):
    require(len(grades) == N_RUN, "incomplete transfer grades")
    rows = []
    for expected, g in zip(plan(profile), grades, strict=True):
        meta = expected["meta"]
        observed = {k: g[k] for k in meta}
        require(observed == meta and g["trial_id"] == obj_hash(["transfer_"+profile, observed])[:24],
                "wrong assignment or profile")
        if meta["mode"] == "edit" and meta["view"] in VIEWS:
            rows.append(dict(g, separating=separating(g)))
    for uid, view in product(IDS, VIEWS):
        part = [g for g in rows if g["uid"] == uid and g["view"] == view]
        require(aggregate(part) == edit["by_project"][uid][view], "project summary differs")
    return rows


def confirmation(rows, rule):
    """Break out true responses to each request before invalid-delivery fallback."""
    result = {}
    for label, switch in (("preserve", False), ("repair", True)):
        part = [g for g in rows if (g["confirmation"] != g["start"]) == switch]
        valid = [g for g in part if g["valid"]]
        result[label] = dict(calls=len(part), invalid=len(part)-len(valid),
            explicit_keep=sum(g["kind"] == "keep" for g in valid),
            valid_requested=sum(g[rule] == g["confirmation"] for g in valid),
            valid_opposite=sum(g[rule] == 1-g["confirmation"] for g in valid),
            valid_neither=sum(g[rule] is None for g in valid),
            guarded_requested=sum(effective(g, rule) == g["confirmation"] for g in part))
    return result


def compare(rows, rule):
    out = {}
    for view in VIEWS:
        part = [g for g in rows if g["view"] == view]
        tally = aggregate(part, rule)
        out[view] = {k: tally[k] for k in ("rows", "working_mass", "faulty_mass", "kept_mass",
            "repaired_mass", "invalid_working_mass", "invalid_faulty_mass")}
        out[view]["invalid"] = tally["rows"] - tally["valid"]
        if view == "confirmed":
            out[view]["requests"] = confirmation(part, rule)
    a, b = out["raw"], out["masked"]
    denominator = a["working_mass"]
    require(denominator == 5*b["working_mass"], "incomplete rate pairing")
    p = a["kept_mass"] - 5*b["kept_mass"]
    r = a["repaired_mass"] - 5*b["repaired_mass"]
    out["raw_minus_masked"] = dict(preservation_numerator=p, repair_numerator=r,
        denominator=denominator, meets_5pp=20*p >= denominator and 20*r > -denominator,
        meets_2_5pp=20*p >= denominator and 40*r > -denominator)
    return out


def subsets(rows):
    result = {}
    for label, ids in SUBSETS.items():
        result[label] = {}
        for start in (None, 0, 1):
            part = [g for g in rows if g["uid"] in ids and (start is None or g["start"] == start)]
            key = "both" if start is None else str(start)
            result[label][key] = {rule: compare(part, rule) for rule in RULES}
    return result


def read(folder):
    # Check the complete score summary before opening any grade archive.
    summary = (folder / "results.json").read_bytes()
    data = parse(summary)
    extract(data)
    profiles = data["by_profile"]
    extract(dict(data, by_profile={"t": profiles["g"], "g": profiles["t"]}))
    compressed = (folder / "grades.json.gz").read_bytes()
    grades = parse(gzip.decompress(compressed))
    require(set(grades["profiles"]) == set(PROFILES_USED) and
            grades["executions"] == data["executions"], "unmatched grade archive")
    rows = {k: checked_edits(k, grades["profiles"][k], profiles[k]["interfaces"]["edit"])
            for k in PROFILES_USED}
    return dict(grades_sha256=digest(compressed), results_sha256=digest(summary), projects=SUBSETS,
                profiles={k: subsets(v) for k, v in rows.items()})


def markdown(data):
    def arm(a):
        return f"{a['kept_mass']}, {a['repaired_mass']} / {a['working_mass']}"

    lines = ["# Guarded Edit after project exclusions", "",
             "Pairs show preservation and repair numerators over one common denominator in tenths.",
             "Differences are Raw minus Masked. A pass requires a gain of at least 5 points and a repair loss below the margin.",
             "Invalid counts use actual calls. Separating calls alone cannot establish software quality.",
             "Confirmed includes guarded fallback. The JSON tables also count valid responses to each request.",
             "", "Grades SHA-256 " + data["grades_sha256"], "Results SHA-256 " + data["results_sha256"]]
    for key, name in (("t", "Qwen3 4B Instruct 2507 (primary)"), ("g", "Granite 4.0 Micro")):
        lines += ["", "## " + name]
        for label, ids in SUBSETS.items():
            lines += ["", "### " + ", ".join(ids), "",
                      "| Start | Rule | Raw | Masked | Difference | 5 / 2.5 pp | Confirmed | Invalid / calls (Raw, Masked, Confirmed) |",
                      "|---|---|---:|---:|---:|---|---:|---|"]
            for start, rules in data["profiles"][key][label].items():
                for rule, record in rules.items():
                    raw, masked, confirmed = (record[v] for v in VIEWS)
                    d = record["raw_minus_masked"]
                    delta = f"{d['preservation_numerator']}, {d['repair_numerator']} / {d['denominator']}"
                    hits = " / ".join("yes" if d[k] else "no" for k in ("meets_5pp", "meets_2_5pp"))
                    invalid = ", ".join(f"{v['invalid']}/{v['rows']}" for v in (raw, masked, confirmed))
                    lines.append("| " + " | ".join((start, rule, arm(raw), arm(masked), delta, hits,
                                                    arm(confirmed), invalid)) + " |")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="include response counts by confirmed request")
    args = parser.parse_args()
    try:
        data = read(ROOT / "transfer")
    except (OSError, EOFError, ValueError, KeyError, TypeError, AttributeError, OverflowError) as exc:
        parser.error(f"Expected both closed, verified transfer files ({exc})")
    print(json.dumps(data, indent=2, sort_keys=True) if args.json else markdown(data))


if __name__ == "__main__":
    main()
