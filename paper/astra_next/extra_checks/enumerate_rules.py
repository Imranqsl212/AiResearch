"""Independent exhaustive audit for BOUND.md. Run directly with Python 3.11+.

One JSON object on stdout. Bounds contain integer numerators [min, max].
Witnesses are rejection masks. Bit i indexes files[i] and applies across
both profiles. No program from a receipt is imported or run.
"""

import ast
from collections import Counter
from functools import cache
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROFILES = ("g", "t")
MATCHES = (1, 4, 5, 6, 9)
VIEWS = ("raw", "count", "posterior")
PRIMARY = "raw-masked"
CONTRASTS = (PRIMARY, "count-masked", "posterior-raw")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def pinned_json(name, digest):
    data = (ROOT / "upstream" / name).read_bytes()
    check(sha256(data).hexdigest() == digest, f"changed upstream {name}")
    return json.loads(data)


def responses(profile):
    directory = ROOT / "runs" / f"transfer_{profile}"
    seal = json.loads((directory / "seal.json").read_bytes())
    data = gzip.decompress((directory / "events.jsonl.gz").read_bytes())
    check(sha256(data).hexdigest() == seal["events"], "changed sealed receipts")
    answers = {r["trial_id"]: r["response"].strip() for r in map(json.loads, data.splitlines())
               if r["status"] == "received"}
    check(len(answers) == seal["count"], "missing response")
    return answers


@cache
def split_function(text, name):
    node, = (f for f in ast.parse(text).body if isinstance(f, ast.FunctionDef) and f.name == name)
    lines = text.splitlines(keepends=True)
    a, b = node.lineno - 1, node.end_lineno
    return "".join(lines[:a]), "".join(lines[a:b]), "".join(lines[b:])


@cache
def insertion(reference, name, answer):
    if answer == "KEEP":
        return reference
    lines = answer.splitlines(keepends=True)
    check(lines[0].strip() in ("```python", "```") and lines[-1] == "```", "unexpected fence")
    prefix, _, suffix = split_function(reference, name)
    _, body, _ = split_function("".join(lines[1:-1]), name)
    return prefix + body.rstrip("\r\n") + "\n" + suffix


def weight(row):
    # Sum over five possible match counts for the single Masked assignment.
    if row["view"] == "confirmed":
        return 0  # In the file census, outside these contrasts.
    counts = MATCHES if row["view"] == "masked" else [row["n"]]
    return sum(n if row["producer"] == row["start"] else 10 - n for n in counts)


def inventory():
    pins = json.loads((ROOT / "upstream/verification.json").read_bytes())["sha256"]
    cases = {c["id"]: c for c in pinned_json("cases.json", pins["cases.json"])}
    provenance = pinned_json("provenance.json", pins["provenance.json"])
    owner = {u: provenance[u]["repository"].split("/")[0] for u in cases}
    grades = json.loads(gzip.decompress((ROOT / "transfer/grades.json.gz").read_bytes()))["profiles"]
    examples = json.loads((ROOT / "extra_checks/example_returns.json").read_bytes())["records"]
    arms = [(*arm, None) for arm in product(VIEWS, MATCHES)]
    arms += [("masked", None, None), ("confirmed", 5, 0), ("confirmed", 5, 1)]
    design = set(product(cases, (0, 1), (0, 1), arms))
    fixed, invalid, optional = [], [], []
    same, bad, counts = set(), set(), {}
    check(set(grades) == set(PROFILES), "changed profiles")
    for profile in PROFILES:
        answers = responses(profile)
        rows = [r for r in grades[profile] if r["mode"] == "edit"]
        observed = {(r["uid"], r["start"], r["producer"], (r["view"], r["n"], r["confirmation"]))
                    for r in rows}
        check(observed == design and len(rows) == len({r["trial_id"] for r in rows}) == len(design),
              "incomplete or duplicated Edit roster")
        passed, different, rejected = Counter(), Counter(), 0
        for r in rows:
            uid, start = r["uid"], r["start"]
            assignment = profile, owner[uid], r["view"], weight(r)
            answer = answers[r["trial_id"]]
            if not r["valid"]:
                check(r["joint"] is None and "details" not in r, "invalid delivery passed")
                invalid.append(assignment)
                rejected += 1
                continue
            if r["joint"] is None:
                continue  # A valid failing insertion stays failed.
            # No passing response repairs the opposite mode on this roster.
            check(r["joint"] == start, "mode switch would require separate repair scoring")
            ref = cases[uid]["files"][start]
            text = insertion(ref, cases[uid]["entry"], answer)
            digest = r["details"]["file"]
            check(sha256(text.encode()).hexdigest() == digest, "insertion hash mismatch")
            key = uid, start, digest
            if not passed[key]:
                record = examples[digest]
                check((record["uid"], record["matched"], record["ref"]) ==
                      (uid, start, sha256(ref.encode()).hexdigest()), "example reference mismatch")
                kinds = {e["kind"] for e in record["examples"]}
                check(kinds <= {"setup", "passes", "syntax", "wrong_expression", "wrong_output"},
                      "unrecognized example outcome")
                if kinds - {"setup", "passes"}:
                    bad.add(key)
                if text != ref and ast.dump(ast.parse(text)) == ast.dump(ast.parse(ref)):
                    same.add(key)  # Full module, including all docstrings.
            passed[key] += 1
            if text == ref:
                fixed.append(assignment)
            else:
                optional.append((key, assignment))
                different[key] += 1
        counts[profile] = dict(assigned=len(design), assessed=len(rows), invalid=rejected,
                               passing=passed.total(), passing_files=len(passed),
                               optional=different.total(), optional_files=len(different))
    files = sorted({key for key, _ in optional})
    check(bad <= set(files) and not bad & same, "conflicting restrictions or reference failure")
    bits = {key: 1 << i for i, key in enumerate(files)}
    return (Counter(owner.values()), counts, files, fixed, invalid,
            [(bits[key], row) for key, row in optional],
            sum(bits[k] for k in bad), sum(bits[k] for k in same))


