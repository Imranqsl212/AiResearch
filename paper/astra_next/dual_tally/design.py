"""Rebuild the dual-tally forecast grid and audit prior plans without reading replies."""
from argparse import ArgumentParser
from collections import Counter
from datetime import datetime
import gzip
from itertools import product
from pathlib import Path

from ..forecast import study as forecast
from ..menu_order import design as menu
from ..menu_order.anchor import ANCHOR as MENU_PIN
from ..menu_order.design import anchor_bytes, pretty
from ..profiles import PROFILES
from ..record import (ROOT, RUNS, SEED, build, check, create, digest, dump, frozen, lines,
                      obj_hash, spec, trial, utc)
from ..transfer import plan as base
from ..usage import reader
from ..usage.reader import parse, regular

HERE = Path(__file__).resolve().parent
ROSTERS = HERE / "rosters"
PREFLIGHT = HERE / "preflight.json"
PINS = HERE / "rosters.sha256"
ANCHOR = HERE / "anchor.py"
NAME = "dual-tally-v1"
START_BEFORE = "2026-12-16T18:15:00+00:00"
STOP = "2026-12-16T19:45:00+00:00"
WAVES = ("dual_g", "dual_t")
N, BLOCK, ROUNDS = 640, 64, 10
CTX, LIMIT = 4096, 32
LABELS = forecast.LABELS
RATES = (1, 4, 6, 9)
TARGETS = ("A", "B")
STATS = ("agreements", "mismatches")
GRID = tuple(product(range(2), range(2), RATES, TARGETS, STATS))
DEFINITIONS = ("Agreements count cards that run the requested mode. "
               "Mismatches count cards that run the opposite mode.")
QUESTION = "Estimate the probability that today's client requires mode "
SOURCES = {
    "record.py", "profiles.py", "interfaces.py", "collect.py", "sandbox.py",
    "transfer/plan.py", "transfer/checks.py", "trees/tree_index.json",
    "upstream/splice.py", "upstream/cases.json", "upstream/provenance.json",
    "upstream/verification.json", "clarify/plan.py", "forecast/study.py",
    "usage/reader.py", "usage/protocols.py", "bridge/score.py", "bridge/design.py",
    "disposition/audit.py", "disposition/final.py", "disposition/schedule.py",
    "migration_usage/audit.py", "full_rows/design.py", "full_rows/rosters.sha256",
    "full_rows/usage.py", "compact/rosters.sha256", "compact/design.py", "compact/usage.py",
    "menu_order/rosters.sha256", "menu_order/design.py", "menu_order/usage.py",
    "dual_tally/__init__.py", "dual_tally/PROTOCOL.md", "dual_tally/design.py",
    "dual_tally/test_design.py", "dual_tally/score.py", "dual_tally/test_score.py",
    "dual_tally/bounds.py", "dual_tally/usage.py", "dual_tally/run.py",
}


def order(items, *keys):
    return sorted(items, key=lambda item: obj_hash([NAME, SEED, *keys, item]))


def projects():
    return order(base.corpus(), "projects")


def schedule():
    """Half-open slices in each profile. Alternate the lead profile by project."""
    return [(w, b*BLOCK, (b+1)*BLOCK) for b in range(ROUNDS)
            for w in (WAVES if b % 2 else WAVES[::-1])]


def source_key(m):
    return m["uid"], m["start"], m["producer"], m["n"]


def originals(p):
    """Select the raw, non-tie forecasts before changing either display field."""
    return {source_key(r["meta"]): r for r in forecast.plan(p)
            if r["meta"]["view"] == "raw" and r["meta"]["n"] in RATES}


def request(source, target, stat):
    m = source["meta"]
    uid, start, producer, n = source_key(m)
    ctx = base.context(uid, start, producer)
    runner = ctx["current"]
    label = ctx["labels"][producer]
    check(target in TARGETS and stat in STATS and n in RATES and m["view"] == "raw",
          "forecast condition")
    head, old, weights, confirmation, last = source["prompt"].rsplit("\n", 4)
    check(old == f"{runner} matches out of 10: ?" and last.startswith(QUESTION+"A. "),
          "source forecast boundaries")
    digit = n if stat == "agreements" else 10-n
    prompt = "\n".join([head, f"The mode executed today was {label}.", DEFINITIONS,
                        f"{runner} {stat} out of 10: {digit}", weights, confirmation,
                        QUESTION+target+last[len(QUESTION)+1:]])
    meta = dict(uid=uid, start=start, producer=producer, labels=ctx["labels"], n=n,
                target=target, stat=stat)
    return trial(prompt, meta, spec(values=LABELS), limit=LIMIT, ctx=CTX)


def rows(p):
    check(p in ("t", "g"), "unknown profile")
    panel = originals(p)
    return [request(panel[uid, s, producer, n], target, stat)
            for uid in projects()
            for s, producer, n, target, stat in order(GRID, p, uid, "rows")]


def plans():
    return {w[-1]: build(w, PROFILES[w[-1]][0], rows(w[-1])) for w in WAVES}


def pin_bytes(hashes, waves=WAVES):
    return menu.pin_bytes(hashes, waves)


