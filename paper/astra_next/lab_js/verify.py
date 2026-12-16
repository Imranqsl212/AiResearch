"""Independently bound the sealed adapter scores using only the Python standard library.

Run with python3 -I -B -S paper/astra_next/lab_js/verify.py
The measured receipts are opened only after all bounds have been calculated.
"""
import gzip
import hashlib
import itertools
import json
import re
from collections import Counter
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "lab_js/results.json"
TASKS = ("C08", "C09", "C11", "C12", "C15", "C16", "C19", "C20",
         "C23", "C24", "C27", "C28", "C31", "C32")
PROFILES = ("t", "g")
POLICIES = ("strict", "guarded")
MODES = ("one", "edit")
VIEWS = ("raw", "posterior", "confirmed")
DIFF = "posterior_minus_raw"
ENDPOINTS = ("success", "preserved", "repaired")
LABELS = (0, 1, None)
FENCE = re.compile(r"`{3}(?:javascript|js)?[ \t]*\r?\n(.+?)\r?\n`{3}", re.S)
BOOL = re.compile(rb":[ \t]+(true|false)(?=[ \t]*[,}])")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(obj, ascii_only=False):
    return json.dumps(obj, sort_keys=True, ensure_ascii=ascii_only,
                      allow_nan=False, separators=(",", ":")).encode()


def sealed(path):
    envelope = json.loads(gzip.decompress(path.read_bytes()))
    checksum = digest(canonical(envelope["data"], True))
    check(checksum == envelope["sha256"], str(path))
    return envelope["data"], checksum


def cached_outcome(bank, runner, binary, uid, source, case):
    """Read eight recorded comparisons. Preserve input order, ignore output key order."""
    results = []
    keys = set()
    for example in case["examples"]:
        x = json.dumps(example["input"], allow_nan=False, separators=(",", ":"))
        key = digest(canonical([runner, binary, uid, digest(source), x]))
        keys.add(key)
        results.append((bank[key], example["outputs"]))
    check(len(results) == len(keys) == 8, "eight distinct input checks required")
    counts = [sum(r["status"] == "ok" and canonical(r["output"], True) == canonical(out[i], True)
                  for r, out in results) for i in (0, 1)]
    check(counts.count(8) <= 1, "nonseparating inputs")
    return (counts.index(8) if 8 in counts else None), counts, keys


def controls(cases):
    data, checksum = sealed(ROOT / "js_handoff/controls.json.gz")
    known = {(uid, src.encode()): i for uid in TASKS for i, src in enumerate(cases[uid]["files"])}
    check(len(known) == len(data["manifest"]) == len(data["results"]) == 28, "reference count")
    proposals = 0
    for (uid, source), installed in list(known.items()):
        name = f"{uid}/{installed}"
        manifest = data["manifest"][name]
        result = data["results"][name]
        check(digest(source) == manifest["installed"], "authored bytes")
        found = list(BOOL.finditer(source))
        if len(found) != 1:
            check(result["declined"] and manifest["proposed"] is None, "decline")
            continue
        proposals += 1
        at, end = found[0].span(1)
        switch = b"false" if source[at:end] == b"true" else b"true"
        patched = source[:at] + switch + source[end:]
        check(not result["declined"] and digest(patched) == manifest["proposed"], "control bytes")
        label, _, _ = cached_outcome(data["entries"], data["runner"], data["binary"],
                                     uid, patched, cases[uid])
        check(label == result["primary"], "control label")
        check(manifest["reference"] == ((uid, patched) in known), "control overlap")
        check(known.setdefault((uid, patched), label) == label, "conflicting control")
    check(proposals == 23 and len(known) == 29, "control count")
    return known, {"runner": data["runner"], "binary": data["binary"], "controls_sha256": checksum}


