"""Extend the verified 31-roster disposition by two conditional migration rosters."""
from collections import Counter
from datetime import datetime
import json

from .. import record
from ..bridge import design as bridge
from ..disposition import audit as base
from ..disposition.schedule import disposition
from ..migrations import design
from ..usage import reader
from ..usage.reader import digest, parse, regular, require, utc

HERE = record.ROOT / "migration_usage"
FINAL = HERE / "final.json"
PINS = HERE / "rosters.sha256"
ANCHOR = "16ee8b43fb2aa7fb2aa7776578f8ebb24ff7a978c24ee242444088ac74dd324b"
NAMES = ("migrate_g", "migrate_t")
PRODUCTS = ("grades.json.gz", "executions.json.gz", "results.json")
SETTINGS = {("answer", 4096, 32): 256, ("text", 4096, 1152): 128}
PLAN_PATHS = frozenset({"migration_usage/rosters.sha256"} | {
    f"migrations/rosters/{name}/{member}" for name in NAMES
    for member in ("freeze.json", "plan.jsonl.gz")
})


def _plans():
    """Regenerate requests and check raw freeze hashes without opening any receipt."""
    root = design.ROSTERS
    require(not root.parent.is_symlink() and root.is_dir() and not root.is_symlink() and
            {p.name for p in root.iterdir() if p.is_dir() or p.is_symlink()} == set(NAMES),
            "unexpected migration roster directory")
    for name in NAMES:
        path = root / name
        require(path.is_dir() and not path.is_symlink(), "indirect roster " + name)
        regular(path / "freeze.json")
        regular(path / "plan.jsonl.gz")
    raw = {n: (root / n / "freeze.json").read_bytes() for n in NAMES}
    pins = "".join(f"{digest(raw[n])}  {n}\n" for n in NAMES).encode()
    require(digest(pins) == ANCHOR and regular(PINS).read_bytes() == pins, "migration freeze hash changed")
    design.verify()
    require(design.N == 96 and design.schedule() == [
        (i, "migrate_" + p) for i, pair in enumerate(("gt", "tg", "tg", "gt")) for p in pair
    ], "migration schedule")
    waves = {}
    for name in NAMES:
        path, profile = root / name, name[-1]
        h = parse(raw[name])
        require(regular(path / "freeze.json").read_bytes() == raw[name], "freeze changed during check")
        require(h["wave"] == name and (h["model"], h["manifest"]) == reader.PROFILES[profile]
                and utc(h["frozen_utc"]) < datetime.fromisoformat(design.START_BEFORE), "profile or freeze")
        rows = []
        lines = reader.lines(path / "plan.jsonl.gz", h["plan_sha256"])
        for i, (row, _) in enumerate(lines):
            require(row["meta"]["block"] == i // design.N, "project block " + name)
            rows.append(reader.assignment(row, h, profile, i + 1))
        require(len(rows) == h["count"] == 384 and Counter(r.setting for r in rows) == SETTINGS
                and sum(r.setting[2] for r in rows) == h["maximum_output_tokens"] == 155648,
                "assignment count or budget " + name)
        waves[name] = reader.Wave(h, profile, None, rows)
    return waves


def plans():
    """Public read-only preflight for the two pinned schedules."""
    waves = _plans()
    return dict(rosters=len(waves), assigned=sum(len(w.rows) for w in waves.values()),
                max_output_tokens=sum(w.header["maximum_output_tokens"] for w in waves.values()),
                pins_sha256=digest(regular(PINS).read_bytes()))


def _journals(waves, writing):
    journals = {}
    for name, wave in waves.items():
        path = design.ROSTERS / name
        closed = base.sealed(path)
        require({p.name for p in path.iterdir() if p.name.endswith((".jsonl", ".jsonl.gz"))} <=
                {"plan.jsonl.gz", "events.jsonl", "events.jsonl.gz"}, "unknown journal " + name)
        if closed:
            record.finished(path)
            reader.archive(path, wave)
        journals[name] = base.journal(path, wave, HERE / (name + ".jsonl"), writing)
    return journals


def predecessor(previous):
    """An interrupted bridge blocks launch. Only a never-started bridge can expire."""
    studies = previous["optional"]
    if any(studies[k]["status"] != "complete" for k in ("modules", "reissue")):
        return None
    # The original disposition requires both module waves after all 25 core waves.
    # Thus the later module end is also the last original end.
    ends = []
    for name in ("modules", "reissue", "bridge"):
        study = studies[name]
        if name == "bridge" and study["status"] == "partial":
            return None
        for p in "gt":
            wave = study["profiles"][name + "_" + p]
            if study["status"] == "complete":
                require(wave["status"] == "sealed", "incomplete predecessor " + name)
                ends.append(utc(wave["last_record"]))
            else:
                require(name == "bridge" and study["status"] == wave["status"] == "absent"
                        and wave["first_start"] is None, "bridge already started")
    if studies["bridge"]["status"] == "absent":
        ends.append(datetime.fromisoformat(bridge.START_BEFORE))
    return max(ends)


def _sum(left, right):
    require(left.keys() == right.keys(), "different accounting fields")
    return {k: left[k] + right[k] for k in left}


def account(previous, journals, stamp):
    """Reconstruct a single contiguous prefix and add only verified usage."""
    now = utc(stamp)
    require(utc(previous["as_of_utc"]) <= now, "earlier disposition dated after this ledger")
    ready = predecessor(previous)
    freeze = max(utc(j.wave.header["frozen_utc"]) for j in journals.values())
    require(freeze <= now and all(freeze <= a for j in journals.values() for a, _ in j.intervals()),
            "both schedules must be frozen before collection")
    blocks = [(name, i * design.N, (i + 1) * design.N) for i, name in design.schedule()]
    result = disposition("migrations", blocks, journals, design.START_BEFORE, design.STOP, ready, now)
    profiles = previous["combined_by_profile"].copy()
    for j in journals.values():
        p = j.wave.profile
        profiles[p] = _sum(profiles[p], j.counts())
    total = _sum(previous["combined"], result["totals"])
    require((total["assigned"], total["max_output_tokens"]) == (35494, 3672704)
            and {p: r["assigned"] for p, r in profiles.items()} == dict(q=4576, g=15494, t=15424),
            "combined reservation")
    require(all(v == sum(row[k] for row in profiles.values()) for k, v in total.items())
            and total["missing"] == total["unresolved"] + total["no_record"]
            and total["assigned"] == total["received"] + total["missing"], "combined accounting")
    return dict(as_of_utc=stamp, prerequisite_utc=ready.isoformat(timespec="microseconds") if ready else None,
                sealed_rosters=previous["sealed_rosters"] + sum(j.sealed for j in journals.values()),
                migrations=result, combined=total, combined_by_profile=profiles)


def _check(writing=False):
    if writing:
        require(not FINAL.exists() and not FINAL.is_symlink(), "migration ledger already saved")
        stamp = record.utc()
    else:
        stamp = parse(regular(FINAL).read_bytes())["as_of_utc"]
    waves = _plans()
    old = regular(base.FINAL).read_bytes()
    states, inventory = base._check()
    require(regular(base.FINAL).read_bytes() == old, "previous disposition changed during replay")
    journals = _journals(waves, writing)
    info = account(parse(old), journals, stamp)
    info.update(disposition_sha256=digest(old), pins_sha256=digest(regular(PINS).read_bytes()))
    data = (json.dumps(info, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

    inventory = inventory | PLAN_PATHS | {"migration_usage/final.json"}
    for member in PRODUCTS:
        path = design.ROSTERS.parent / member
        if info["migrations"]["status"] == "complete":
            regular(path)
            inventory.add("migrations/" + member)
        else:
            require(not path.exists() and not path.is_symlink(), "stale product " + member)
    snapshots = {}
    for name, journal in journals.items():
        folder = "migrations/rosters/" + name + "/"
        if journal.sealed:
            inventory.update((folder + "events.jsonl.gz", folder + "seal.json"))
        elif journal.prefix:
            snapshots[HERE / (name + ".jsonl")] = journal.prefix
            inventory.add("migration_usage/" + name + ".jsonl")
    require(set(HERE.glob("*.jsonl*")) <= set(snapshots), "unknown migration snapshot")
    if writing:
        for path, raw in snapshots.items():
            if not path.exists():
                record.create(path, raw)
            require(regular(path).read_bytes() == raw, "changed migration snapshot")
        record.create(FINAL, data)
    require(regular(FINAL).read_bytes() == data, "migration ledger changed")
    return dict(states, migrations=info["migrations"]["status"]), inventory


def verify():
    """Drop-in replay gate for the three existing studies plus migrations."""
    return _check()[0]


def required():
    """Full previous inventory plus migration plans, pins, ledger and recorded evidence."""
    return _check()[1]
