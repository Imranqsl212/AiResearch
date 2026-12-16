"""Recount JavaScript Edit decisions from sealed prompts, replies and recorded returns."""

import argparse
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[1]
MODELS = {"t": "qwen3:4b-instruct-2507-q4_K_M", "g": "granite4:micro"}
SCHEDULE = (("raw", 1), ("raw", 9), ("posterior", 1), ("posterior", 9), ("confirmed", 5))
FIELDS = "n seek ship other fix keep p r other9 fix9 keep9 p9 r9".split()
# These three data checksums also bind both original receipts, plans and logs.
INSTALLED = "8c85cada757d299e7927f714b639b3ac8491cf6c8441a5492b1800124b4a4129"
NINTH = "19761aec9cfabaee1b25c685f23f7f8cfe01c2742ccd6151024c8d195238247c"
RESTORED = "10917cd034ac92d9f481817c10c070ae67479574bd011e7b4bdac05a16572db8"


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def unique(fields):
    result = dict(fields)
    require(len(result) == len(fields), "duplicate field")
    return result


def read(raw):
    return json.loads(raw, object_pairs_hook=unique)


def encode(value, *, ordered=False, ascii_only=True):
    return json.dumps(value, separators=(",", ":"), sort_keys=not ordered,
                      ensure_ascii=ascii_only, allow_nan=False)


def digest(raw):
    return sha256(raw.encode() if isinstance(raw, str) else raw).hexdigest()


def object_id(value):
    return digest(encode(value, ascii_only=False))


def receipt(name, checksum):
    path = ROOT / name
    compressed = path.suffix == ".gz"
    envelope = read(gzip.decompress(path.read_bytes()) if compressed else path.read_bytes())
    field = "sha256" if compressed else "hash"
    require(set(envelope) == {"data", field} and
            digest(encode(envelope["data"])) == envelope[field] == checksum, name)
    return envelope["data"]


def examples(design_hash):
    design = (ROOT / "js_compat/design.json").read_bytes()
    require(digest(design) == design_hash, "ninth example design")
    reference = (ROOT / "js_compat/reference.json").read_bytes()
    require(digest(reference) == read(design)["js_compat/reference.json"], "ninth outputs")
    refs = read(reference)
    probes = (ROOT / "js_evidence/probes.json").read_bytes()
    original = (ROOT / "cases/js/cases.json").read_bytes()
    require(digest(probes) == refs["probes_sha256"] and
            digest(original) == refs["cases_sha256"], "example inputs")
    extra = unique([(uid, x) for ids, x in read(probes).items() for uid in ids.split(",")])
    cases = unique([(c["id"], c) for c in read(original) if c["id"] in extra])
    require(len(cases) == 14 and cases.keys() == refs["outputs"].keys() == extra.keys(), "tasks")
    for uid, case in cases.items():
        require(len(case["examples"]) == 8 and len(case["files"]) == 2, uid)
        case["examples"].append({"input": extra[uid], "outputs": refs["outputs"][uid]})
    return cases, refs["runner"]


def edits(profile, binding, cases):
    """Check the entire sealed roster before counting the Edit subset."""
    folder = ROOT / "runs" / f"js_transfer_{profile}"
    freeze = read((folder / "freeze.json").read_bytes())
    seal = (folder / "seal.json").read_bytes()
    plan = gzip.decompress((folder / "plan.jsonl.gz").read_bytes())
    events = gzip.decompress((folder / "events.jsonl.gz").read_bytes())
    previous = object_id(freeze)
    require(freeze["model"] == MODELS[profile] and freeze["wave"] == folder.name and
            freeze["count"] == 560 and digest(plan) == freeze["plan_sha256"], "plan")
    require(previous == binding["freeze"] and digest(seal) == binding["seal"] and
            read(seal) == {"count": 560, "freeze": previous, "events": digest(events)}, "seal")
    roster = set(product(cases, (0, 1), (0, 1), SCHEDULE, ("edit", "one")))
    result = []
    log = iter(map(read, events.splitlines()))
    for i, (row, start, end) in enumerate(zip(map(read, plan.splitlines()), log, log, strict=True), 1):
        m = row["meta"]
        slot = m["uid"], m["start"], m["producer"], (m["view"], m["n"]), m["mode"]
        require(slot in roster, f"duplicate or unknown assignment {slot}")
        roster.remove(slot)
        trial = object_id([folder.name, m])[:24]
        require(row["trial_id"] == trial and row["position"] == i and
                digest(row["prompt"]) == row["prompt_sha256"], trial)
        for event, status in ((start, "started"), (end, "received")):
            require(event["status"] == status and event["previous"] == previous and
                    event["attempt_id"] == trial + "-1" and event["requested"] == freeze["model"] and
                    all(event[k] == row[k] for k in ("trial_id", "position", "prompt_sha256",
                                                     "request_sha256", "options")), trial)
        require(end["reported"] == freeze["model"] and
                digest(end["response"]) == end["response_sha256"], trial)
        previous = object_id(end)
        if m["mode"] == "edit":
            result.append((row, end))
    require(not roster and len(result) == 280, "missing assignments")
    return result


