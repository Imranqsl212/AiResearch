"""Rebuild both C35 panels and check novelty against the 39 earlier plans, without replies."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import gzip
import json
from math import comb
from pathlib import Path

from .. import panel
from ..global_read import check as rules
from ..profiles import PROFILES
from ..record import ROOT, SEED, build, check, create, digest, dump, frozen, lines, obj_hash, utc
from ..usage.protocols import EXPECTED
from ..usage.reader import parse, regular

HERE = Path(__file__).resolve().parent
ROSTERS = HERE / "rosters"
PREFLIGHT = HERE / "preflight.json"
NAME = "complete-c35-executions-v1"
START_BEFORE = "2026-12-16T14:50:00+00:00"
STOP = "2026-12-16T17:05:00+00:00"
ARMS = ("active", "unrelated")
MASKS = tuple(f"{i:010b}" for i in range(1024))
N = 2047
BLOCK = 128
ROUNDS = 16
BINOMIAL = [comb(10, q) for q in range(11)]
EXTRA = {"bridge": "bridge", "reissue": "reissue", "migrations": "migrate",
         "pivots": "pivot", "identity": "identity", "wording": "wording"}


def order(values, *key):
    return sorted(values, key=lambda x: obj_hash([NAME, SEED, *key, x]))


def schedule():
    """Serial half-open offsets within each roster. Each profile starts eight rounds."""
    first = set(order(range(ROUNDS), "first")[:ROUNDS//2])
    return [("rows_"+p, b*BLOCK, min((b+1)*BLOCK, N))
            for b in range(ROUNDS) for p in ("gt" if b in first else "tg")]


def context(p):
    check(p in ("g", "t"), "unknown profile")
    ctx = panel.context(panel.TASKS.index("C35"), 0, int(p == "t"))
    check(ctx["labels"][ctx["producer"]] == "B", "producer letter")
    return ctx


def runners(ctx):
    current = ctx["current"]
    unrelated, = [r for r in ctx["names"] if r != current]
    return current, unrelated


def baseline(ctx, runner):
    """The fixed panel rank-5 history, expressed in display order."""
    return "".join(str(int(rank < 5)) for rank in ctx["ranks"][runner])


def originals(ctx):
    perm = ctx["permutation"][ctx["current"]]
    ids = {"".join(d["bits"][i] for i in perm): d["id"] for d in panel.DECK}
    check(Counter(m.count("1") for m in ids) == {4: 30, 6: 30}, "original support")
    return ids


def request(ctx, p, ids, arm, mask, block):
    """Invert the display permutation. Only the selected executed letters may vary."""
    active, other = runners(ctx)
    key = active if arm == "active" else other
    pattern = [""]*10
    for bit, j in zip(mask, ctx["permutation"][key], strict=True):
        pattern[j] = bit
    code = "".join(pattern)
    a, u = (code, 5) if key == active else (5, code)
    row = panel.render(ctx, "both", "raw", a, u, mask)
    am = mask if key == active else baseline(ctx, active)
    um = mask if key == other else baseline(ctx, other)
    check(row["meta"]["matches"] == am.count("1"), "active match count")
    row["meta"].update(profile=p, block=block, arm=arm, active_mask=am, unrelated_mask=um,
                       other=um.count("1"), original_id=ids.get(am),
                       shared=mask == baseline(ctx, key))
    return row


def rows(p):
    ctx = context(p)
    ids = originals(ctx)
    fixed = baseline(ctx, runners(ctx)[1])
    masks = {"active": order(MASKS, p, "active"),
             "unrelated": order((m for m in MASKS if m != fixed), p, "unrelated")}
    result = []
    for b in range(ROUNDS):
        subset = [(a, m) for a in ARMS for m in masks[a][64*b:64*(b+1)]]
        for arm, mask in order(subset, p, "mix", b):
            result.append(request(ctx, p, ids, arm, mask, b))
    check(len(result) == N == len({r["prompt"] for r in result}), "duplicate or missing message")
    check(sum(r["meta"]["shared"] for r in result) == 1, "missing intersection")
    return result


def plans():
    return {p: build("rows_"+p, PROFILES[p][0], rows(p)) for p in "gt"}


def earlier():
    """Read only registrations and decompressed plan bytes, including unsent assignments."""
    folders = [ROOT/"runs"/name for name in EXPECTED]
    folders.extend(ROOT/study/"rosters"/(stem+"_"+p)
                   for study, stem in EXTRA.items() for p in "gt")
    hashes, index = {}, defaultdict(list)
    calls = limit = 0
    for folder in sorted(folders):
        header = regular(folder/"freeze.json").read_bytes()
        h = parse(header)
        wave = folder.name
        check(h["wave"] == wave and wave not in hashes, "earlier wave")
        hashes[wave] = digest(header)
        raw = gzip.decompress(regular(folder/"plan.jsonl.gz").read_bytes())
        check(digest(raw) == h["plan_sha256"], "earlier plan changed "+wave)
        items = raw.splitlines()
        check(len(items) == h["count"], "earlier length "+wave)
        calls += len(items)
        limit += h["maximum_output_tokens"]
        for line in items:
            r = json.loads(line)
            sha = digest(r["prompt"])
            check(sha == r["prompt_sha256"], "earlier prompt changed "+wave)
            m = r["meta"]
            index[sha].append((wave, r["request_sha256"], m.get("arm"), m.get("row")))
    check((len(hashes), calls, limit) == (39, 39678, 4523392), "earlier design size")
    return index, dict(freeze_sha256=hashes, assigned=calls, maximum_output_tokens=limit,
                       distinct_prompt_sha256=len(index))


def primary(m):
    return m["arm"] == "active" and m["matches"] in (4, 6) and m["original_id"] is None


def predictions(p, word):
    rule = rules.SIMPLE[p]
    return dict(simple=rules.simple(word, rule), constant=rule[-1],
                shared=rules.shared(p, rules.concentration(word) >= 7, lambda i: word[i-1]))


def inspect(p, items, prior):
    seen, same, old, repeats = Counter(), Counter(), [], []
    new = []
    triggers = {key: Counter() for key in ("simple", "shared", "different")}
    for r in items:
        m = r["meta"]
        sha = r["prompt_sha256"]
        hits = prior.get(sha, ())
        seen.update(w for w, *_ in hits)
        same.update(w for w, req, *_ in hits if req == r["request_sha256"])
        if m["original_id"] is not None:
            check(("panel_"+p, r["request_sha256"], "raw", m["original_id"]) in hits,
                  "original panel wire mismatch")
            old.append(sha)
        elif primary(m):
            check(not hits, "primary prompt already planned "+sha)
            guesses = predictions(p, rules.executed(r["prompt"]))
            q = str(m["matches"])
            for key in ("simple", "shared"):
                triggers[key][q] += guesses[key] != guesses["constant"]
            triggers["different"][q] += guesses["simple"] != guesses["shared"]
            new.append((q, sha))
        elif hits:
            check(any(w == "panel_"+p and req == r["request_sha256"] for w, req, *_ in hits),
                  "previous message lacks same-profile panel request")
            repeats.append(sha)
    freq = Counter(q for q, _ in new)
    check(freq == {"4": 180, "6": 180}, "novel primary rows")
    check(len(old) == 60 and len(repeats) == 7, "overlap count")
    check(triggers["simple"] == dict.fromkeys(("4", "6"), 10 if p == "g" else 4), "trigger count")
    check(same == {"panel_"+p: 72, "reissue_"+p: 76 if p == "g" else 54, "cycle_"+p: 6},
          "repeat sources")
    masks = dict(zip(ARMS, [baseline(context(p), key) for key in runners(context(p))], strict=True))
    return dict(plan_sha256=digest(lines(items)), distinct=len(items), original=len(old),
                other_prior=len(repeats), no_prior_prompt=len(items)-len(old)-len(repeats),
                prior_prompt_occurrences=dict(seen), prior_wire_occurrences=dict(same),
                primary=dict(by_q=dict(freq), previous_prompt_hits=0, triggers=triggers,
                             sorted_prompt_hashes_sha256=obj_hash(sorted(sha for _, sha in new))),
                fixed_masks=masks)


def preflight(items):
    index, old = earlier()
    profiles = {p: inspect(p, items[p], index) for p in "gt"}
    n = sum(len(plan) for plan in items.values())
    cap = sum(r["options"]["num_predict"] for plan in items.values() for r in plan)
    check(len({r["prompt_sha256"] for plan in items.values() for r in plan}) == n == 4094
          and cap == 131008, "distinct messages or token limit")
    return dict(conditional=True, profiles=profiles, attempts=n, maximum_output_tokens=cap,
                combined=old["assigned"]+n, combined_cap=old["maximum_output_tokens"]+cap,
                assigned_rosters=41, arm_sizes_by_q=BINOMIAL, previous=old, schedule=schedule())


def header(p, items):
    paths = set(panel.SOURCES_PANEL) | {
        "global_read/check.py", "bridge/score.py", "usage/protocols.py", "usage/reader.py",
        "wording/rosters.sha256", "wording/usage.py", "full_rows/PROTOCOL.md",
        "full_rows/__init__.py", "full_rows/design.py", "full_rows/preflight.json",
        "full_rows/run.py", "full_rows/score.py", "full_rows/test_rows.py", "full_rows/usage.py",
        "full_rows/test_usage.py", "full_rows/shape.py", "full_rows/verify_shape.py", "full_rows/test_shape.py"}
    sources = {name: digest(regular(ROOT/name).read_bytes()) for name in sorted(paths)}
    spec = dict(name=NAME, order=obj_hash(schedule()), start_before=START_BEFORE, stop_utc=STOP)
    model, manifest = PROFILES[p]
    return dict(wave="rows_"+p, model=model, manifest=manifest, seed=SEED, ollama="0.35.0",
                design=spec, count=len(items), maximum_output_tokens=len(items)*32,
                plan_sha256=digest(lines(items)), sources=sources)


def verify(make=False, *, check_only=False, write_preflight=False):
    check(not (make and (check_only or write_preflight)), "choose one operation")
    both = plans()
    audit = preflight(both)
    expected = (json.dumps(audit, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()
    if write_preflight:
        check(not ROSTERS.exists(), "already registered")
        create(PREFLIGHT, expected)
    check(regular(PREFLIGHT).read_bytes() == expected, "preflight changed")
    if not (check_only or write_preflight):
        for p, items in both.items():
            h = header(p, items)
            path = ROSTERS/h["wave"]
            if make:
                stamp = utc()
                check(stamp < START_BEFORE, "late freeze")
                path.mkdir(parents=True, exist_ok=False)
                create(path/"plan.jsonl.gz", gzip.compress(lines(items), mtime=0))
                create(path/"freeze.json", json.dumps(dict(h, frozen_utc=stamp),
                                                       indent=2, sort_keys=True)+"\n")
            actual, plan = frozen(path)
            check(actual.pop("frozen_utc") < START_BEFORE and actual == h and plan == items,
                  "registration drift")
    return {k: v for k, v in audit.items() if k not in ("previous", "profiles", "schedule")}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preflight", action="store_true")
    mode.add_argument("--write-preflight", action="store_true")
    mode.add_argument("--freeze", action="store_true")
    args = parser.parse_args()
    print(dump(verify(args.freeze, check_only=args.preflight, write_preflight=args.write_preflight)))
