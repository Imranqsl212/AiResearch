"""Independently recount the sealed JS Edit import control. Only read local evidence."""
from collections import Counter
from dataclasses import dataclass
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
TASKS = "C08 C09 C11 C12 C15 C16 C19 C20 C23 C24 C27 C28 C31 C32".split()
VIEWS = [("raw", 1), ("raw", 9), ("posterior", 1), ("posterior", 9), ("confirmed", 5)]
VIEW_NAMES = tuple(dict.fromkeys(view for view, _ in VIEWS))
PROFILES = {"t": "qwen3:4b-instruct-2507-q4_K_M", "g": "granite4:micro"}
PREFIX = "export async function transform(x) {\n"
# Anchor only the raw execution map, so changing an already wrong output is detectable.
RETURNS_SHA256 = "fecc316d166488a0586f99dda7d677d21b2a0f1a7a719054872df0cc4ca2fcca"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data.encode() if isinstance(data, str) else data).hexdigest()


def encode(obj, *, ordered=False, ascii_only=True):
    return json.dumps(obj, ensure_ascii=ascii_only, separators=(",", ":"),
                      allow_nan=False, sort_keys=not ordered)


def same(actual, expected, description):
    # Python equality alone would equate true with 1 and false with 0.
    check(encode(actual) == encode(expected), description)


def unique(pairs):
    fields = dict(pairs)
    check(len(fields) == len(pairs), "duplicate JSON field")
    return fields


def read(raw):
    return json.loads(raw, object_pairs_hook=unique)


def receipt(path):
    raw = gzip.decompress(path.read_bytes())
    obj = read(raw)
    check(digest(encode(obj["data"])) == obj["sha256"], f"{path.name} checksum")
    check(set(obj) == {"data", "sha256"} and raw == (encode(obj) + "\n").encode(),
          f"{path.name} envelope")
    return obj["data"]


def examples(root):
    cases = (root / "cases/js/cases.json").read_bytes()
    probes = (root / "js_evidence/probes.json").read_bytes()
    reference = read((root / "js_compat/reference.json").read_bytes())
    design = read((root / "js_compat/design.json").read_bytes())
    for path in ("js_compat/reference.json", "js_evidence/probes.json"):
        check(digest((root / path).read_bytes()) == design[path], f"changed {path}")
    check(digest(cases) == reference["cases_sha256"] and
          digest(probes) == reference["probes_sha256"], "ninth input binding")
    ninth = unique([(uid, x) for ids, x in read(probes).items() for uid in ids.split(",")])
    cases = unique([(c["id"], c) for c in read(cases) if c["id"] in TASKS])
    check(set(cases) == set(ninth) == set(reference["outputs"]) == set(TASKS), "task roster")
    for uid, case in cases.items():
        check(len(case["examples"]) == 8 and len(case["files"]) == 2, uid)
        case["examples"].append({"input": ninth[uid], "outputs": reference["outputs"][uid]})
    return cases, reference["runner"]


def assignments(root, profile, runner, primary):
    """Verify the pair sequence and rebuild all trial IDs before selecting Edit."""
    folder = root / "runs" / f"js_transfer_{profile}"
    header = read((folder / "freeze.json").read_bytes())
    seal = (folder / "seal.json").read_bytes()
    plan = gzip.decompress((folder / "plan.jsonl.gz").read_bytes())
    events = gzip.decompress((folder / "events.jsonl.gz").read_bytes())
    previous = digest(encode(header, ascii_only=False))
    check(header["wave"] == folder.name and header["model"] == PROFILES[profile]
          and header["count"] == 560 and header["plan_sha256"] == digest(plan), "plan binding")
    same(read(seal), dict(count=560, events=digest(events), freeze=previous), "event seal")
    same(primary["binding"], dict(seal=digest(seal), freeze=previous, runner=runner),
         "primary grade binding")
    sources = header["sources"]
    files = ("__init__.py", "driver.cc", "bridge.js", "libraries.py", "bundles.json")
    for path in ("cases/js/cases.json", *(f"js_grading/{f}" for f in files)):
        check(digest((root / path).read_bytes()) == sources[path], f"frozen source {path}")
    check(digest("".join(sources[f"js_grading/{f}"] for f in files)) == runner, "runner")

    plans, log = plan.splitlines(), events.splitlines()
    check(len(plans) == 560 and len(log) == 1120, "incomplete roster")
    slots = set(product(TASKS, (0, 1), (0, 1), VIEWS, ("edit", "one")))
    for i, (line, grade) in enumerate(zip(plans, primary["grades"], strict=True)):
        row = read(line)
        start, end = map(read, log[2 * i:2 * i + 2])
        m = row["meta"]
        slot = m["uid"], m["start"], m["producer"], (m["view"], m["n"]), m["mode"]
        check(slot in slots, f"unexpected or repeated slot {slot}")
        slots.remove(slot)
        trial = digest(encode([folder.name, m], ascii_only=False))[:24]
        request = dict(model=header["model"], stream=False, keep_alive="3m",
                       messages=[dict(role="user", content=row["prompt"])], options=row["options"])
        if row["schema"] is not None:
            request["format"] = row["schema"]
        ids = dict(trial_id=trial, position=i + 1, options=row["options"],
                   prompt_sha256=digest(row["prompt"]),
                   request_sha256=digest(encode(request, ascii_only=False)))
        same({k: row[k] for k in ids}, ids, f"plan IDs {trial}")
        ids.update(previous=previous, manifest=header["manifest"], requested=header["model"],
                   attempt_id=trial + "-1", resent=False, ollama=header["ollama"])
        for event, status in ((start, "started"), (end, "received")):
            same({k: event[k] for k in ids}, ids, f"event IDs {trial}")
            check(event["status"] == status, f"event order {trial}")
        check(end["reported"] == header["model"] and end["response_sha256"] == digest(end["response"]),
              f"response {trial}")
        previous = digest(encode(end, ascii_only=False))
        base = dict(m, trial_id=trial, **{k: end[k] for k in
                    ("finish", "seconds", "input_tokens", "output_tokens")})
        same({k: grade[k] for k in base}, base, f"grade assignment {trial}")
        if m["mode"] == "edit":
            yield base, row["prompt"], end["response"], grade
    check(not slots, "missing assignments")


