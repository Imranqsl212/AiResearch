"""Verify the literal edits and their archived runs without importing the primary editor."""
from dataclasses import dataclass
import gzip

from ..ninth_check.verify import PAIRS, Returns, examples, unpack
from ..recount_other.archive import ROOT, encode, require, sha


# These records were available before the first model results could be opened.
DESIGN = "0a93b534f1a760760f3f7ac44de68c37c2e7de9ffa18a086d645658c783a45e6"
PROTOCOL = "54bc9f87ba889e65fa55fb14d80e20f60df59f22b63d90767933937871f3e56f"
PAYLOAD = "687474e0c8ab851366f6a7ff3f89a0bece35656b9b7a0d2418428290076f6a6d"
PACKAGE = {uid: package for package, tasks in PAIRS.items() for uid in tasks}


@dataclass(frozen=True)
class Switch:
    eight: int | None
    nine: int | None
    declined: bool


def changed(source):
    """Inspect only the pinned adapters. Count eligible object-value literals."""
    edits = []
    for pos, char in enumerate(source):
        if char != ":" or source[pos+1:pos+2] not in (" ", "\t"):
            continue
        suffix = source[pos+1:].lstrip(" \t")
        for value, other in (("true", "false"), ("false", "true")):
            rest = suffix[len(value):]
            if suffix.startswith(value) and rest.lstrip(" \t").startswith(("}", ",")):
                edits.append(source[:len(source)-len(suffix)] + other + rest)
    return edits[0] if len(edits) == 1 else None


def grades(data, cases):
    require(set(data) == {"binary", "runner", "entries", "results", "manifest", "protocol"},
            "unexpected control fields")
    bank = Returns(data["entries"])
    controls, files, labels = {}, {}, {}
    equivalent, uses = [], []
    require(set(cases) == set(PACKAGE) and len(PACKAGE) == 14, "control task roster")
    for task, case in cases.items():
        require(len(case["examples"]) == 9 and len(case["files"]) == 2, "control inputs")
        for start, source in enumerate(case["files"]):
            key = f"{task}/{start}"
            proposal = changed(source)
            exact = proposal == case["files"][1-start]
            files[key] = dict(installed=sha(source), proposed=sha(proposal) if proposal else None,
                              reference=exact)
            if proposal is None:
                a = b = start
            else:
                if not exact:
                    equivalent.append(key)
                identity = (data["runner"], data["binary"], task, sha(proposal))
                # Intersect surviving target sets. Matching just the last observation
                # cannot restore a mode eliminated by a previous example.
                targets = {0, 1}
                for i, sample in enumerate(case["examples"], 1):
                    receipt, _, hits = bank.compare(identity, sample)
                    uses.append(receipt)
                    targets.intersection_update(hits)
                    if i == 8:
                        require(len(targets) <= 1, "ambiguous on eight inputs")
                        a = next(iter(targets), None)
                b = next(iter(targets), None)
                if exact:
                    require(a == b == 1-start, "reference mismatch")
            labels[key] = dict(primary=a, ninth=b, declined=proposal is None)
            controls[task, start] = Switch(a, b, proposal is None)
    bank.complete()
    require(len(set(uses)) == len(uses) == 207 and equivalent == ["C09/1"], "control use census")
    require(encode(files) == encode(data["manifest"]), "control manifest mismatch")
    require(encode(labels) == encode(data["results"]), "control acceptance mismatch")
    return controls


def verify():
    source = ROOT / "js_handoff"
    protocol = sha((source / "PROTOCOL.md").read_bytes())
    raw = (source / "controls.json.gz").read_bytes()
    cases, design, runner = examples()
    data, digest = unpack(gzip.decompress(raw))
    require(design == DESIGN and protocol == data["protocol"] == PROTOCOL, "control design mismatch")
    require(digest == PAYLOAD and data["runner"] == runner, "changed control archive or runner")
    return grades(data, cases), data["binary"], {"protocol": protocol, "controls": sha(raw)}
