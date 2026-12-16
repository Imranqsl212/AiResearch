"""Verify the precommitted 25 required waves and all three conditional schedules."""
from datetime import datetime
import gzip
import json

from .. import record
from ..bridge import design as bridge
from ..integrity import check as integrity
from ..module_scope import plan as modules
from ..reissue import design as reissue
from ..usage import reader
from ..usage.__main__ import outputs
from ..usage.reader import digest, parse, regular, require, utc
from ..usage.report import report
from .schedule import Journal, disposition, interrupted, totals

ROOT = record.ROOT
HERE = ROOT/"disposition"
FINAL = HERE/"final.json"
# These four schedules are outside integrity/rosters.sha256.
EXTRA = {
    "bridge_g": "b1ee6f53272aaafc639b675ecef4a440f607d2a1a4bd326b14dbad650c445acf",
    "bridge_t": "ffc95f683a2049d9da0421bff11c044a030b866a28d193d9a006c595432127fa",
    "reissue_g": "9e61372cf12600967cd3924db1c22da52320eedc8c3514c73258b25866bed1a5",
    "reissue_t": "bcb84675f59734bb5a53cd808a37ea91013d011da4e16ed84ff9b38380f19e73",
}
PRODUCTS = {
    "modules": ("module_scope/summary.json", "module_scope/executions.json.gz", "module_scope/grades.json.gz",
                "recount_edges/modules.json", "recount_edges/modules.jsonl.gz", "consistency_edit/modules.json"),
    "bridge": ("bridge/results.json",),
    "reissue": ("reissue/results.json",),
}


def folder(name):
    return (ROOT/name.split("_")[0]/"rosters" if name in EXTRA else ROOT/"runs")/name


def sealed(path):
    """The *only* complete representation is a matching archive and seal."""
    require(path.is_dir() and not path.is_symlink(), "missing roster "+path.name)
    for member in ("freeze.json", "plan.jsonl.gz"):
        regular(path/member)
    present = {p.name for p in path.iterdir() if p.name.startswith(("events", "seal"))}
    if "seal.json" in present:
        require(present == {"events.jsonl.gz", "seal.json"}, "ambiguous archive "+path.name)
        regular(path/"events.jsonl.gz")
        regular(path/"seal.json")
        return True
    require(not present or present == {"events.jsonl"}, "unsealed archive "+path.name)
    if present:
        regular(path/"events.jsonl")
    return False


def audit_original():
    """Use the original validators, also when a single module profile has sealed."""
    pins = integrity.rosters()
    required = {k for k in pins if not k.startswith("modules_")}
    complete = {k for k in pins if sealed(folder(k))}
    require(len(required) == 25 and required <= complete, "missing mandatory waves "+str(sorted(required-complete)))
    mode = "complete" if len(complete) == 27 else "partial"
    integrity.verify(mode == "complete")
    if mode == "partial":
        # integrity.verify(False) already replayed *all* plans and sources.
        for name in sorted(complete):
            record.finished(folder(name))
    waves = reader.load(ROOT, mode)
    require({w.name for w in waves} == set(pins), "unrecognized run directory")
    for name, expected in outputs(report(waves, mode)).items():
        require(regular(ROOT/"usage"/name).read_bytes() == expected, "changed usage/"+name)
    for w in waves:
        for r in w.receipts or ():
            spec = w.study
            require(not spec.opens or datetime.fromisoformat(spec.opens) <= r.start, "early start "+w.name)
            require(not spec.closes or r.start < datetime.fromisoformat(spec.closes), "late start "+w.name)
    return {w.name:w for w in waves}, mode


def outside():
    """The bridge header has a structured design. Both extra studies have pinned generators."""
    for name, pin in EXTRA.items():
        require(digest(regular(folder(name)/"freeze.json").read_bytes()) == pin, "changed freeze "+name)
    for root in (bridge.ROSTERS, reissue.ROSTERS):
        require(not root.is_symlink() and {p.name for p in root.iterdir() if p.is_dir()} ==
                {n for n in EXTRA if folder(n).parent == root}, "unknown extra wave")
    bridge.verify()
    draw = reissue.verify()
    waves = {}
    for name in EXTRA:
        path = folder(name)
        closed = sealed(path)
        h, items = record.frozen(path)
        profile = name[-1]
        rows = [reader.assignment(row, h, profile, pos) for pos,row in enumerate(items, 1)]
        wave = reader.Wave(h, profile, None, rows)
        if closed:
            record.finished(path)
            reader.archive(path, wave)
        waves[name] = wave
    return waves, draw


def journal(path, wave, copy, writing):
    """Snapshot in disposition/, keeping the original ignored journal untouched."""
    live = path/"events.jsonl"
    require(not live.is_symlink() and not copy.is_symlink(), "indirect journal "+wave.name)
    if wave.events_sha256 is not None:
        require(not live.exists() and not copy.exists(), "sealed wave and prefix "+wave.name)
        return Journal(wave)
    if writing:
        if live.exists():
            raw = regular(live).read_bytes()
            if copy.exists():
                require(regular(copy).read_bytes() == raw, "different prefix already saved "+wave.name)
            return interrupted(wave, raw)
        require(not copy.exists(), "no original journal for saved prefix "+wave.name)
    elif copy.exists():
        raw = regular(copy).read_bytes()
        if live.exists():
            require(regular(live).read_bytes() == raw, "changed live journal "+wave.name)
        return interrupted(wave, raw)
    else:
        require(not live.exists(), "missing snapshot "+wave.name)
    return Journal(wave)


