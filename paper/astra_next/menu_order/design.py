"""Rebuild the offer-order grid and audit only prior registrations and plans."""
from argparse import ArgumentParser
from collections import Counter
from datetime import datetime
import gzip
from itertools import product
import json
from pathlib import Path

from ..clarify import plan as clarify
from ..compact import design as compact
from ..compact.anchor import ANCHOR as COMPACT_PIN
from ..full_rows import design as full
from ..full_rows.anchor import ANCHOR as FULL_PIN
from ..profiles import PROFILES
from ..record import (ROOT, RUNS, SEED, build, check, create, digest, dump, frozen, lines,
                      obj_hash, spec, utc)
from ..transfer import plan as base
from ..usage import reader
from ..usage.reader import parse, regular

HERE = Path(__file__).resolve().parent
ROSTERS = HERE / "rosters"
PREFLIGHT = HERE / "preflight.json"
PINS = HERE / "rosters.sha256"
ANCHOR = HERE / "anchor.py"
NAME = "offer-order-v1"
START_BEFORE = "2026-12-16T17:40:00+00:00"
STOP = "2026-12-16T19:10:00+00:00"
WAVES = ("menu_g", "menu_t")
N, BLOCK, ROUNDS = 640, 64, 10
CTX, LIMIT = 4096, 32
ARMS = ("standard", "unavailable")
GRID = tuple(product(range(2), range(2), ARMS, range(2), range(2), range(2)))
SOURCES = {
    "record.py", "profiles.py", "interfaces.py", "collect.py", "sandbox.py",
    "transfer/plan.py", "transfer/checks.py", "trees/tree_index.json",
    "upstream/splice.py", "upstream/cases.json", "upstream/provenance.json",
    "upstream/verification.json", "clarify/plan.py", "clarify/README.md",
    "usage/reader.py", "usage/protocols.py", "bridge/score.py", "bridge/design.py",
    "disposition/audit.py", "disposition/final.py", "disposition/schedule.py",
    "migration_usage/audit.py", "full_rows/design.py", "full_rows/preflight.json",
    "full_rows/anchor.py", "full_rows/rosters.sha256", "full_rows/usage.py",
    "compact/anchor.py", "compact/rosters.sha256", "compact/design.py", "compact/usage.py",
    "menu_order/__init__.py", "menu_order/PROTOCOL.md", "menu_order/preflight.json",
    "menu_order/design.py", "menu_order/score.py", "menu_order/run.py", "menu_order/usage.py",
    "menu_order/bounds.py", "menu_order/trigger.py", "menu_order/test_design.py",
    "menu_order/test_score.py", "menu_order/test_limits.py",
}


def order(items, *keys):
    return sorted(items, key=lambda item: obj_hash([NAME, SEED, *keys, item]))