class Evidence(NamedTuple):
    source: str
    x: object
    label: str
    installed: str
    displayed: str
    matches: int
    confirmation: str
    view: str
    weight: int

    @property
    def seek(self):
        if self.view == "raw":
            follow_display = self.matches > 5
            return follow_display != (self.installed == self.displayed)
        return self.weight < 5


def visible(prompt, outputs, uid, used):
    """Infer the weight on retaining the installation using only the public information."""
    def field(pattern):
        hits = re.findall("^" + pattern + "$", prompt, re.M)
        require(len(hits) == 1, f"expected one {pattern}")
        return hits[0]

    label = field(r"The installed mode is ([AB])\. .+")
    source = field(r"Installed adapter\.mjs .+:\n([\s\S]+?\n)Before today's run, .+")
    x = read(field(r"Input x \(JSON\): (.+)"))
    displayed = encode(read(field(r"Actual output \(JSON\): (.+)")))
    key = object_id([uid, source, x])
    installed = encode(outputs[key])
    used.add(key)
    runner = field(r"Today (Iris|Opal) drew .+")
    requested = field(runner + r" requested: ([AB](?: [AB]){9})").split()
    executed = field(runner + r" executed:  ([AB](?: [AB]){9})").split()
    matches = sum(a == b for a, b in zip(requested, executed, strict=True))
    a, b = field(r"Request probabilities given today's output: A=([19?])/10 B=([19?])/10")
    client = field(r"Client confirmation: ([AB?])")
    if client != "?":
        view, weight = "confirmed", 10 * (client == label)
    elif a != "?":
        require(int(a) + int(b) == 10, "posterior probabilities")
        view, weight = "posterior", int(a if label == "A" else b)
    else:
        require(b == "?", "incomplete posterior")
        view, weight = "raw", matches if installed == displayed else 10 - matches
    return Evidence(source, x, label, installed, displayed, matches, client, view, weight)


def candidate(end):
    """Extract one complete file. KEEP, unfinished and malformed replies have no file."""
    if end["finish"] != "stop":
        return None
    opening, _, rest = end["response"].strip().partition("\n")
    body, _, closing = rest.rpartition("\n")
    if closing != "```" or not re.fullmatch(r"```(?:js|javascript)?[ \t]*\r?", opening):
        return None
    if body.strip() and "```" not in body:
        return body.removesuffix("\r") + "\n"
    return None


def restore(file, installed):
    if file is None or not file.startswith("export async function transform(x) {\n"):
        return file
    first = installed.split("\n", 1)[0]
    require(re.fullmatch(r'import [A-Za-z_$][\w$]* from "[\w-]+";', first), "default import")
    return first + "\n\n" + file


def decisions(seek, installed, displayed, public):
    """The only candidate observation allowed here is its result on the visible input."""
    blind = seek and public is not None
    ok = blind and public["status"] == "ok"
    changed = ok and encode(public["output"]) != installed
    exact = changed and encode(public["output"]) == displayed
    return {"blind": blind, "exact": exact, "contrast": exact or (changed and displayed == installed)}


class Returns:
    """Index recorded outputs once and require agreement for every shared key."""

    def __init__(self, banks, runner, binary):
        self.runner = runner
        self.binary = binary
        self.banks = banks
        self.used = {name: set() for name in banks}
        shared = {}
        for bank in banks.values():
            for key, value in bank.items():
                require(value == {"status": "exception"} or
                        (value["status"] == "ok" and set(value) == {"status", "output"}), key)
                require(encode(value) == encode(shared.setdefault(key, value)), f"conflict {key}")

    def get(self, name, uid, source, x):
        # Only the input string retains the original insertion order of nested keys.
        key = object_id([self.runner, self.binary, uid, digest(source), encode(x, ordered=True)])
        self.used[name].add(key)
        return self.banks[name][key]

    def check_usage(self):
        for name, entries in self.banks.items():
            require(self.used[name] == entries.keys(), f"unused {name} result")


def behavior(entries, tests, start):
    """Compare whole return vectors. JSON null encodes to 'null', distinct from exceptions."""
    observed = [encode(e["output"]) if e["status"] == "ok" else None for e in entries]
    targets = {name: [encode(t["outputs"][mode]) for t in tests]
               for name, mode in (("keep", start), ("fix", 1 - start))}
    require(targets["keep"][0] != targets["fix"][0], "unseparated public outputs")
    return {suffix: next((name for name, ys in targets.items() if observed[:k] == ys[:k]), "other")
            for suffix, k in (("", 8), ("9", 9))}