def parse(meta, received, known, cases):
    """Return category, fixed label and exact task/source key when there is a file."""
    invalid = ("invalid", None, None)
    if received["finish"] != "stop":
        return invalid
    text = received["response"].strip()
    if meta["mode"] == "one":
        try:
            obj = json.loads(text, object_pairs_hook=lambda pairs: tuple(pairs))
        except (ValueError, RecursionError):
            return invalid
        for index, letter in enumerate(meta["labels"]):
            if obj == (("answer", letter),):
                return "choice", index, None
        return invalid
    if text == "KEEP":
        return "keep", meta["start"], None
    match = FENCE.fullmatch(text)
    if not match or not match[1].strip() or "```" in match[1]:
        return invalid
    uid = meta["uid"]
    key = uid, (match[1] + "\n").encode()
    if key not in known:
        return "unknown", None, key
    category = "reference" if key[1].decode() in cases[uid]["files"] else "patch_only"
    return category, known[key], key


def roster(profile, known, cases, case_hash):
    directory = ROOT / "runs" / ("js_transfer_" + profile)
    freeze = json.loads((directory / "freeze.json").read_bytes())
    seal_bytes = (directory / "seal.json").read_bytes()
    seal = json.loads(seal_bytes)
    check(freeze["sources"]["cases/js/cases.json"] == case_hash, "case digest")
    check(digest(canonical(freeze)) == seal["freeze"], "freeze digest")
    plan = gzip.decompress((directory / "plan.jsonl.gz").read_bytes())
    events = gzip.decompress((directory / "events.jsonl.gz").read_bytes())
    check(digest(plan) == freeze["plan_sha256"] and digest(events) == seal["events"], "run digests")
    trials = list(map(json.loads, plan.splitlines()))
    log = list(map(json.loads, events.splitlines()))
    check(seal["count"] == freeze["count"] == len(trials) == 560 and len(log) == 1120, "size")
    prev = seal["freeze"]
    rows = []
    for i, trial in enumerate(trials):
        begin, finish = log[2*i:2*i+2]
        check(begin["status"] == "started" and finish["status"] == "received", "event ordering")
        check(begin["previous"] == finish["previous"] == prev, "chain")
        check(begin["trial_id"] == finish["trial_id"] == trial["trial_id"], "trial alignment")
        check(digest(finish["response"].encode()) == finish["response_sha256"], "response digest")
        prev = digest(canonical(finish))
        meta = trial["meta"]
        kind, fixed, key = parse(meta, finish, known, cases)
        rows.append(dict(meta, kind=kind, fixed=fixed, key=key, trial=trial["trial_id"]))
    arms = [("raw", 1), ("raw", 9), ("posterior", 1), ("posterior", 9), ("confirmed", 5)]
    expected = set(itertools.product(TASKS, MODES, (0, 1), (0, 1), arms))
    actual = {(r["uid"], r["mode"], r["start"], r["producer"], (r["view"], r["n"])) for r in rows}
    check(expected == actual and len({r["trial"] for r in rows}) == len(rows), "incomplete crossing")
    return rows, {"freeze": seal["freeze"], "seal": digest(seal_bytes)}


def describe(rows):
    counts = Counter(row["kind"] for row in rows)
    unknown = {r["key"] for r in rows if r["kind"] == "unknown"}
    return {"rows": len(rows), "unknown_unique": len(unknown),
            **{k + "_rows": counts[k] for k in ("unknown", "reference", "patch_only",
                                               "keep", "choice", "invalid")}}


def score(rows, policy, assignment):
    """Assign each record to its installed or alternative mode, in integer tenths."""
    out = {v: [0, 0, 0] for v in VIEWS}
    for r in rows:
        y = assignment[r["key"]] if r["kind"] == "unknown" else r["fixed"]
        if policy == "guarded" and r["kind"] == "invalid":
            y = r["start"]
        if y is None:
            continue
        v = r["view"]
        if v == "confirmed":
            mass = 10 * int(y == r["confirmation"])
        else:
            mass = r["n"] if y == r["producer"] else 10 - r["n"]
        out[v][0] += mass
        out[v][1 if y == r["start"] else 2] += mass
    out[DIFF] = [p - r for p, r in zip(out["posterior"], out["raw"])]
    return out


