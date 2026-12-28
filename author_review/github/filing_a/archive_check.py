"""Offline A-route checks on a custodian's already authorized evidence projection.

No opening, checkout, signature verification or interpretation of candidate files.
A digest verifies bytes against a reference. It cannot prove the reference.
"""
from datetime import datetime
from hashlib import sha256
import json
import re

from pathlib import Path
import sys

# revision.py needs only require(). Bind it to the accelerated rules in a
# clean interpreter even when both proposals are present in the checkout.
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"accelerated"), str(ROOT/"registration")]
try:
    import chronology, protocol, revision, timeline
finally:
    del sys.path[:2]
if (Path(protocol.__file__).resolve() != ROOT/"accelerated"/"protocol.py"
        or revision.require is not protocol.require or chronology.protocol is not protocol):
    raise ImportError("unexpected protocol bindings")

TREES = ("base", "head", "target", "integration")
CLOCKS = ("issue", "pr", "merge", "closure", "authority", "statement", "paragraph", "api")
FINDINGS = ("maintainer", "version_fixed", "default_branch", "unique_base",
            "independent_base", "unique_closing", "no_reopening", "full_history",
            "ordinary_change")
REFS = ("role", "branch", "ancestry", "version")


class Gap(ValueError):
    """A projection with missing, inconsistent or unusable source evidence."""


def need(test, reason):
    if not test:
        raise Gap(reason)


def hex_id(value, size=64):
    return type(value) is str and re.fullmatch(f"[0-9a-f]{{{size}}}", value) is not None


def digest(obj):
    """Digest of canonical data, never a signature or a public commitment."""
    return sha256(json.dumps(obj, ensure_ascii=False, allow_nan=False, sort_keys=True,
                             separators=(",", ":")).encode("utf8")).hexdigest()