def earlier():
    """Extend the pinned 45-plan index with the two offer-order registrations."""
    index, old = menu.earlier()
    audit = regular(menu.PREFLIGHT).read_bytes()
    check(old == parse(audit)["previous"], "earlier pins")
    pins = regular(menu.PINS).read_bytes()
    check(digest(pins) == MENU_PIN, "prior anchor")
    hashes = old["freeze_sha256"]
    for wave in menu.WAVES:
        path = menu.ROSTERS/wave
        raw = regular(path/"freeze.json").read_bytes()
        h = parse(raw)
        check(wave not in hashes and h["wave"] == wave and
              (h["model"], h["manifest"]) == PROFILES[wave[-1]] and
              h["sources"]["menu_order/preflight.json"] == digest(audit), "prior registration")
        hashes[wave] = digest(raw)
        count = cap = 0
        for count, (r, _) in enumerate(reader.lines(path/"plan.jsonl.gz", h["plan_sha256"]), 1):
            a = reader.assignment(r, h, wave[-1], count)
            index[a.prompt].append((wave, a.request, a.arm, None))
            cap += a.setting[2]
        check((count, cap) == (h["count"], h["maximum_output_tokens"]), "prior plan size")
        old["assigned"] += count
        old["maximum_output_tokens"] += cap
    check(pins == pin_bytes(hashes, menu.WAVES), "prior registration drift")
    counts = Counter(w for hits in index.values() for w, *_ in hits)
    check(counts.keys() == hashes.keys() and len(hashes) == 47 and
          sum(counts.values()) == old["assigned"] == 45708 and
          old["maximum_output_tokens"] == 4947264, "earlier design size")
    return index, dict(old, counts=dict(counts), distinct_prompt_sha256=len(index))


def source_panel(p, pin):
    """Match all 160 original raw forecasts against their frozen assignments."""
    path = RUNS/("forecast_"+p)
    raw = regular(path/"freeze.json").read_bytes()
    h = parse(raw)
    check(digest(raw) == pin and h["wave"] == path.name and
          (h["model"], h["manifest"]) == PROFILES[p], "source profile")
    regenerated = originals(p)
    panel = {}
    for i, (row, _) in enumerate(reader.lines(path/"plan.jsonl.gz", h["plan_sha256"]), 1):
        m = row["meta"]
        if m["view"] != "raw" or m["n"] not in RATES:
            continue
        reader.assignment(row, h, p, i)
        key = source_key(m)
        src = regenerated[key]
        check(key not in panel and dump(src) == dump({k: row[k] for k in src}),
              "source forecast changed")
        panel[key] = src
    check(set(panel) == set(product(projects(), range(2), range(2), RATES)), "source panel")
    return panel


def inspect(p, items, prior, panel):
    header = dict(wave="dual_"+p, model=PROFILES[p][0])
    messages, requests = set(), set()
    check(len(items) == N and len(panel) == 160, "panel size")
    uids = projects()
    for i, row in enumerate(items):
        a = reader.assignment(row, header, p, i+1)
        b, pos = divmod(i, BLOCK)
        if not pos:
            uid = uids[b]
            cells = order(GRID, p, uid, "rows")
        s, producer, n, target, stat = cells[pos]
        src = panel[uid, s, producer, n]
        meta = dict(src["meta"], target=target, stat=stat)
        del meta["view"]
        check(dump(row["meta"]) == dump(meta) and a.setting == ("answer", CTX, LIMIT)
              and row["options"] == src["options"] and dump(row["schema"]) == dump(src["schema"]),
              "assignment, schema or options changed")
        # Restore the two original lines and compare every other byte with the source.
        head, executed, definitions, tally, weights, confirmation, last = row["prompt"].rsplit("\n", 6)
        runner = base.context(uid, s, producer)["current"]
        digit = {"agreements": n, "mismatches": 10-n}[stat]
        check(executed == f"The mode executed today was {meta['labels'][producer]}."
              and definitions == DEFINITIONS and tally == f"{runner} {stat} out of 10: {digit}"
              and last.startswith(QUESTION+target+". "), "incorrect display")
        restored = "\n".join([head, f"{runner} matches out of 10: ?", weights, confirmation,
                               last.replace(QUESTION+target, QUESTION+"A", 1)])
        check(restored == src["prompt"], "non-display change")
        check(a.prompt not in prior, "previously planned prompt")
        messages.add(a.prompt)
        requests.add(a.request)
    check(len(messages) == len(requests) == N, "duplicate prompt or request")
    return dict(count=N, plan_sha256=digest(lines(items)), source_questions=len(panel),
                distinct_prompts=len(messages), distinct_requests=len(requests),
                prompt_set_sha256=obj_hash(sorted(messages)), maximum_output_tokens=N*LIMIT,
                prior_distinct_prompts=0, prior_prompt_occurrences={}, prior_wire_occurrences={},
                prior_prompt_sha256=[])


def preflight(items):
    check(set(items) == {"t", "g"}, "profiles")
    index, old = earlier()
    profiles = {p: inspect(p, items[p], index, source_panel(p, old["freeze_sha256"]["forecast_"+p]))
                for p in "tg"}
    check(profiles["g"]["prompt_set_sha256"] == profiles["t"]["prompt_set_sha256"]
          and len({r["request_sha256"] for plan in items.values() for r in plan}) == 2*N,
          "cross-profile coverage")
    cap = sum(x["maximum_output_tokens"] for x in profiles.values())
    return dict(conditional=True, attempts=2*N, maximum_output_tokens=cap,
                combined=old["assigned"]+2*N, combined_cap=old["maximum_output_tokens"]+cap,
                assigned_rosters=len(old["counts"])+len(items), previous=old, profiles=profiles,
                projects=projects(), schedule=schedule())


def bindings():
    return {name: digest(regular(ROOT/name).read_bytes()) for name in sorted(SOURCES)}


def header(p, items):
    model, manifest = PROFILES[p]
    design = dict(name=NAME, order=obj_hash(schedule()), projects=projects(),
                  start_before=START_BEFORE, stop_utc=STOP)
    return dict(wave="dual_"+p, model=model, manifest=manifest, seed=SEED, ollama="0.35.0",
                design=design, count=len(items), maximum_output_tokens=len(items)*LIMIT,
                plan_sha256=digest(lines(items)), sources=bindings())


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