def extrema(rows, policy, candidates):
    """Exhaust all labels jointly per task. Different tasks have disjoint keys."""
    out = {v: {e: [0, 0] for e in ENDPOINTS} for v in (*VIEWS, DIFF)}
    for uid in TASKS:
        part = [r for r in rows if r["uid"] == uid]
        keys = sorted(k for k in candidates if k[0] == uid) if rows[0]["mode"] == "edit" else []
        scores = [score(part, policy, dict(zip(keys, x)))
                  for x in itertools.product(LABELS, repeat=len(keys))]
        for view, endpoints in out.items():
            for i, pair in enumerate(endpoints.values()):
                options = [s[view][i] for s in scores]
                pair[0] += min(options)
                pair[1] += max(options)
    return out


def measured(profile, rows, binding, provenance, cases, actual):
    data, checksum = sealed(ROOT / "js_transfer" / f"grades_{profile}.json.gz")
    official = json.loads((ROOT / "js_transfer" / f"results_{profile}.json").read_bytes())
    check(checksum == official["receipt_sha256"], "receipt digest")
    check(data["binding"] == dict(binding, runner=provenance["runner"]), "grade binding")
    check(data["binary"] == provenance["binary"], "binary differs")
    check(len(rows) == len(data["grades"]), "grade count")
    used = set()
    for r, g in zip(rows, data["grades"]):
        check(r["trial"] == g["trial_id"] and r["uid"] == g["uid"], "grade alignment")
        check(g["valid"] == (r["kind"] != "invalid"), "validity")
        if r["key"] is None:
            check(r["fixed"] == g["joint"], "choice/KEEP/invalid disagreement")
            continue
        uid, source = r["key"]
        check(digest(source) == g["source_sha256"], "source mismatch")
        y, counts, keys = cached_outcome(data["entries"], provenance["runner"],
                                         data["binary"], uid, source, cases[uid])
        used.update(keys)
        check(y == g["joint"] and counts == g["matches"], "eight-example disagreement")
        check(actual.setdefault(r["key"], y) == y, "inconsistent repeated file")
        if r["kind"] != "unknown":
            check(r["fixed"] == y, "control disagreement")
    check(used == set(data["entries"]) and len(used) == official["executions"], "cache coverage")
    return official


def main():
    raw_cases = (ROOT / "cases/js/cases.json").read_bytes()
    cases = {c["id"]: c for c in json.loads(raw_cases) if c["id"] in TASKS}
    known, provenance = controls(cases)
    tables, bindings = {}, {}
    for profile in PROFILES:
        tables[profile], bindings[profile] = roster(profile, known, cases, digest(raw_cases))
    combined = [r for part in tables.values() for r in part]
    candidates = {r["key"] for r in combined if r["kind"] == "unknown"}
    cells = {}
    for profile, part in tables.items():
        cells[profile] = {"counts": describe(part), "edit_by_view": {}}
        for v in (*VIEWS, DIFF):
            views = ("raw", "posterior") if v == DIFF else (v,)
            subset = [r for r in part if r["mode"] == "edit" and r["view"] in views]
            cells[profile]["edit_by_view"][v] = describe(subset)
        for policy in POLICIES:
            cells[profile][policy] = {
                mode: extrema([r for r in part if r["mode"] == mode], policy, candidates)
                for mode in MODES}

    # All extrema are fixed here. Only now unblind the measured eight-example cache.
    actual = {}
    comparisons = 0
    for profile, part in tables.items():
        result = measured(profile, part, bindings[profile], provenance, cases, actual)
        for policy, mode in itertools.product(POLICIES, MODES):
            points = score([r for r in part if r["mode"] == mode], policy, actual)
            reported = result["interfaces"][mode][policy]
            for view in VIEWS:
                c = reported[view]
                a, b = c["kept_mass"], c["repaired_mass"]
                check(points[view] == [a+b, a, b], "reported point mismatch")
                check(c["working_mass"] == c["faulty_mass"] == c["rows"] * 5, "imbalance")
            for v, endpts in cells[profile][policy][mode].items():
                for e, point in zip(ENDPOINTS, points[v]):
                    low, high = endpts[e]
                    check(low <= point <= high, "measured point outside bounds")
                    endpts[e] = [low, point, high]
                    comparisons += 1
    given = json.loads(OUTPUT.read_bytes())["archived"]
    for profile, part in tables.items():
        known, data = given[profile], cells[profile]
        for policy, mode in itertools.product(POLICIES, MODES):
            check(data[policy][mode]==known["cells"][mode][policy], "interval or point estimate")
        curve = known["verification"]
        check(data["counts"]["unknown_rows"]==curve["rows"], "unknown row count")
        check(data["counts"]["unknown_unique"]==curve["files"], "unknown file count")
        subsets(part, data["strict"], curve, actual)
    check(comparisons == 96, "wrong number of comparisons")
    print(comparisons, "triples verified. All 524,290 file subsets checked.")