def delivered(text, finish):
    check(finish == "stop", "incomplete Edit reply")
    text = text.strip()
    if text == "KEEP":
        return None
    match = re.fullmatch(r"```(?:javascript|js)?[ \t]*\r?\n(.+?)\r?\n```", text, re.S)
    check(match and match[1].strip() and "```" not in match[1], "invalid Edit reply")
    return match[1] + "\n"


def restore(source, installed):
    if source is None or not source.startswith(PREFIX):
        return None
    line = installed.partition("\n")[0]
    check(re.fullmatch(r'import [a-zA-Z_$][\w$]* from "[\w-]+";', line), "installed import")
    return line + "\n\n" + source


def execution_id(runner, binary, uid, source, x):
    # The inner JSON string must retain nested object insertion order.
    return digest(encode([runner, binary, uid, digest(source), encode(x, ordered=True)]))


class Returns:
    """Track every use of one receipt, including results shared with other receipts."""
    def __init__(self, data, shared):
        self.entries = data["entries"]
        self.shared = shared
        self.used = set()

    def lookup(self, key):
        check(key in self.entries, f"missing execution {key}")
        result = self.entries[key]
        check(set(result) == {"output", "status"} and result["status"] == "ok"
              or result == {"status": "exception"}, f"unexpected return {key}")
        same(result, self.shared.setdefault(key, result), f"conflicting executions {key}")
        self.used.add(key)
        return result

    def complete(self):
        check(self.used == self.entries.keys(), "unused execution")


def evaluate(case, source, runner, binary, first, last):
    hits, statuses = [], []
    for i, example in enumerate(case["examples"]):
        key = execution_id(runner, binary, case["id"], source, example["input"])
        result = (first if i < 8 else last).lookup(key)
        statuses.append(result["status"])
        hits.append({j for j, target in enumerate(example["outputs"])
                     if result["status"] == "ok" and encode(result["output"]) == encode(target)})

    def mode(rows):
        agree = set.intersection(*rows)
        check(len(agree) <= 1, "nonseparating reference outputs")
        return next(iter(agree), None)

    literal = case["files"].index(source) if source in case["files"] else None
    extended = mode(hits)
    check(literal is None or literal == extended, "reference bytes disagree with returns")
    original = mode(hits[:8])
    counts = [sum(j in hit for hit in hits) for j in (0, 1)]
    link = dict(source=digest(source), status=statuses, matches=counts,
                mode=original, extended=extended, literal=literal)
    probe = dict(key=key, primary=original, probe=mode(hits[8:]), extended=extended)
    return link, probe


@dataclass(frozen=True)
class Edit:
    task: str
    view: str
    start: int
    weight: int
    original: int | None
    wrapped: dict | None
    exception: bool

    def name(self, mode):
        return "neither" if mode is None else "keep" if mode == self.start else "change"


