"""Offline replay from public transfer grades, conditional on two completion seals."""
from collections import defaultdict
from fractions import Fraction as F
import gzip
from itertools import product
from pathlib import Path
import re

from ..consistency_edit.trace import META, digest, fingerprint, project, read, require
from ..usage.protocols import PROFILES
from .bounds import assess

ROOT = Path(__file__).resolve().parents[1]
NAMES = {"t": "Qwen3 4B Instruct 2507 (primary)", "g": "Granite 4.0 Micro"}
SCOPES = ("common", "count_pair", "project_start_pair")
ARMS = [(v, n, None) for v in ("raw", "count", "posterior") for n in (1, 4, 5, 6, 9)]
ARMS += [("masked", None, None), ("confirmed", 5, 0), ("confirmed", 5, 1)]


def selected(rows, wave, labels):
    remaining = set(product((f"U{i:02}" for i in range(1, 11)), range(2), range(2),
                            ("edit", "one", "pair"), ARMS))
    require(type(rows) is list and len(rows) == len(remaining), "incomplete roster")
    for row in rows:
        uid, s, z = row["uid"], row["start"], row["producer"]
        arm = row["view"], row["n"], row["confirmation"]
        key = uid, s, z, row["mode"], arm
        require(key in remaining and all(type(x) is int for x in (s, z, *arm[1:]) if x is not None),
                "unexpected assignment")
        remaining.remove(key)
        require(row["labels"] == labels.setdefault(uid, row["labels"]) in ("AB", "BA"),
                "inconsistent layout")
        meta = {k: row[k] for k in META}
        require(fingerprint([wave, meta])[:24] == row["trial_id"], "trial identity")
        if row["mode"] == "edit" and row["view"] in ("raw", "masked"):
            yield project(row, wave)


def profile(rows):
    # Work in tenths until the final division. Each Raw row represents 1/200.
    raw, masked = [0, 0], [0, 0]
    blocks = {name: defaultdict(list) for name in SCOPES}
    for g in rows:
        s, y, n = g["start"], g["guarded_joint"], g["n"]
        keep, fix = y == s, y == 1 - s
        if g["view"] == "masked":
            masked[0] += keep
            masked[1] += fix
            continue
        w = n if s == g["producer"] else 10 - n
        raw[0] += w * keep
        raw[1] += (10 - w) * fix
        pair = abs(5 - n)
        keys = (None, pair, (g["uid"], s, pair))
        for scope, key in zip(SCOPES, keys, strict=True):
            blocks[scope][key].append(((5 - w) * keep, (w - 5) * fix))
    raw = tuple(F(x, 1000) for x in raw)
    masked = tuple(F(x, 40) for x in masked)
    delta = tuple(x - y for x, y in zip(raw, masked, strict=True))
    scenarios = {}
    for scope, grouped in blocks.items():
        groups = defaultdict(F)
        for block in grouped.values():
            slopes = tuple(F(sum(col), 5 * len(block)) for col in zip(*block))
            groups[slopes] += F(len(block), 200)
        scenarios[scope] = dict(
            slopes=[dict(mass=m, preservation=x, repair=y) for (x, y), m in sorted(groups.items())],
            targets=assess(delta, groups))
    slope, = scenarios["common"]["slopes"]
    chance = raw[0] + slope["preservation"], raw[1] + slope["repair"]
    return dict(masked=masked, raw_linked=raw, raw_unrelated=chance, delta=delta, scenarios=scenarios)


def replay(root=ROOT):
    seals = {}
    for k in NAMES:
        wave = "transfer_" + k
        folder = root / "runs" / wave
        data = (folder / "seal.json").read_bytes()
        seal = read(data)
        header = read((folder / "freeze.json").read_bytes())
        require(header["wave"] == wave and header["design"] == "transfer/README.md"
                and (header["model"], header["manifest"]) == PROFILES[k]
                and type(header["count"]) is type(seal["count"]) is int
                and header["count"] == seal["count"] == 2160
                and seal["freeze"] == fingerprint(header)
                and re.fullmatch("[0-9a-f]{64}", seal["events"]), "wrong completion seal")
        seals[k] = digest(data)
    grades = gzip.decompress((root / "transfer" / "grades.json.gz").read_bytes())
    by_profile = read(grades)["profiles"]
    require(set(by_profile) == set(NAMES), "both profiles required")
    labels = {}
    reports = {k: profile(selected(by_profile[k], "transfer_" + k, labels)) for k in NAMES}
    return dict(grade_sha256_uncompressed=digest(grades), seal_sha256=seals, profiles=reports)
