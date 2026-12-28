"""Separate historical application checks. Rejoin S9 sites to S8 WSGI and codec receipts."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from history import checked_archive, expect, rows
from records import (HERE, SRC, Source, decode, instant, pin, pretty, render, require,
                     sha, tabulate)

WEB = "Statistics/PublicBodies/"
APP = "Statistics/Diagnostics/"
WIT = "Statistics/Legacy/Witness/"


def distinct_pair(observations):
    """A joint match and one exclusive match on *different* normalized inputs."""
    return any(x[0] != y[0] and {x[1], y[1]} == {1, 2}
               for x, y in combinations(observations, 2))


def paired(data, sites, sizes, unshared, nonempty):
    owners = defaultdict(set)
    for uid, path, digest in sites:
        owners[digest].add(uid[:4])
    groups, local = defaultdict(set), defaultdict(lambda: defaultdict(set))
    for u, p, h in sites:
        if (unshared and len(owners[h]) > 1) or (nonempty and sizes[u] == 0):
            continue
        groups[u[:4]].add(u)
        local[u[:4]][p].add(u)
    n = count = dual = empty = hit = same = 0
    for rank, ids in groups.items():
        if len({data[u][0] for u in ids}) < 2:
            continue
        n += 1
        count += len(ids)
        dual += sum(data[u][1] == 2 for u in ids)
        empty += sum(data[u][1] == 2 and sizes[u] == 0 for u in ids)
        hit += distinct_pair(data[u] for u in ids)
        same += any(distinct_pair(data[u] for u in file_ids)
                    for file_ids in local[rank].values())
    require(same <= hit <= n and empty <= dual <= count, "application sensitivity")
    return dict(unshared=int(unshared), nonempty=int(nonempty), projects=n,
                expectations=count, both=dual, empty_both=empty, paired=hit, same_path=same)


def link_public(s8, s9):
    """Rebuild the expectation-to-file links from the source-site inventory."""
    provenance = s8.obj(WEB + "sources.json")
    for name, h in provenance["s9"].items():
        pin(s9.read("results/" + name), h, name)
    ranks = {r["repo"]: i for i, r in enumerate(rows(s9, "results/inventory.csv"), 1)}
    require(len(ranks) == 700, "input ranks")

    def key(group, rank, digest):
        return f"{group}{rank:03d}-{digest}"

    bank = {}
    for group in "AB":
        for r in rows(s9, f"results/{group}_fixtures.csv"):
            if group == "A" and (r["split"] != "payload" or r["eligible"] != "True"):
                continue
            u = key(group, ranks[r["repo"]], r["fixture"])
            require(u not in bank, "duplicate fixture " + u)
            bank[u] = r
    indexed = defaultdict(set)
    locations = set()
    eligible = set()
    for group in "AB":
        for r in rows(s9, "results/sites.csv"):
            if r["panel"] != group:
                continue
            u = key(group, ranks[r["repo"]], r["key"])
            h = r["file_sha256"]
            location = r["repo"], r["path"], h
            if u not in bank or (group == "B" and location not in eligible):
                continue
            require(r["subset"] == "tests", "test source expected")
            indexed[u].add(h)
            if group == "A":
                eligible.add(location)
                locations.add((u, sha(r["path"].encode()), h))
    require(len(eligible) == 325 and all(k in indexed for k in bank if k.startswith("A")),
            "test file coverage")
    bank = {u: bank[u] for u in indexed}
    locs = list(s8.csv(WEB + "locations.csv"))
    require(len(locs) == len(locations) and
            {(x["uid"], x["path_sha256"], x["file_sha256"]) for x in locs} == locations,
            "S9 expectation / S8 location links")
    receipts = provenance["receipts"]
    require(len(receipts) == 249 and set.union(*indexed.values()) == set(receipts), "input source files")
    require(all(a[-1][-1] and sum(1 for x in a if x[-1]) == 1 for a in receipts.values()),
            "source transfer outcome")
    expected = {}
    for r in s8.csv(WEB + "expected.csv"):
        u = r["uid"]
        require(u not in expected and u in bank and u[0] == r["panel"], "unexpected UID " + u)
        x = bank[u]
        expect(r, payload=x["payload"], rank=ranks[x["repo"]], frame=x["frame"],
               source=min(indexed[u]), file_count=len(indexed[u]), earlier_L=x.get("L", ""),
               earlier_C=x.get("C", ""), earlier_byte_diff=x.get("byte_diff", ""))
        expected[u] = r
    require(set(expected) == set(bank), "missing public expectation")
    return expected, locations, len(receipts)


def four_runs(s8, expected):
    runs = {}
    for v, d in product(("0.27.2", "0.28.0"), (0, 1)):
        r = s8.obj(WEB + f"{v}-{d}.json")
        require(r["mode"] == "read-only-v1" and r["reverse"] is bool(d) and
                r["version"] == v and instant(r["start"]) <= instant(r["end"]), "WSGI origin")
        pin(s8.raw(WEB + "expected.csv"), r["index"], "body index")
        pin(s8.raw(SRC + "httpx_wheels.json"), r["lock"], "client dependencies")
        require([x[0] for x in r["rows"]] == sorted(expected, reverse=bool(d)), "query permutation")
        for u, length, body, read in r["rows"]:
            require(type(length) is int and length > 0 and len(body) == len(read) == 64, "body")
            key, value = (v, u), (length, body, read)
            require(runs.setdefault(key, value) == value, "non-repeating HTTPX call")
    return runs


def public(s8, s9):
    expected, locations, files = link_public(s8, s9)
    runs = four_runs(s8, expected)
    audit = {r["uid"]: r for r in s8.csv(APP + "httpx_public.csv")}
    shapes = {r["uid"]: r for r in s8.csv(WEB + "shapes.csv")}
    require(set(shapes) == set(audit) == set(expected), "case, shape and receipt join")
    sizes = {u: int(s["size"]) for u, s in shapes.items()}
    values, by_shape = {}, defaultdict(Counter)
    totals = {g: Counter() for g in "AB"}
    ranks = {g: set() for g in "AB"}
    for u, r in expected.items():
        old, new = (runs[v, u] for v in ("0.27.2", "0.28.0"))
        group, target = u[0], u[5:]
        ranks[group].add(r["rank"])
        require(old[:2] == (int(r["legacy_bytes"]), r["legacy_sha256"]) and
                new[:2] == (int(r["compact_bytes"]), r["input_sha256"]), "encoder forecast")
        matches = (old[1] == target, new[1] == target)
        changed = int(old[:2] != new[:2])
        read = int(any(x[2] != r["input_sha256"] for x in (old, new)))
        match = ""
        if group == "A":
            expect(r, earlier_L=int(not matches[0]), earlier_C=int(not matches[1]))
            match = ("neither", "newer_only", "older_only", "both")[2*matches[0] + matches[1]]
            totals[group][match] += 1
            values[u] = (r["payload"], sum(matches))
        else:
            expect(r, earlier_byte_diff=changed, input_sha256=target)
        expect(audit[u], measured=1, panel=group, rank=r["rank"], payload=r["payload"],
               older_bytes=old[0], newer_bytes=new[0], byte_change=changed, read_change=read,
               repeat_change=0, forecast_error=0, s9_error=0, match=match)
        totals[group].update(measured=1, byte_change=changed, read_change=read)
        require((sizes[u] == 0) == (r["payload"] in {sha(b"[]"), sha(b"{}")}), "empty payload")
        shape = "empty" if not sizes[u] else (
            "single_list" if sizes[u] == 1 and shapes[u]["container"] == "list" else "other")
        by_shape[group, shape].update(inputs=1, same_bytes=1-changed, same_value=1-read,
                                      both_match=int(match == "both"))
    for group in "AB":
        totals[group]["projects"] = len(ranks[group])
        overall, = (r for r in s8.csv(APP + "httpx_public_summary.csv")
                    if r["scope"] == "all" and r["panel"] == group)
        expect(overall, **totals[group])
    for r in s8.csv(APP + "httpx_public_shapes.csv"):
        expect(r, **by_shape[r["panel"], r["shape"]])
    sensitivity = [paired(values, locations, sizes, a, b)
                   for b, a in product((False, True), repeat=2)]
    for ref, row in zip(s8.csv(APP + "httpx_public_pairs.csv"), sensitivity, strict=True):
        expect(ref, **row)
    return dict(files=files, calls=2*len(runs), conditions=totals, shapes=[
        dict(panel=g, shape=s, **t) for (g, s), t in sorted(by_shape.items())]), sensitivity


def typed_digest(tree):
    import json
    return sha(json.dumps(tree, ensure_ascii=True, sort_keys=True, allow_nan=False,
                          separators=(",", ":")).encode())


def codec(s8):
    """Use the separate S8 witness, without mapping the anonymous response archive."""
    runs = []
    for name, order in (("forward", 1), ("reverse", -1)):
        r = s8.obj("Statistics/Kombu/" + name + ".json")
        pin(s8.raw(SRC + "kombu_wheels.json"), r["wheels"], "Kombu lock")
        require(r.pop("direction") == order and instant(r.pop("start")) <= instant(r.pop("end"))
                and r["data"]["isolation"] == "read-only-v1", "Kombu receipt")
        cases = r["data"]["records"]
        cases[:] = cases[::order]
        require([x["case"] for x in cases] == ["upstream", "0", "1", "2", "3"], "Kombu cases")
        for x in cases:
            x["results"] = x["results"][::order]
            require([p["binary_type"] for p in x["results"]] == [True, False], "Kombu file order")
        runs.append(r)
    require(runs[0] == runs[1], "Kombu repeats")
    records = runs[0]["data"]["records"]
    require(runs[0]["data"]["stored"]["value"] == records[0]["expected"], "stored fixture")
    collated = {(r["probe"], r["setting"]): r for r in s8.csv(WIT + "consumers.csv")
                if r["decoder"] == "unpackb"}
    require(len(collated) == 8, "probe wires")
    diagnostics = iter(s8.csv(APP + "kombu_receivers.csv"))
    counts, typed = Counter(), {}
    for case in records:
        probe = case["case"]
        reference = case["expected"]
        require(case["stock"]["value"] == reference and case["stock"] == case["results"][0]["decoded"]
                and case["stock_wire_sha256"] == case["results"][0]["wire_sha256"], "stock writer")
        for obs in case["results"]:
            setting = str(obs["binary_type"])
            reading = obs["decoded"]
            match = int(reading["value"] == reference)
            original = runs[0]["stored_wire_sha256"]
            if probe == "upstream":
                counts["fixture_passes"] += match
            else:
                original = case["stock_wire_sha256"]
                source = collated[probe, setting]
                raw = bytes.fromhex(source["hex"])
                pin(raw, obs["wire_sha256"], "probe bytes")
                require(len(raw) == obs["wire_length"], "probe length")
                status, value = decode(source["read"])
                if status == "value":
                    require(reading == dict(status="value", inner=None, value=typed_digest(value)),
                            "typed consumer value")
                    if probe == "2":
                        typed[setting] = value[1][0][1][0]
                else:
                    require(status == "decoder_error" and
                            reading == dict(status="DecodeError", inner=value, value=None),
                            "exception wrapper")
                    counts[value] += 1
                counts["probes_" + setting] += 1
                counts["matches_" + setting] += match
            expect(next(diagnostics), case=probe, binary_type=setting,
                   same_bytes=int(obs["wire_sha256"] == original), matches=match,
                   observed_bytes=obs["wire_length"], status=reading["status"], inner=reading["inner"] or "")
    require(next(diagnostics, None) is None, "codec row count")
    prompts = [s8.raw(WIT + f"prompt{i}.txt").decode().splitlines() for i in (0, 1)]
    diffs = [i for i, (a, b) in enumerate(zip(*prompts, strict=True)) if a != b]
    require(len(diffs) == 2 and diffs[0] + 1 == diffs[1] and
            all("probability of requesting" in prompts[0][k] for k in diffs) and
            [prompts[0][i] for i in diffs] == [prompts[1][j] for j in reversed(diffs)] and
            prompts[0][1:3] == ["Mode A binds True when omitted.", "Mode B binds False when omitted."],
            "witness permutation")
    pool = defaultdict(dict)
    for r in s8.csv(WIT + "replies.csv"):
        i = int(r["prompt"])
        selected = {"A": "True", "B": "False"}[r["choice"]]
        expect(r, setting=selected, variant="new" if selected == "True" else "new_patch")
        require(i in (0, 1) and i not in pool[r["manifest"]], "witness duplicate")
        pool[r["manifest"]][i] = selected
    require(all(set(x) == {0, 1} for x in pool.values()), "witness coverage")
    counts["complete_pairs"] = len(pool)
    counts["false_to_true"] = sum(p[0] == "False" and p[1] == "True" for p in pool.values())
    return dict(receipts=counts, nested_type=typed, versions=runs[0]["data"]["versions"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    with Source() as s8, checked_archive(9) as s9:
        result, pairs = public(s8, s9)
        report = dict(httpx=result, kombu=codec(s8))
    render(HERE / "results/applications.json", pretty(report), args.write)
    render(HERE / "results/site_pairs.csv", tabulate(pairs), args.write)
    print("OK: S9 sites, HTTPX four-run comparison, paired exclusions and Kombu receiver records")


if __name__ == "__main__":
    main()