def bounds(pair):
    """Retain only registered endpoint ranges and coverage for an interrupted bridge."""
    from ..bridge.score import evaluate
    data = {}
    for name, j in pair.items():
        path = folder(name)
        _, rows = record.frozen(path)
        raw = gzip.decompress((path/"events.jsonl.gz").read_bytes()) if j.sealed else j.prefix
        ends = [parse(v) for v in raw.splitlines()[1:len(j.received)*2:2]]
        require(len(ends) == len(j.received), "bridge receipt count")
        assigned = zip(rows, ends + [None]*(len(rows)-len(ends)), strict=True)
        data[name] = evaluate(assigned, partial=True)["incomplete"]
    return data


def timetables(journals, draw, as_of):
    original = {k:j for k,j in journals.items() if k not in EXTRA}
    core = {k:j for k,j in original.items() if not k.startswith("modules_")}
    times = sorted(x for j in journals.values() for x in j.intervals())
    require(times[-1][1] <= as_of and all(a[1] <= b[0] for a,b in zip(times, times[1:])),
            "overlap or record beyond release")
    require(all(utc(j.wave.header["frozen_utc"]) <= as_of for j in journals.values()), "future freeze")
    transfer_end = max(j.received[-1].end for k,j in core.items() if k.startswith("transfer_"))
    core_end = max(j.received[-1].end for j in core.values())
    previous = max(j.received[-1].end for j in original.values()) if all(j.sealed for j in original.values()) else None
    rules = {
        "reissue": ([(reissue.NAME+k,a,b) for _,k,a,b in reissue.schedule(draw)],
                    reissue.FIRST, reissue.STOP, transfer_end),
        "modules": ([(k,modules.BOUNDARIES[i],modules.BOUNDARIES[i+1]) for i,k in modules.schedule()],
                    modules.START_BY, modules.STOP, core_end),
        "bridge": ([(k,i*bridge.N,(i+1)*bridge.N) for i,k in bridge.schedule()],
                   bridge.START_BEFORE, bridge.STOP, previous),
    }
    result = {}
    for name,(blocks,first,stop,prior) in rules.items():
        pair = {name+"_"+k:journals[name+"_"+k] for k in "gt"}
        r = disposition(name, blocks, pair, first, stop, prior, as_of)
        if name == "bridge" and r["status"] == "partial":
            r["endpoint_bounds"] = bounds(pair)
        result[name] = r
    by_profile = {p:totals(j for j in journals.values() if j.wave.profile == p) for p in "qgt"}
    return dict(optional=result, core=totals(core.values()), original=totals(original.values()),
                combined=totals(journals.values()), combined_by_profile=by_profile)


def members(journals, states, mode):
    """Require all delivered evidence, including a single closed profile on interruption."""
    required = {"disposition/final.json"}
    for key,j in journals.items():
        base = folder(key).relative_to(ROOT)
        for name in ("freeze.json", "plan.jsonl.gz"):
            required.add((base/name).as_posix())
        if j.sealed:
            for name in ("events.jsonl.gz", "seal.json"):
                required.add((base/name).as_posix())
        elif j.prefix:
            required.add("disposition/"+key+".jsonl")
    for study,files in PRODUCTS.items():
        for name in files:
            if states[study] == "complete":
                regular(ROOT/name)
                required.add(name)
            else:
                require(not (ROOT/name).exists() and not (ROOT/name).is_symlink(), "stale result "+name)
    stem = "usage" if mode == "complete" else "partial"
    required.update({"usage/"+stem+".json", "usage/"+stem+".md"})
    other = "partial" if mode == "complete" else "usage"
    superseded = ["bridge/incomplete.json", "usage/"+other+".json", "usage/"+other+".md"]
    for name in superseded:
        require(not (ROOT/name).exists() and not (ROOT/name).is_symlink(), "conflicting report "+name)
    return required


def _check(writing=False):
    if writing:
        require(not FINAL.exists() and not FINAL.is_symlink(), "disposition already saved")
        stamp = record.utc()
    else:
        saved = regular(FINAL).read_bytes()
        stamp = parse(saved).get("as_of_utc")
    declared = utc(stamp)
    waves, mode = audit_original()
    extras, draw = outside()
    waves.update(extras)
    journals = {k:journal(folder(k), w, HERE/(k+".jsonl"), writing) for k,w in waves.items()}
    snapshots = {HERE/(k+".jsonl"):j.prefix for k,j in journals.items() if j.prefix}
    require(set(HERE.glob("*.jsonl")) <= set(snapshots), "unrecognized journal snapshot")
    info = timetables(journals, draw, declared)
    info.update(as_of_utc=stamp, usage=mode, sealed_rosters=sum(j.sealed for j in journals.values()))
    for group, expected in (("core", (30736,3044864)), ("original", (30948,3240512)),
                            ("combined", (34726,3361408))):
        r = info[group]
        require((r["assigned"],r["max_output_tokens"]) == expected, "changed reservation "+group)
    profiles = info["combined_by_profile"]
    require({k:v["assigned"] for k,v in profiles.items()} == dict(q=4576,g=15110,t=15040),
            "combined profile assignments")
    for k,v in info["combined"].items():
        require(v == sum(p[k] for p in profiles.values()), "combined profile accounting "+k)
    states = {k:v["status"] for k,v in info["optional"].items()}
    inventory = members(journals, states, mode)
    data = (json.dumps(info, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()
    if writing:
        for path, raw in snapshots.items():
            if not path.exists():
                record.create(path, raw)
            require(regular(path).read_bytes() == raw, "prefix snapshot drift")
        record.create(FINAL, data)
    require(regular(FINAL).read_bytes() == data, "disposition drift")
    return states, inventory


def verify():
    """Recompute the final ledger and return the replay gate per optional study."""
    return _check()[0]


def required():
    """Return POSIX path names relative to paper/astra_next for a non-preview packet."""
    return _check()[1]