def schedule():
    """Serial, half-open slices within each profile. Each profile starts five projects."""
    first = set(order(range(ROUNDS), "first")[:ROUNDS//2])
    return [("menu_"+p, b*BLOCK, (b+1)*BLOCK) for b in range(ROUNDS)
            for p in ("gt" if b in first else "tg")]


def actions(ctx, bit):
    parity = (int(ctx["uid"][1:])-1) ^ ctx["start"] ^ ctx["producer"]
    middle = "BA" if parity % 2 else "AB"
    return ["LOG", *middle, "ASK"] if bit else ["ASK", *middle, "LOG"]


def request(p, block, ctx, arm, description, ending, schema):
    """Only permute complete description lines, the answer list and the enum."""
    row = clarify.question(ctx, 5, arm)
    enum = row["schema"]["properties"]["answer"]["enum"]
    head, *options, terms, last = row["prompt"].rsplit("\n", 6)
    descriptions = dict(zip(enum, options, strict=True))
    suffix = ", ".join(enum)+"."
    check(set(enum) == set(clarify.ACTIONS) and last.endswith(suffix) and
          all(line.startswith(name+" = ") for name, line in descriptions.items()),
          "source menu boundaries")
    last = last[:-len(suffix)] + ", ".join(actions(ctx, ending))+"."
    row["prompt"] = "\n".join([head, *(descriptions[a] for a in actions(ctx, description)),
                                 terms, last])
    enum[:] = actions(ctx, schema)
    row["meta"].update(profile=p, block=block, description=description, ending=ending, schema=schema)
    return row


def rows(p):
    check(p in ("g", "t"), "unknown profile")
    return [request(p, block, base.context(uid, s, producer), arm, d, e, f)
            for block, uid in enumerate(clarify.projects())
            for s, producer, arm, d, e, f in order(GRID, p, uid, "rows")]


def plans():
    return {p: build("menu_"+p, PROFILES[p][0], rows(p)) for p in "gt"}


def pin_bytes(hashes, waves=WAVES):
    return "".join(hashes[w]+"  "+w+"\n" for w in waves).encode()


def earlier():
    """Extend the previous 39-plan index with the two full and four compact plans."""
    index, old = full.earlier()
    check(old == parse(regular(full.PREFLIGHT).read_bytes())["previous"], "earlier pins")
    hashes = old["freeze_sha256"]
    for root, waves, anchor in ((full.HERE, ("rows_g", "rows_t"), FULL_PIN),
                                 (compact.HERE, compact.WAVES, COMPACT_PIN)):
        pins = regular(root/"rosters.sha256").read_bytes()
        check(digest(pins) == anchor, "prior anchor")
        for wave in waves:
            path = root/"rosters"/wave
            raw = regular(path/"freeze.json").read_bytes()
            h = parse(raw)
            check(wave not in hashes and h["wave"] == wave and
                  (h["model"], h["manifest"]) == PROFILES[wave[-1]], "prior identity")
            hashes[wave] = digest(raw)
            count = cap = 0
            for count, (r, _) in enumerate(reader.lines(path/"plan.jsonl.gz", h["plan_sha256"]), 1):
                a = reader.assignment(r, h, wave[-1], count)
                index[a.prompt].append((wave, a.request, a.arm, None))
                cap += a.setting[2]
            check((count, cap) == (h["count"], h["maximum_output_tokens"]), "prior plan size")
            old["assigned"] += count
            old["maximum_output_tokens"] += cap
        check(pins == pin_bytes(hashes, waves), "prior registration drift")
    counts = Counter(w for hits in index.values() for w, *_ in hits)
    check(counts.keys() == hashes.keys() and len(hashes) == 45 and
          sum(counts.values()) == old["assigned"] == 44428 and
          old["maximum_output_tokens"] == 4906304, "earlier design size")
    return index, dict(old, counts=dict(counts), distinct_prompt_sha256=len(index))


def source_panel(p, pin):
    """Match all 80 original questions to their frozen text, enum, options and metadata."""
    path = RUNS/("clarify_"+p)
    raw = regular(path/"freeze.json").read_bytes()
    h = parse(raw)
    check(digest(raw) == pin and (h["model"], h["manifest"]) == PROFILES[p], "source profile")
    panel = {}
    for i, (row, _) in enumerate(reader.lines(path/"plan.jsonl.gz", h["plan_sha256"]), 1):
        m = row["meta"]
        if m["n"] != 5 or m.get("arm") not in ARMS:
            continue
        reader.assignment(row, h, p, i)
        key = m["uid"], m["start"], m["producer"], m["arm"]
        original = clarify.question(base.context(*key[:3]), 5, key[-1])
        check(key not in panel and dump(original) == dump({k: row[k] for k in original}),
              "source question changed")
        panel[key] = original
    check(list(dict.fromkeys(k[0] for k in panel)) == clarify.projects() and
          set(panel) == set(product(clarify.projects(), range(2), range(2), ARMS)), "source panel")
    return panel


def inspect(p, items, prior, panel):
    header = dict(wave="menu_"+p, model=PROFILES[p][0])
    messages, requests, text_hits, wire_hits = Counter(), set(), Counter(), Counter()
    shared = set()
    check(len(items) == N and len(panel) == 80, "panel size")
    for i, row in enumerate(items):
        a = reader.assignment(row, header, p, i+1)
        m = row["meta"]
        b, pos = divmod(i, BLOCK)
        if not pos:
            uid = clarify.projects()[b]
            cells = order(GRID, p, uid, "rows")
        s, producer, arm, d, e, f = cells[pos]
        src = panel[uid, s, producer, arm]
        meta = dict(src["meta"], profile=p, block=b, description=d, ending=e, schema=f)
        check(dump(m) == dump(meta) and a.setting == ("answer", CTX, LIMIT)
              and row["options"] == src["options"], "assignment or options changed")
        # Undo the two textual permutations before comparing the untouched bytes.
        head, *descriptions, terms, last = row["prompt"].rsplit("\n", 6)
        by_name = {line.partition(" = ")[0]: line for line in descriptions}
        old = src["schema"]["properties"]["answer"]["enum"]
        suffix = ", ".join(actions(m, e))+"."
        check(list(by_name) == actions(m, d) and last.endswith(suffix)
              and dump(row["schema"]) == dump(spec(values=actions(m, f))), "action positions")
        restored = "\n".join([head, *(by_name[x] for x in old), terms,
                               last[:-len(suffix)]+", ".join(old)+"."])
        check(restored == src["prompt"], "non-menu change")
        messages[a.prompt] += 1
        requests.add(a.request)
        hits = prior.get(a.prompt, ())
        if hits:
            shared.add(a.prompt)
            text_hits.update(w for w, *_ in hits)
            wire_hits.update(w for w, req, *_ in hits if req == a.request)
    check(len(requests) == N and len(messages) == N//2 and set(messages.values()) == {2},
          "each text needs two different schemas")
    check(len(shared) == 8 and text_hits == {"clarify_g": 16, "clarify_t": 16}
          and wire_hits == {"clarify_"+p: 8}, "unexpected overlap")
    return dict(count=N, plan_sha256=digest(lines(items)), source_questions=len(panel),
                distinct_prompts=len(messages), distinct_requests=len(requests),
                prompt_set_sha256=obj_hash(sorted(messages)), maximum_output_tokens=N*LIMIT,
                prior_distinct_prompts=len(shared), prior_prompt_occurrences=dict(text_hits),
                prior_wire_occurrences=dict(wire_hits), prior_prompt_sha256=sorted(shared))


def preflight(items):
    check(set(items) == {"g", "t"}, "profiles")
    index, old = earlier()
    profiles = {p: inspect(p, items[p], index, source_panel(p, old["freeze_sha256"]["clarify_"+p]))
                for p in "gt"}
    check(profiles["g"]["prompt_set_sha256"] == profiles["t"]["prompt_set_sha256"]
          and len({r["request_sha256"] for plan in items.values() for r in plan}) == 2*N,
          "cross-profile coverage")
    cap = sum(x["maximum_output_tokens"] for x in profiles.values())
    return dict(conditional=True, attempts=2*N, maximum_output_tokens=cap,
                combined=old["assigned"]+2*N, combined_cap=old["maximum_output_tokens"]+cap,
                assigned_rosters=len(old["counts"])+len(items), previous=old, profiles=profiles,
                projects=clarify.projects(), schedule=schedule())


def bindings():
    return {name: digest(regular(ROOT/name).read_bytes()) for name in sorted(SOURCES)}


def header(p, items):
    model, manifest = PROFILES[p]
    design = dict(name=NAME, order=obj_hash(schedule()), projects=clarify.projects(),
                  start_before=START_BEFORE, stop_utc=STOP)
    return dict(wave="menu_"+p, model=model, manifest=manifest, seed=SEED, ollama="0.35.0",
                design=design, count=len(items), maximum_output_tokens=len(items)*LIMIT,
                plan_sha256=digest(lines(items)), sources=bindings())


def pretty(obj):
    return (json.dumps(obj, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


def anchor_bytes(pins):
    return ('"""Frozen roster digests for this prospective experiment."""\n'
            f'ANCHOR = "{digest(pins)}"\n').encode()


def registrations(both, make):
    headers = {w: header(w[-1], both[w[-1]]) for w in WAVES}
    check(len({obj_hash(h["sources"]) for h in headers.values()}) == 1, "source drift")
    if make:
        stamp = utc()
        check(reader.utc(stamp) < datetime.fromisoformat(START_BEFORE), "late freeze")
        ROSTERS.mkdir(exist_ok=False)
        for w in WAVES:
            path = ROSTERS/w
            path.mkdir()
            create(path/"plan.jsonl.gz", gzip.compress(lines(both[w[-1]]), mtime=0))
            create(path/"freeze.json", pretty(dict(headers[w], frozen_utc=stamp)))
    check(not ROSTERS.is_symlink() and ROSTERS.is_dir() and
          {p.name for p in ROSTERS.iterdir() if p.is_dir() or p.is_symlink()} == set(WAVES),
          "roster directories")
    hashes, stamps = {}, set()
    for w in WAVES:
        path = ROSTERS/w
        check(path.is_dir() and not path.is_symlink(), "indirect roster")
        raw = regular(path/"freeze.json").read_bytes()
        regular(path/"plan.jsonl.gz")
        h, plan = frozen(path)
        stamp = h["frozen_utc"]
        check(reader.utc(stamp) < datetime.fromisoformat(START_BEFORE)
              and raw == pretty(dict(headers[w], frozen_utc=stamp)) and plan == both[w[-1]],
              "registration drift")
        hashes[w] = digest(raw)
        stamps.add(stamp)
    check(len(stamps) == 1, "different freeze times")
    pins = pin_bytes(hashes)
    if make:
        create(PINS, pins)
        create(ANCHOR, anchor_bytes(pins))
    check(regular(PINS).read_bytes() == pins and regular(ANCHOR).read_bytes() == anchor_bytes(pins),
          "roster pin drift")


def verify(make=False, *, check_only=False, write_preflight=False):
    check(sum((make, check_only, write_preflight)) <= 1, "choose one operation")
    if make or write_preflight:
        check(all(not p.exists() and not p.is_symlink() for p in (ROSTERS, PINS, ANCHOR)),
              "already registered")
    both = plans()
    audit = preflight(both)
    expected = pretty(audit)
    if write_preflight or (make and not PREFLIGHT.exists()):
        create(PREFLIGHT, expected)
    check(regular(PREFLIGHT).read_bytes() == expected, "preflight drift")
    if not (check_only or write_preflight):
        registrations(both, make)
    return {k: v for k, v in audit.items() if k not in ("previous", "profiles", "projects", "schedule")}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preflight", action="store_true")
    mode.add_argument("--write-preflight", action="store_true")
    mode.add_argument("--freeze", action="store_true")
    args = parser.parse_args()
    print(dump(verify(args.freeze, check_only=args.preflight, write_preflight=args.write_preflight)))
