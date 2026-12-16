"""Account separately for toy transport and compact direct edits."""
from argparse import ArgumentParser
import json

from .. import record
from ..full_rows import usage as prior
from ..disposition import audit
from ..disposition.final import recover
from ..disposition.schedule import disposition
from ..migration_usage.audit import _sum
from ..usage import reader
from ..usage.reader import digest, parse, regular, require, utc
from . import design as d

PINS = d.HERE/"rosters.sha256"
FINAL = d.HERE/"final.json"
NAMES = d.WAVES
PATHS = {"compact/rosters.sha256"} | {"compact/rosters/"+name+"/"+part for name in NAMES
                                      for part in ("freeze.json", "plan.jsonl.gz")}


def roster():
    from .anchor import ANCHOR
    require({k.name for k in d.ROSTERS.iterdir() if k.is_dir() or k.is_symlink()} == set(NAMES),
            "wrong compact plans")
    d.verify()
    heads = {k: regular(d.ROSTERS/k/"freeze.json").read_bytes() for k in NAMES}
    text = "".join(digest(raw)+"  "+k+"\n" for k, raw in heads.items()).encode()
    require(digest(text) == ANCHOR and regular(PINS).read_bytes() == text, "different pins")
    result = {}
    for k, raw in heads.items():
        path = d.ROSTERS/k
        require(path.is_dir() and not path.is_symlink() and not path.parent.is_symlink(), "folder")
        h = parse(raw)
        require((h["model"], h["manifest"]) == reader.PROFILES[k[-1]], "wrong profile")
        rows = [reader.assignment(r, h, k[-1], i+1) for i, (r, _) in enumerate(
            reader.lines(regular(path/"plan.jsonl.gz"), h["plan_sha256"]))]
        require(len(rows) == (d.TOY_N if k.startswith("toy_") else d.N)
                and all(r.setting == ("other", d.CTX, d.LIMIT) for r in rows), "size")
        result[k] = reader.Wave(h, k[-1], None, rows)
    return result


def totals(prev, journals, stamp):
    require(prev["assigned_rosters"] == 41, "wrong predecessor")
    when = utc(stamp)
    ready = utc(prev["as_of_utc"]) if prev["combined"]["unresolved"] == 0 else None
    require(utc(prev["as_of_utc"]) <= when and set(journals) == set(NAMES), "predecessor or names")
    latest = max(utc(j.wave.header["frozen_utc"]) for j in journals.values())
    require(latest <= when and all(a >= latest for j in journals.values() for a, _ in j.intervals()),
            "order or freeze")
    blocks = d.schedule()
    status = disposition("compact", blocks, journals, d.START_BEFORE, d.STOP, ready, when)
    for name in NAMES[2:]:
        if journals[name].intervals():
            require(all(journals[key].sealed for key in NAMES[:2]), "both toy seals required")
    from ..disposition.schedule import totals as tally
    status["toys"] = tally([journals[key] for key in NAMES[:2]])
    status["projects"] = tally([journals[key] for key in NAMES[2:]])
    require(_sum(status["toys"], status["projects"]) == status["totals"], "stage counts")
    combined = _sum(prev["combined"], status["totals"])
    profiles = prev["combined_by_profile"].copy()
    for j in journals.values():
        p = j.wave.profile
        profiles[p] = _sum(profiles[p], j.counts())
    require({k: v["assigned"] for k, v in profiles.items()} == dict(q=4576, g=19961, t=19891)
            and (combined["assigned"], combined["max_output_tokens"]) == (44428, 4906304),
            "compact budget drift")
    require(all(n == sum(x[k] for x in profiles.values()) for k, n in combined.items()) and
            combined["missing"] == combined["unresolved"]+combined["no_record"] and
            combined["assigned"] == combined["received"]+combined["missing"], "compact totals")
    return dict(assigned_rosters=45, as_of_utc=stamp, combined=combined, combined_by_profile=profiles,
                sealed_rosters=prev["sealed_rosters"]+sum(j.sealed for j in journals.values()),
                compact=status)


def settle(write=False):
    if write:
        require(not FINAL.exists() and not FINAL.is_symlink(), "already settled")
    old = regular(prior.FINAL).read_bytes()
    states, evidence = prior.gate()
    require(regular(prior.FINAL).read_bytes() == old, "changed predecessor")
    stamp = record.utc() if write else parse(regular(FINAL).read_bytes())["as_of_utc"]
    required = evidence | PATHS | {"compact/final.json", "compact/anchor.py"}
    records, snapshots, journals = {}, {}, {}
    for name, wave in roster().items():
        path = d.ROSTERS/name
        if audit.sealed(path):
            reader.archive(path, wave)
        require({p.name for p in path.iterdir() if p.name.endswith((".jsonl", ".jsonl.gz"))}
                <= {"plan.jsonl.gz", "events.jsonl", "events.jsonl.gz"}, "extra receipts")
        snap = d.HERE/(name+".jsonl")
        j = journals[name] = audit.journal(path, wave, snap, write)
        records[name] = recover(path, j)
        if j.sealed:
            required.update("compact/rosters/"+name+"/"+f for f in ("events.jsonl.gz", "seal.json"))
        elif j.prefix:
            snapshots[snap] = j.prefix
            required.add("compact/"+snap.name)
    out = totals(parse(old), journals, stamp)
    out.update(prior_sha256=digest(old), pins_sha256=digest(regular(PINS).read_bytes()))
    require(set(d.HERE.glob("*.jsonl*")) <= set(snapshots), "unexpected snapshot")
    body = (json.dumps(out, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()
    if write:
        for path, raw in snapshots.items():
            if not path.exists():
                record.create(path, raw)
            require(regular(path).read_bytes() == raw, "bad saved prefix")
        record.create(FINAL, body)
    require(regular(FINAL).read_bytes() == body, "changed compact ledger")
    return out, records, {**states, "compact": out["compact"]["status"]}, required


def gate():
    _, _, states, required = settle()
    from .score import RESULTS, RECEIPT
    for result in (RESULTS, RECEIPT):
        if states["compact"] != "absent":
            regular(result)
            required.add("compact/"+result.name)
        else:
            require(not result.exists() and not result.is_symlink(), "product without dispatch")
    return states, required


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--plans", action="store_true")
    group.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.plans:
        roster()
        print(record.dump(d.verify()))
    elif args.write:
        print(record.dump(settle(True)[0]))
    else:
        print(record.dump(gate()[0]))