def reconstruct(root, profile, cases, runner, primary, shared, ninth, extra, probes, trials):
    first = Returns(primary, shared)
    binary = primary["binary"]
    rows = []
    for base, prompt, reply, recorded in assignments(root, profile, runner, primary):
        trial, start = base["trial_id"], base["start"]
        case = cases[base["uid"]]
        installed = case["files"][start]
        check("\n" + installed in prompt, f"installed file {trial}")
        source = delivered(reply, base["finish"])
        grade = dict(base, valid=True, kind="keep", joint=start)
        if source is not None:
            check(trial not in probes, "duplicate file trial")
            link, probe = evaluate(case, source, runner, binary, first, ninth)
            probes[trial] = probe
            # The sealed pilot loses no original passes on the ninth example.
            check(link["mode"] == link["extended"], f"original ninth loss {trial}")
            grade.update(kind="same" if source == installed else "change", joint=link["mode"],
                         source_sha256=link["source"], status=link["status"][:8],
                         matches=[n - (j == probe["probe"]) for j, n in enumerate(link["matches"])])
        same(recorded, grade, f"primary edit grade {trial}")
        repaired = restore(source, installed)
        if repaired is not None:
            trials[trial], _ = evaluate(case, repaired, runner, binary, extra, extra)
        confirmed = base["confirmation"]
        if base["view"] == "confirmed":
            check(confirmed in (0, 1) and f"Client confirmation: {base['labels'][confirmed]}\n"
                  in prompt, f"confirmation {trial}")
            weight = 10 if confirmed == start else 0
        else:
            check(confirmed is None, f"unexpected confirmation {trial}")
            weight = base["n"] if base["producer"] == start else 10 - base["n"]
        rows.append(Edit(case["id"], base["view"], start, weight, grade["joint"],
                         trials.get(trial), "exception" in grade.get("status", [])))
    first.complete()
    return rows


def summarize(rows):
    scores = {k: [0, 0] for k in ("joint", "restored", "fallback")}
    transitions = Counter()
    affected = []
    for r in rows:
        after = fallback = r.original
        if r.wrapped is not None:
            after = r.wrapped["mode"]
            fallback = r.start
            affected.append(r)
            transitions[f"{r.name(r.original)}_{r.name(after)}"] += 1
        for policy, answer in (("joint", r.original), ("restored", after), ("fallback", fallback)):
            if answer == r.start:
                scores[policy][0] += r.weight
            elif answer is not None:
                scores[policy][1] += 10 - r.weight
    return dict(n=len(rows), wrapped=len(affected), transitions=dict(transitions), **scores,
                equals_reference=sum(r.wrapped["literal"] is not None for r in affected),
                exceptions_before=sum(r.exception for r in affected),
                exceptions_after=sum("exception" in r.wrapped["status"] for r in affected),
                ninth_lost=sum(r.wrapped["mode"] != r.wrapped["extended"] for r in affected))


def audit(root=ROOT):
    cases, runner = examples(root)
    secondary = receipt(root / "js_compat/secondary.json.gz")
    intervention = receipt(root / "js_import/receipt.json.gz")
    check(set(intervention) == {"binding", "entries", "trials", "report"}, "import fields")
    shared, probes, trials, bindings, profiles = {}, {}, {}, {}, {}
    ninth = Returns(secondary, shared)
    extra = Returns(intervention, shared)
    for profile in PROFILES:
        primary = receipt(root / "js_transfer" / f"grades_{profile}.json.gz")
        bindings[profile] = dict(primary["binding"], binary=primary["binary"],
                                 grades_sha256=digest(encode(primary)))
        rows = reconstruct(root, profile, cases, runner, primary, shared, ninth, extra, probes, trials)
        profiles[profile] = {
            "all": summarize(rows),
            "tasks": {k: summarize([r for r in rows if r.task == k]) for k in TASKS},
            "views": {k: summarize([r for r in rows if r.view == k]) for k in VIEW_NAMES},
        }
    check(len({b["binary"] for b in bindings.values()}) == 1, "evaluator binary")
    same(secondary["binding"], dict(profiles=bindings,
         design_sha256=digest((root / "js_compat/design.json").read_bytes())), "ninth binding")
    same(intervention["binding"], bindings, "import binding")
    ninth.complete()
    extra.complete()
    same(secondary["trials"], probes, "ninth trial links")
    same(intervention["trials"], trials, "import trial links")
    report = dict(executions=len(extra.used), profiles=profiles)
    same(intervention["report"], report, "embedded report")
    same(read((root / "js_import/results.json").read_bytes()), report, "published report")
    check(digest(encode(shared)) == RETURNS_SHA256, "raw returns changed")
    return report


if __name__ == "__main__":
    result = audit()
    print(f"Verified {result['executions']} distinct restored file-input checks.")
    for profile, groups in result["profiles"].items():
        cell = groups["all"]
        counts = Counter()
        for transition, n in cell["transitions"].items():
            counts[transition.split("_")[1]] += n
        before = sum(cell["joint"])
        restored = sum(cell["restored"]) - before
        kept = sum(cell["fallback"]) - before
        print(f"{profile}  {cell['wrapped']}/{cell['n']} eligible  "
              f"{counts['keep']} retained, {counts['change']} switched, "
              f"{counts['neither']} unsupported, {cell['ninth_lost']} ninth losses. "
              f"Expected gains vs original  restore {restored / 10:+g}, keep {kept / 10:+g}.")
