"""Typed joins between two saved grade formats. No study code or response logs."""

from hashlib import sha256
import json
import math
import re


STAGES = ("primary", "independent", "complete", "upstream", "joint")
META = ("uid", "mode", "labels", "start", "producer", "view", "n", "confirmation")
FILES = ("keep", "same", "change")


def require(ok, where):
    if not ok:
        raise ValueError(where)


def unique(entries):
    result = dict(entries)
    require(len(result) == len(entries), "duplicate JSON field")
    return result


def number(s):
    value = float(s)
    require(math.isfinite(value), "nonfinite JSON number")
    return value


def read(raw):
    return json.loads(raw, object_pairs_hook=unique, parse_float=number, parse_constant=number)


def digest(raw):
    return sha256(raw).hexdigest()


def fingerprint(item):
    raw = json.dumps(item, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    return digest(raw.encode())


def same(expected, actual, where):
    """Keep booleans distinct from integer labels. Report the first divergent field."""
    if isinstance(expected, dict) and isinstance(actual, dict):
        if expected.keys() != actual.keys():
            keys = sorted(expected.keys() ^ actual.keys())[:5]
            raise ValueError(f"{where} different fields {keys}")
        for key in expected:
            same(expected[key], actual[key], f"{where}/{key}")
    elif isinstance(expected, list) and isinstance(actual, list):
        require(len(expected) == len(actual), f"{where} list length")
        for i, (x, y) in enumerate(zip(expected, actual, strict=True)):
            same(x, y, f"{where}/{i}")
    elif type(expected) is not type(actual) or expected != actual:
        raise ValueError(f"{where} expected {expected!r}, found {actual!r}")


def index(rows, where):
    table = {r["trial_id"]: r for r in rows}
    require(len(table) == len(rows), where + " duplicate trial_id")
    return table


def goal(m):
    """Physical modes indexed 0,1. A confirmation supersedes the runner."""
    if m["view"] == "confirmed":
        right = 10 * m["confirmation"]
    elif m["view"] == "masked":
        right = 5
    else:
        right = m["n"] if m["producer"] else 10 - m["n"]
    return [10 - right, right]


def passing(bits, where):
    require(len(bits) == 2 and all(type(b) is bool for b in bits), where)
    return [i for i, b in enumerate(bits) if b]


def project(grade, wave):
    """Translate original grade to a full independent ledger row."""
    trial = grade["trial_id"]
    where = wave + "/" + trial
    meta = {k: grade[k] for k in META}
    edit = meta["mode"] == "edit"
    required = "choice" if not edit else None
    kind, finish = grade["kind"], grade["finish"]
    require(kind in (("invalid", "rejected", *FILES) if edit else ("invalid", required)), where + " kind")
    require(finish == "stop" or (finish == "length" and kind == "invalid"), where + " finish")
    valid = kind in (*FILES, "choice")
    same(valid, grade["valid"], where + " valid")
    record = dict(meta, trial_id=trial, finish=finish, goal_tenths=goal(meta), kind=kind, valid=valid)
    if valid and edit:
        details, integration = grade["details"], grade["integration"]
        keep = passing(integration["passes"], where + " upstream")
        possible = {k: passing(details[k], where + " " + k) for k in STAGES[:3]}
        require(all(len(sides) < 2 for sides in possible.values()), where + " ambiguous probes")
        complete = possible["primary"] if possible["primary"] == possible["independent"] else []
        same(complete, possible["complete"], where + " complete")
        possible.update(upstream=keep, joint=[x for x in complete if x in keep])
        sides = {k: sides[0] if len(sides) == 1 else None for k, sides in possible.items()}
        require(kind == "change" or sides["joint"] == meta["start"], where + " unchanged")
        require(re.fullmatch("[0-9a-f]{64}", details["file"]), where + " file digest")
        record.update(file=details["file"], tree_goals=keep)
        if wave.startswith("modules_") and integration["module"] is not None:
            record["module"] = integration["module"]
    else:
        side = grade["joint"] if valid else None
        if valid:
            require(type(side) is int and side in (0, 1), where + " choice")
        sides = dict.fromkeys(STAGES, side)
        require("integration" not in grade and "details" not in grade, where + " unexpected file")
    same(sides, {k: grade[k] for k in STAGES}, where)
    record.update(sides)
    if wave.startswith("modules_"):
        record.update(wave=wave, destination=grade["destination"])
    else:
        record.update(profile=wave[-1], guarded_joint=sides["joint"] if valid else meta["start"])
    return record


def connect(grades, ledger, wave):
    """Match by trial key, including metadata and derived goal masses."""
    primary = index(grades, wave + "/grades")
    alternate = index(ledger, wave + "/ledger")
    require(primary.keys() == alternate.keys(), wave + " unmatched grade ids")
    projected = []
    for key, grade in primary.items():
        row = project(grade, wave)
        same(row, alternate[key], wave + "/" + key)
        projected.append(row)
    return projected