def instant(value):
    need(type(value) is str and re.fullmatch(
        r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?Z", value), "clock")
    return datetime.fromisoformat(value)


def inventory(rows):
    """Return canonical leaf digest and path -> (mode, SHA-256) map."""
    need(type(rows) in (tuple, list), "tree absent")
    leaves, summary, last = {}, [], b""
    for row in rows:
        need(type(row) in (tuple, list) and len(row) == 4, "leaf shape")
        path, mode, oid, raw = row
        need(type(path) is str and "\0" not in path and "\\" not in path
             and path.encode("utf8") > last, "path order or collision")
        parts = path.split("/")
        need(all(p not in ("", ".", "..") for p in parts)
             and not any("/".join(parts[:i]) in leaves for i in range(1, len(parts))),
             "invalid path or leaf prefix")
        need(mode in ("100644", "100755", "120000", "160000")
             and type(raw) is bytes and (mode != "160000" or len(raw) == 20), "mode or bytes")
        need(hex_id(oid) and sha256(raw).hexdigest() == oid, "leaf digest")
        leaves[path] = mode, oid
        summary.append([path, mode, oid, len(raw)])
        last = path.encode("utf8")
    return digest(summary), leaves


def _attestations(packet, checks):
    need(type(checks) in (tuple, list) and len(checks) == 2, "two reviews required")
    reviewers, references = set(), set()
    expected = digest(packet)
    for row in checks:
        need(type(row) is dict and set(row) == {"curator", "packet", *REFS}
             and hex_id(row["curator"], 32) and row["packet"] == expected,
             "curator or packet mismatch")
        reviewers.add(row["curator"])
        for field in REFS:
            need(hex_id(row[field]), "missing signed evidence reference")
            references.add(row[field])
    need(len(reviewers) == 2 and len(references) == 8, "reused curator or signed reference")


def _validate(approved, expected, snapshot, packet, trees, checks):
    need(type(packet) is dict, "missing packet")
    _attestations(packet, checks)
    need(set(packet) == {"source", "snapshot", "sealed", "commits", "inventories", "parents",
                        "strategy", "roles", "clocks", "revisions", "findings"}, "packet fields")
    source = packet["source"]
    need(type(source) in (tuple, list) and len(source) == 4
         and all(type(i) is int and i > 0 for i in source[:3])
         and source[1] != source[2] and hex_id(source[3])
         and digest(source) == digest(expected), "acquisition mismatch")
    need(hex_id(snapshot) and packet["snapshot"] == snapshot and
         timeline.window("events")[1] <= instant(packet["sealed"]) < approved, "archive binding")
    commits, pins = packet["commits"], packet["inventories"]
    need(all(type(m) is dict and set(m) == set(TREES) for m in (commits, pins, trees))
         and all(hex_id(x, 40) for x in commits.values()), "tree coverage")
    seen, files = {}, {}
    for slot in TREES:
        h, files[slot] = inventory(trees[slot])
        need(h == pins[slot] and seen.setdefault(commits[slot], h) == h, "tree mismatch")
    parents = packet["parents"]
    need(type(parents) in (tuple, list) and all(hex_id(x, 40) for x in parents)
         and packet["strategy"] in ("merge", "squash", "unsupported"), "integration evidence")
    facts = packet["findings"]
    need(type(facts) is dict and facts.keys() == set(FINDINGS)
         and all(type(x) is bool for x in facts.values()), "undetermined finding")
    stamps = packet["clocks"]
    need(type(stamps) is dict and stamps.keys() == set(CLOCKS), "date coverage")
    times = {k: instant(v) for k, v in stamps.items()}
    revisions = {}
    need(type(packet["revisions"]) is dict and packet["revisions"], "revision census")
    for key, row in packet["revisions"].items():
        need(hex_id(key, 40) and type(row) in (tuple, list) and len(row) == 3
             and type(row[2]) in (tuple, list), "revision metadata")
        revisions[key] = instant(row[0]), instant(row[1]), tuple(map(instant, row[2]))

    def diff(before, after):
        left, right = files[before], files[after]
        return {k: (left.get(k), right.get(k)) for k in left.keys() | right.keys()
                if left.get(k) != right.get(k)}

    pr, merged = diff("base", "head"), diff("target", "integration")
    roles = packet["roles"]
    need(type(roles) is dict and roles.keys() == pr.keys() | merged.keys()
         and all(x in ("implementation", "documentation", "test", "other")
                 for x in roles.values()), "incomplete change classifications")

    # Only fully evidenced contradictions qualify as local exclusions.
    for flag in FINDINGS:
        if not facts[flag]:
            return dict(status="exclude", reason=flag)
    if commits["base"] in (commits["head"], commits["integration"]):
        return dict(status="exclude", reason="incompatible merge base")
    try:
        earliest, missing = chronology.validate(
            approved, **times, revisions=revisions, unique_closing=facts["unique_closing"],
            no_reopening=facts["no_reopening"], full_history=facts["full_history"])
        path, previous, current = revision.compare(
            strategy=packet["strategy"], target_before=commits["target"], parents=parents,
            final_head=commits["head"], merge=commits["integration"],
            independent_base=facts["independent_base"],
            pr_delta=[(k, roles[k], *pr[k]) for k in sorted(pr)],
            merged_delta=[(k, roles[k], *merged[k]) for k in sorted(merged)])
    except ValueError as err:
        return dict(status="exclude", reason=str(err))
    for key in ("target", "integration"):
        raw = next(row[3] for row in trees[key] if row[0] == path)
        try:
            raw.decode("utf8")
        except UnicodeDecodeError:
            return dict(status="exclude", reason="non-UTF8 implementation")
        if b"\0" in raw:
            return dict(status="exclude", reason="binary implementation")
    return dict(status="continue", path=path, previous=previous, merged=current,
                earliest=earliest, missing_pushes=missing, changes=tuple(sorted(pr)))


def validate(approved, when, *, authorized, expected, snapshot, packet, trees, checks):
    """The external controller must stop globally on authority or time failure."""
    if authorized is not True:
        raise PermissionError("archive use not authorized")
    timeline.check_stage("A", approved)
    timeline.check_stage("acquire", when)
    try:
        return _validate(approved, expected, snapshot, packet, trees, checks)
    except Gap as err:
        return dict(status="gap", reason=str(err))
    except (ValueError, KeyError, TypeError, OverflowError):
        return dict(status="gap", reason="malformed archive projection")