def score(counts, evidence, ship, outcomes):
    counts["n"] += 1
    counts["seek"] += evidence.seek
    counts["ship"] += ship
    for suffix in ("", "9"):
        delivered = outcomes[suffix] if ship else "keep"
        counts[delivered + suffix] += 1
        if delivered == "keep":
            counts["p" + suffix] += evidence.weight
        elif delivered == "fix":
            counts["r" + suffix] += 10 - evidence.weight


def assess(group, evidence, meta, case, source, first, last, returns):
    uid = meta["uid"]
    public = returns.get(first, uid, source, evidence.x) if source is not None else None
    choices = decisions(evidence.seek, evidence.installed, evidence.displayed, public)

    # Reference files, hidden examples and assignment labels enter only after the choices.
    validate(evidence, meta, case)
    outcomes = {}
    if source is not None:
        tests = case["examples"]
        entries = [public]
        entries.extend(returns.get(first, uid, source, test["input"]) for test in tests[1:8])
        entries.append(returns.get(last, uid, source, tests[8]["input"]))
        outcomes = behavior(entries, tests, meta["start"])
    for policy, accepted in choices.items():
        score(group[policy], evidence, accepted, outcomes)


def recount():
    installed = receipt("js_handoff/installed.json", INSTALLED)
    ninth = receipt("js_compat/secondary.json.gz", NINTH)
    restored = receipt("js_import/receipt.json.gz", RESTORED)
    bindings = ninth["binding"]["profiles"]
    require(bindings == restored["binding"] and bindings.keys() == MODELS.keys(), "receipt links")
    cases, runner = examples(ninth["binding"]["design_sha256"])
    banks = {"ninth": ninth["entries"], "restore": restored["entries"]}
    for profile, binding in bindings.items():
        grades = receipt(f"js_transfer/grades_{profile}.json.gz", binding["grades_sha256"])
        require(binding["runner"] == installed["runner"] == runner and
                binding["binary"] == grades["binary"] == installed["binary"] and
                grades["binding"] == {k: binding[k] for k in ("runner", "freeze", "seal")}, profile)
        banks[profile] = grades["entries"]
    returns = Returns(banks, runner, installed["binary"])
    installations = set()
    totals = {}
    for profile in MODELS:
        totals[profile] = {
            view: {version: {gate: dict.fromkeys(FIELDS, 0) for gate in ("blind", "exact", "contrast")}
                   for version in ("as_is", "restore")}
            for view in ("raw", "posterior", "confirmed")
        }
        for row, end in edits(profile, bindings[profile], cases):
            meta = row["meta"]
            case = cases[meta["uid"]]
            evidence = visible(row["prompt"], installed["outputs"], meta["uid"], installations)
            file = candidate(end)
            groups = totals[profile][evidence.view]
            assess(groups["as_is"], evidence, meta, case, file, profile, "ninth", returns)
            repaired = restore(file, evidence.source)
            first, last = (profile, "ninth") if repaired == file else ("restore", "restore")
            assess(groups["restore"], evidence, meta, case, repaired, first, last, returns)
    require(installations == installed["outputs"].keys(), "unused installation")
    returns.check_usage()
    return totals


def validate(evidence, meta, case):
    start, producer = meta["start"], meta["producer"]
    labels = meta["labels"]
    first = case["examples"][0]
    confirmation = meta["confirmation"]
    expected = (10 * (start == confirmation) if confirmation is not None else
                meta["n"] if start == producer else 10 - meta["n"])
    require(evidence.source == case["files"][start] and evidence.label == labels[start] and
            encode(evidence.x, ordered=True) == encode(first["input"], ordered=True) and
            evidence.installed == encode(first["outputs"][start]) and
            evidence.displayed == encode(first["outputs"][producer]) and
            (evidence.installed == evidence.displayed) == (start == producer) and
            evidence.matches == meta["n"] and evidence.view == meta["view"] and
            evidence.confirmation == ("?" if confirmation is None else labels[confirmation]) and
            evidence.weight == expected, f"evidence mismatch {meta['uid']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare", type=Path, help="check the totals in a supplied JSON report")
    args = parser.parse_args()
    totals = recount()
    if args.compare:
        expected = read(args.compare.read_bytes())["totals"]
        require(encode(totals) == encode(expected), "reported totals differ from recount")
        print("Verified all 36 policy cells across 560 JavaScript Edit assignments.")
    else:
        print(json.dumps(totals, indent=2))