def subsets(rows, measured, curve, actual):
    """Enumerate the full subset lattice by a one-bit walk."""
    observed = [r for r in rows if r["mode"]=="edit"]
    keys = {r["key"] for r in observed if r["kind"]=="unknown"}
    costs = []
    for key in keys:
        rows_k = [r for r in observed if r["key"] == key]
        gains = {y:score(rows_k,"strict",{key:y})[DIFF][0] for y in LABELS}
        width = max(gains.values())-min(gains.values())
        costs.append((-width,key[0],digest(key[1]),max(gains.values())-gains[actual[key]]))
    costs.sort()
    n = len(costs)
    low, effect, high = measured["edit"][DIFF]["success"]
    check(effect<0<high<measured["one"][DIFF]["success"][1],"different directions")
    path = [[low,high]]
    for width,_,_,gain in costs:
        low,high = low-width-gain, high-gain
        path.append([low,high])
    check(path==curve["path"] and effect==high==low,"different priority path")
    check([-x[0] for x in costs]==curve["widths"],"sensitivity order")
    check(sum(b>=0 for a,b in path)==curve["first_negative"],"first negative bound")
    check(sum(a!=b for a,b in path)==curve["exact_effect"],"first exact estimate")
    totals = [[0,0] for _ in range(n+1)]
    eligible = [[0,0] for _ in range(n+1)]
    # Prefixes of a descending-width order must have maximal total width.
    target_width = [sum(curve["widths"][:j]) for j in range(n+1)]
    width_checked = 0
    mask = 0
    bound = path[0][1]
    for i in range(1<<n):
        new = i ^ (i>>1)
        if i:
            j = (new^mask).bit_length()-1
            bound += (-1 if new & (1<<j) else 1)*costs[j][-1]
            width_checked += (-1 if new & (1<<j) else 1)*costs[j][0]
        size = new.bit_count()
        if width_checked==target_width[size]:
            eligible[size][0] += int(bound<0)
            eligible[size][1] += 1
        current = totals[size]
        current[0] += int(bound<0)
        current[1] += 1
        mask = new
    check(totals==curve["subsets"],"incorrect subset count")
    check([next(i for i,(a,b) in enumerate(eligible) if a),
           next(i for i,(a,b) in enumerate(eligible) if a==b)]==curve["range_over_ties"],"tie order")
    check(next(i for i,pair in enumerate(totals) if pair[0])==curve["best_hindsight"],"hindsight budget")
    mean = sum(Fraction(b-a,b) for a,b in totals)
    check(mean==Fraction(*curve["mean_uniform"]),"mean budget")


if __name__ == "__main__":
    main()