def scores(accepted, owners):
    """Tally individual accepted assignments before forming any differences."""
    totals, by_owner = Counter(), Counter()
    for profile, owner, view, units in accepted:
        totals[profile, view] += units
        if view in ("raw", "masked"):
            by_owner[profile, owner] += units if view == "raw" else -units
    out = {}
    for p in PROFILES:
        for contrast in CONTRASTS:
            a, b = contrast.split("-")
            out[None, p, contrast] = totals[p, a] - totals[p, b]
        for owner in owners:
            out[owner, p, PRIMARY] = out[None, p, PRIMARY] - by_owner[p, owner]
    out[None, "t-g", PRIMARY] = out[None, "t", PRIMARY] - out[None, "g", PRIMARY]
    return out


def put(dest, outcome, profile, contrast, value):
    dest.setdefault(outcome, {}).setdefault(profile, {})[contrast] = value


def endpoints(nums, group):
    return [min(group, key=nums.__getitem__), max(group, key=nums.__getitem__)]


def enumerate_rules():
    owners, counts, files, fixed, invalid, optional, bad, same = inventory()
    # Each project contributes four contexts and 5 x 10 probability units
    # per context. Exactly half of that mass starts working.
    per_project = 4 * len(MATCHES) * 10 // 2
    denominator = owners.total() * per_project
    masks = range(1 << len(files))
    rules = dict(original=0, examples=bad, syntax=(len(masks) - 1) ^ same, exact=len(masks) - 1)
    allowed = dict(free=masks,
                   examples=[m for m in masks if m & bad == bad],
                   syntax=[m for m in masks if not m & same],
                   both=[m for m in masks if m & bad == bad and not m & same])
    check(len(allowed["both"]) == 1 << (len(files) - (bad | same).bit_count()), "mask overlap")
    base, fallback = scores(fixed, owners), scores(invalid, owners)
    values = {k: [] for k in base}
    for mask in masks:
        # Recount every optional assignment for this common verdict vector.
        accepted = (row for bit, row in optional if not mask & bit)
        for k, n in scores(accepted, owners).items():
            values[k].append(base[k] + n)
    # Relaxation: each optional assignment can instead be selected individually.
    singles = [scores([row], owners) for _, row in optional]
    omitted = {o: dict(denominator=denominator - n * per_project, bounds={}, examples={}, witnesses={})
               for o, n in owners.items()}
    bounds, witnesses, targets = {}, {}, {}
    particular = {name: {} for name in rules}
    relaxed = {}
    for k, nums in values.items():
        owner, profile, contrast = k
        outcomes = (("strict", 0), ("guarded", fallback[k]))
        if owner is not None:
            data = omitted[owner]
            for group, field in (("free", "bounds"), ("examples", "examples")):
                pair = endpoints(nums, allowed[group])
                data["witnesses"].setdefault(group, {})[profile] = pair
                for outcome, shift in outcomes:
                    data[field].setdefault(outcome, {})[profile] = [nums[m] + shift for m in pair]
            continue
        lo = base[k] + sum(min(0, s[k]) for s in singles)
        hi = base[k] + sum(max(0, s[k]) for s in singles)
        check(lo <= min(nums) <= max(nums) <= hi, "outside per-response relaxation")
        check(nums[0] == base[k] + sum(s[k] for s in singles), "original tally mismatch")
        for outcome, shift in outcomes:
            put(relaxed, outcome, profile, contrast, [lo + shift, hi + shift])
            for name, mask in rules.items():
                put(particular[name], outcome, profile, contrast, nums[mask] + shift)
        for name, group in allowed.items():
            pair = endpoints(nums, group)
            witnesses.setdefault(name, {}).setdefault(profile, {})[contrast] = pair
            for outcome, shift in outcomes:
                limits = [nums[m] + shift for m in pair]
                put(bounds.setdefault(name, {}), outcome, profile, contrast, limits)
                if contrast == PRIMARY and profile in PROFILES:
                    # Zero repair loss strictly clears both stated tolerances.
                    status = ("all" if 20 * limits[0] >= denominator else
                              "none" if 20 * limits[1] < denominator else "some")
                    targets.setdefault(name, {}).setdefault(outcome, {})[profile] = status
    return dict(denominator=denominator, counts=counts, files=files, rules=rules,
                enumerated={name: len(group) for name, group in allowed.items()},
                bounds=bounds, witnesses=witnesses, omit=omitted, particular=particular,
                per_response=relaxed, repair_change=0, targets_both_tolerances=targets)


if __name__ == "__main__":
    print(json.dumps(enumerate_rules(), sort_keys=True, separators=(",", ":")))
