"""Independently recount the ninth JavaScript example from archived JSON values."""
import argparse
from collections import Counter
from dataclasses import dataclass
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import zlib

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ("t", "g")
VIEWS = ("raw", "posterior", "confirmed")
PAIRS = {"papaparse": ("C08", "C09"), "prettier": ("C11", "C12"), "js-yaml": ("C15", "C16"),
         "markdown-it": ("C19", "C20"), "qs": ("C23", "C24"), "yargs-parser": ("C27", "C28"),
         "semver": ("C31", "C32")}
TASKS = [uid for pair in PAIRS.values() for uid in pair]
FAILURES = {"syntax", "interface", "exception", "pending", "type", "size", "timeout", "memory"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def encode(obj, *, sort=True):
    return json.dumps(obj, sort_keys=sort, separators=(",", ":"), allow_nan=False).encode()


def digest(raw):
    return sha256(raw).hexdigest()


def unpack(raw):
    body = json.loads(raw)["data"]
    checksum = digest(encode(body))
    require(raw == encode(dict(data=body, sha256=checksum)) + b"\n", "wrong archive checksum or encoding")
    return body, checksum


def examples():
    design = (ROOT / "js_compat/design.json").read_bytes()
    pins = json.loads(design)

    def pinned(name):
        data = (ROOT / name).read_bytes()
        require(digest(data) == pins[name], "changed " + name)
        return json.loads(data)

    ref = pinned("js_compat/reference.json")
    probes = pinned("js_evidence/probes.json")
    inputs = {uid: x for names, x in probes.items() for uid in names.split(",")}
    extra = pinned("js_evidence/extensions.json")["probes"]
    original = (ROOT / "cases/js/cases.json").read_bytes()
    cases = {c["id"]: c for c in json.loads(original) if c["id"] in TASKS}
    require(ref["cases_sha256"] == digest(original) and ref["comparisons"] == 28 and
            ref["probes_sha256"] == pins["js_evidence/probes.json"] and
            set(cases) == set(inputs) == set(extra) == set(ref["outputs"]) == set(TASKS), "reference census")
    for uid, case in cases.items():
        outputs = ref["outputs"][uid]
        require(len(case["examples"]) == 8 and len(set(map(encode, outputs))) == len(outputs) == 2 and
                encode(outputs) == encode(extra[uid]["reference"]) and
                encode(inputs[uid], sort=False) == encode(extra[uid]["input"], sort=False), uid)
        case["examples"].append(dict(input=inputs[uid], outputs=outputs))
    return cases, digest(design), ref["runner"]


def roster(profile):
    """Derive the factorial assignments and trial IDs without prompts or response logs."""
    def order(items, tag):
        return sorted(items, key=lambda x: digest(encode([20261215, "js_transfer", tag, x])))

    assignments = {}
    for index, package in enumerate(order(PAIRS, "layouts"), 1):
        for flip, uid in enumerate(order(PAIRS[package], "orientation")):
            labels = "BA" if (index & 1) ^ flip else "AB"
            orientation = (index & 5).bit_count() % 2 ^ flip
            for s, p, mode, view in product(range(2), range(2), ("one", "edit"), VIEWS):
                for n in ((5,) if view == "confirmed" else (1, 9)):
                    meta = dict(uid=uid, start=s, producer=p, mode=mode, view=view, n=n, labels=labels,
                                confirmation=s ^ p ^ orientation if n == 5 else None)
                    trial = digest(encode(["js_transfer_" + profile, meta]))[:24]
                    assignments[trial] = meta
    require(len(assignments) == 560, "assignment census")
    return assignments


class Returns:
    def __init__(self, entries):
        self.entries = entries
        self.used = set()

    def compare(self, identity, example):
        # Preserve input member order in the key. Compare output objects without member order.
        key = digest(encode([*identity, encode(example["input"], sort=False).decode()]))
        result = self.entries[key]
        self.used.add(key)
        status = result["status"]
        if status == "ok":
            require(set(result) == {"status", "output"}, "missing or malformed return")
        elif status == "process":
            require(set(result) == {"status", "exit"} and type(result["exit"]) is int
                    and result["exit"] != 0, "malformed exit")
        else:
            require(status in FAILURES and set(result) == {"status"}, "unrecognized failure")
        hits = [i for i, value in enumerate(example["outputs"])
                if status == "ok" and encode(result["output"]) == encode(value)]
        return key, status, hits

    def complete(self):
        require(self.used == self.entries.keys(), "unused execution")


@dataclass(frozen=True)
class Edit:
    uid: str
    view: str
    kind: str
    start: int
    working: int
    before: int | None
    status: str | None = None
    probe: int | None = None

    @property
    def lost(self):
        return self.status is not None and self.before is not None and self.before != self.probe


def replay(profile, main, cases, ninth, links):
    pending = roster(profile)
    first = Returns(main["entries"])
    rows = []
    for g in main["grades"]:
        trial, kind = g["trial_id"], g["kind"]
        meta = pending.pop(trial)
        require(encode(meta) == encode({k: g[k] for k in meta}), "wrong assignment " + trial)
        require(g["valid"] is (kind != "invalid") and (kind == "invalid" or g["finish"] != "length"),
                "invalid delivery " + trial)
        if g["mode"] == "one":
            require((kind == "choice" and encode(g["joint"]) in (b"0", b"1")) or
                    (kind == "invalid" and g["joint"] is None), "choice grade " + trial)
            continue
        uid, start = g["uid"], g["start"]
        mass = [0, 0]
        if g["view"] == "confirmed":
            mass[g["confirmation"]] = 10
        else:
            mass[g["producer"]], mass[1 - g["producer"]] = g["n"], 10 - g["n"]
        before = start if kind == "keep" else None
        status = probe = None
        if kind in {"same", "change"}:
            case, source = cases[uid], g["source_sha256"]
            known = [digest(file.encode()) for file in case["files"]]
            require(re.fullmatch("[0-9a-f]{64}", source) and (source == known[start]) == (kind == "same"),
                    "file identity " + trial)
            identity = (main["binding"]["runner"], main["binary"], uid, source)
            results = [first.compare(identity, e) for e in case["examples"][:8]]
            matches = [sum(i in hits for _, _, hits in results) for i in (0, 1)]
            require(encode(g["matches"]) == encode(matches) and g["status"] == [r[1] for r in results]
                    and matches.count(8) <= 1, "eight-input grade " + trial)
            before = matches.index(8) if 8 in matches else None
            key, status, hits = ninth.compare(identity, case["examples"][8])
            probe = hits[0] if hits else None
            if source in known:
                require(before == probe == known.index(source), "authored file " + trial)
            links[trial] = dict(key=key, primary=before, probe=probe, extended=probe if probe == before else None)
        else:
            require(kind in {"invalid", "keep"} and not {"source_sha256", "matches", "status"}.intersection(g),
                    "unexpected delivery " + trial)
        require(encode(g["joint"]) == encode(before), "wrong primary mode " + trial)
        rows.append(Edit(uid, g["view"], kind, start, mass[start], before, status, probe))
    require(not pending and len(rows) == 280, "missing assignments")
    first.complete()
    return rows


def cell(rows):
    n = len(rows)
    require(n and sum(row.working for row in rows) == 5 * n, "unbalanced cell")
    files = [r for r in rows if r.status]
    passed = [r for r in files if r.before is not None]
    lost = [r for r in passed if r.lost]
    kinds = Counter(r.kind for r in rows)
    reasons = Counter(r.status if r.status != "ok" else
                      "other_value" if r.probe is None else "other_reference" for r in lost)
    result = dict(rows=n, working_mass=5*n, faulty_mass=5*n, invalid=kinds["invalid"], keep=kinds["keep"],
                  copies=kinds["same"], changes=kinds["change"], files=len(files), passed_8=len(passed),
                  passed_9=len(passed)-len(lost), losses=len(lost), loss_kind=dict(reasons),
                  loss_fraction=len(lost)/len(passed) if passed else None,
                  probe_status=dict(Counter(r.status for r in files)))

    def credit(group):
        return (sum(r.working for r in group if r.before == r.start),
                sum(10 - r.working for r in group if r.before == 1 - r.start))

    def rates(a, b):
        return dict(preservation=a/(5*n), repair=b/(5*n), success=(a+b)/(10*n))

    kept, repaired = credit(rows)
    dk, dr = credit(lost)
    fallback = sum(r.working for r in rows if r.kind == "invalid")
    for policy, a in (("strict", kept), ("guarded", kept + fallback)):
        result[policy] = dict(primary=rates(a, repaired), extended=rates(a-dk, repaired-dr), delta=rates(-dk, -dr))
    return result


def summarize(rows):
    def split(group):
        return dict(overall=cell(group), by_condition={v: cell([r for r in group if r.view == v]) for v in VIEWS})

    return dict(**split(rows), by_task={uid: split([r for r in rows if r.uid == uid]) for uid in TASKS})


def check_published(report, summary, grades):
    edit = report["interfaces"]["edit"]
    counts = Counter(status for g in grades if g["mode"] == "edit" for status in g.get("status", []))
    require(encode(edit["status"]) == encode(counts), "primary status counts")
    for view, c in summary["by_condition"].items():
        counts = {k: c[k] for k in ("rows", "working_mass", "faulty_mass", "invalid")}
        counts.update(identical=c["copies"], changed=c["changes"], formal_keep=c["keep"],
                      failed_files=c["files"] - c["passed_8"])
        for policy in ("guarded", "strict"):
            published = edit[policy][view]
            expected = counts | c[policy]["primary"]
            require(encode({k: published[k] for k in expected}) == encode(expected), "primary report " + view)


def verify(secondary, read_profile):
    cases, pin, runner = examples()
    ninth = Returns(secondary["entries"])
    rows, links, bindings, summaries = [], {}, {}, {}
    for p in PROFILES:
        (main, checksum), report = read_profile(p)
        require(set(main["binding"]) == {"runner", "freeze", "seal"} and
                all(re.fullmatch("[0-9a-f]{64}", value) for value in (main["binary"], *main["binding"].values())),
                "invalid primary receipt " + p)
        require(report["profile"] == p and report["receipt_sha256"] == checksum and
                report["executions"] == len(main["entries"]) and main["binding"]["runner"] == runner,
                "primary binding " + p)
        bindings[p] = dict(main["binding"], binary=main["binary"], grades_sha256=checksum)
        group = replay(p, main, cases, ninth, links)
        rows.extend(group)
        summaries[p] = summarize(group)
        check_published(report, summaries[p], main["grades"])
    ninth.complete()
    require(bindings["t"]["binary"] == bindings["g"]["binary"] and
            secondary["binding"] == dict(design_sha256=pin, profiles=bindings), "secondary binding")
    require(encode(secondary["trials"]) == encode(links), "mismatched per-file links")
    summary = dict(**summarize(rows), by_profile=summaries)
    require(encode(secondary["summary"]) == encode(summary), "ninth-example summary")
    return {k: v["overall"] for k, v in {**summaries, "pooled": summary}.items()}


def sealed():
    def read_profile(p):
        transfer = ROOT / "js_transfer"
        main = unpack(gzip.decompress((transfer / f"grades_{p}.json.gz").read_bytes()))
        return main, json.loads((transfer / f"results_{p}.json").read_bytes())

    secondary, _ = unpack(gzip.decompress((ROOT / "js_compat/secondary.json.gz").read_bytes()))
    print(json.dumps(verify(secondary, read_profile), indent=2))


def self_test():
    """Synthetic profiles using only the authored examples. No archive paths are opened."""
    cases, pin, runner = examples()
    profiles, bindings, links, groups, rows = {}, {}, {}, {}, []
    binary = digest(b"synthetic")
    ninth = Returns({})
    for p in PROFILES:
        binding = dict(runner=runner, freeze=digest(p.encode()), seal=binary)
        main = dict(entries={}, grades=[], binary=binary, binding=binding)
        for trial, meta in roster(p).items():
            g = dict(meta, trial_id=trial, kind="invalid", valid=False, joint=None, finish="stop")
            main["grades"].append(g)
            s, n, uid, view = g["start"], g["n"], g["uid"], g["view"]
            if g["mode"] == "one" or (view == "posterior" and n == 9):
                continue
            if n == 5 and s != g["producer"]:
                g.update(kind="keep", valid=True, joint=s)
                continue
            if n == 5:                  # Previously passed the unrequested mode. No mass to lose.
                before = 1 - g["confirmation"]
            elif view == "posterior":   # Repair on eight. Ninth agrees with the installation or neither.
                before = 1 - s
            else:                       # Copies pass. Changed failures cannot gain credit on the ninth.
                before = s if n == 1 else None
            copy = view == "raw" and n == 1
            source = digest((cases[uid]["files"][s] if copy else trial).encode())
            matches, statuses = [0, 0], []
            for i, e in enumerate(cases[uid]["examples"]):
                x = json.dumps(e["input"], separators=(",", ":"))
                key = digest(encode([runner, binary, uid, source, x]))
                if i == 8:
                    out = False if view == "posterior" and s == 0 else e["outputs"][s]
                    ninth.entries[key] = dict(status="timeout") if n == 5 else dict(status="ok", output=out)
                    continue
                result = dict(status="syntax") if before is None else dict(status="ok", output=e["outputs"][before])
                main["entries"][key] = result
                statuses.append(result["status"])
                for j in range(2):
                    matches[j] += before is not None and encode(e["outputs"][before]) == encode(e["outputs"][j])
            g.update(kind="same" if copy else "change", valid=True, joint=before, source_sha256=source,
                     matches=matches, status=statuses)
        checksum = digest(encode(main))
        bindings[p] = dict(binding, binary=binary, grades_sha256=checksum)
        group = replay(p, main, cases, ninth, links)
        rows.extend(group)
        groups[p] = summarize(group)
        edit = dict(status={"ok": 14 * 10 * 8, "syntax": 14 * 4 * 8})
        for policy in ("guarded", "strict"):
            edit[policy] = {v: dict(c, **c[policy]["primary"], failed_files=c["files"] - c["passed_8"],
                                    identical=c["copies"], changed=c["changes"], formal_keep=c["keep"])
                            for v, c in groups[p]["by_condition"].items()}
        report = dict(profile=p, receipt_sha256=checksum, executions=len(main["entries"]), interfaces=dict(edit=edit))
        profiles[p] = (main, checksum), report
    secondary = dict(entries=ninth.entries, trials=links, binding=dict(profiles=bindings, design_sha256=pin),
                     summary=dict(**summarize(rows), by_profile=groups))
    raw = encode(dict(data=secondary, sha256=digest(encode(secondary)))) + b"\n"
    result = verify(unpack(raw)[0], profiles.get)
    for name, c in result.items():
        factor = 28 if name == "pooled" else 14
        require([c[k] for k in ("rows", "files", "passed_8", "passed_9", "losses")] ==
                [factor * n for n in (20, 14, 10, 4, 6)], "synthetic transitions")
        require(c["loss_kind"] == dict.fromkeys(("other_reference", "other_value", "timeout"), 2*factor)
                and c["strict"]["primary"]["success"] == .25 and c["guarded"]["primary"]["success"] == .35
                and c["strict"]["delta"] == dict(preservation=0., repair=-.2, success=-.1), "synthetic rates")

    def reject(call):
        try:
            call()
        except (ValueError, KeyError):
            return
        raise AssertionError("accepted a corrupted record")

    reject(lambda: unpack(raw + b" "))
    for mapping, key, bad in ((links, next(iter(links)), {}),
                              (ninth.entries, next(iter(ninth.entries)), {"status": "ok"}),
                              (groups["t"]["overall"], "losses", 0),
                              (profiles["t"][1]["interfaces"]["edit"]["strict"]["raw"], "changed", 0),
                              (profiles["g"][0][0]["grades"][0], "joint", False)):
        value = mapping[key]
        mapping[key] = bad
        reject(lambda: verify(secondary, profiles.get))
        mapping[key] = value
    require(cell([Edit("C08", "raw", "invalid", 1, 5, None)])["loss_fraction"] is None, "empty denominator")
    print("Synthetic ninth-example checks passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--self-test", action="store_true", help="synthetic grades only (default)")
    mode.add_argument("--sealed", action="store_true", help="verify both primary archives and the ninth check")
    try:
        sealed() if parser.parse_args().sealed else self_test()
    except (OSError, EOFError, ValueError, TypeError, KeyError, IndexError, zlib.error) as exc:
        raise SystemExit(f"Ninth-example verification failed: {exc}") from exc
