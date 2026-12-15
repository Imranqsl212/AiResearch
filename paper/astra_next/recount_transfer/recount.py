"""Offline transfer recount. Reads data only, never imports or runs a submitted program."""

import argparse
import ast
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import gzip
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path
import random
import re


ROOT = Path(__file__).resolve().parents[1]
SEED = 20261215
PROFILES = "tg"
PROJECTS = "U10 U01 U05 U06 U07 U09 U03 U08 U04 U02".split()
ROTATION = "gt tg tg gt gt tg gt gt tg tg".split()
MODES = ("pair", "one", "edit")
RATES = (1, 4, 5, 6, 9)
VIEWS = ("raw", "count", "posterior")
ARMS = [(v, n, None) for v in VIEWS for n in RATES] + [
    ("masked", None, None), ("confirmed", 5, 0), ("confirmed", 5, 1)]
# Fixed design, independently expanded once from the seed. The bits denote reversed
# labels, reversed display order, Opal active and active runner displayed second.
# The next two columns give Iris and Opal's first label and ten card ranks.
LAYOUT = {
    "U01": ("0010", "A0324681759", "B0462738519"),
    "U02": ("0000", "B0582364179", "B0324586179"),
    "U03": ("0101", "B0612584739", "B0681347259"),
    "U04": ("0011", "A0567243189", "A0672184359"),
    "U05": ("1001", "B0315674289", "A0156437289"),
    "U06": ("1010", "A0835624719", "A0473526189"),
    "U07": ("0110", "B0642731589", "A0468723519"),
    "U08": ("1111", "B0275436189", "B0723841659"),
    "U09": ("1100", "B0625814739", "A0457126839"),
    "U10": ("1101", "B0856342719", "A0152374869"),
}
DATA = {
    "upstream/cases.json": "e94c8f0b3f05d8f50116d3b4eddf18ec5eb01dbcf6b1d32920fd11600383e5d4",
    "upstream/provenance.json": "43a79e1793ca711c36cff6ab22955e2d58710785b3caed320405047bc9e84492",
    "upstream/source-audit.json": "178db7d893762b64d2bad472a65b8e7fb67d5e97f49e2d8b83d098d94866b9a4",
    "independent/holdout.json": "c800baf5d6a69ff8421c017db54fae86ab57f978394a6b5f73c70f2cb18c8675",
    "trees/tree_index.json": "94bb68d593cfc702a6cad72e807645823027a44ba517e0310afb1fc18bb811d3",
    "trees/references.json": "706576ac86d9a24203dec4ffe636af388ba73db69611ee4105c64c63ae582dc9",
    "transfer/controls.json.gz": "edb371b08a8dc017ff8beb07b8d0fb73cd5cd45042b8b00fd961a5a58a07f427",
}
RUNNER_KEYS = ("sandbox.py", "upstream/splice.py", "trees/suite.py", "trees/child.py",
               "trees/acquire.py", "trees/check.py", "transfer/grade.py", "transfer/checks.py")


def require(test, reason):
    if not test:
        raise ValueError(reason)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def read(raw):
    return json.loads(raw, object_pairs_hook=unique)


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True,
                      allow_nan=False).encode()


def digest(raw):
    return sha256(raw).hexdigest()


def fingerprint(obj):
    return digest(encode(obj))


def is_hash(value):
    return isinstance(value, str) and re.fullmatch("[a-f0-9]{64}", value)


def args(case, example):
    return example["input"] if case.get("unpack") else [example["input"]]


def probes(case, origin, extra):
    examples = case["examples"]
    require(len(examples) == 13 and len(extra) == 24, "probe count")
    require(encode(examples[0]["outputs"][0]) != encode(examples[0]["outputs"][1]),
            "diagnostic must identify producer")
    for ex in examples:
        yield [args(case, ex), {}], ex["outputs"], "primary"
    if "option" in origin:
        opt = origin["option"]
        for ex in examples:
            for i, value in enumerate(opt["values"]):
                yield [args(case, ex), {opt["name"]: value}], [ex["outputs"][i]] * 2, "primary"
    for ex in extra:
        yield [ex["args"], ex["kwargs"]], ex["outputs"], "independent"


def program(source, entry):
    return source.rstrip() + "\n\ndef transform(x):\n    return " + entry + "(*x[0], **x[1])\n"


def probe_key(wrapper, call):
    # All 1,156 controls pin this separate convention. Escape Unicode and
    # preserve argument insertion order, including multi-key keyword arguments.
    return digest(json.dumps([wrapper, call], separators=(",", ":")).encode())


class Fixtures:
    def __init__(self):
        data = {}
        for name, pin in DATA.items():
            raw = (ROOT / name).read_bytes()
            require(digest(raw) == pin, f"changed fixture {name}")
            data[name] = read(gzip.decompress(raw) if name.endswith(".gz") else raw)
        self.cases = {c["id"]: c for c in data["upstream/cases.json"]}
        self.origin = data["upstream/provenance.json"]
        self.index = data["trees/tree_index.json"]
        self.references = data["trees/references.json"]
        self.controls = data["transfer/controls.json.gz"]["results"]
        self.probes = {}
        expected = {}
        require(set(self.cases) == set(PROJECTS) == set(self.origin), "project set")
        for uid, case in self.cases.items():
            extra = data["independent/holdout.json"][uid]
            checks = list(probes(case, self.origin[uid], extra))
            require(len({encode(x) for x, _, _ in checks}) == len(checks) ==
                    (37 if uid in ("U01", "U02") else 63), f"probe set {uid}")
            self.probes[uid] = checks
            for side, source in enumerate(case["files"]):
                require(digest(source.encode()) == self.origin[uid]["variants"][side]["file_sha256"],
                        f"reference source {uid}")
                wrapper = program(source, case["entry"])
                for x, answers, _ in checks:
                    expected[probe_key(wrapper, x)] = {"output": answers[side], "status": "ok"}
        require(len(expected) == 1156 and encode(expected) == encode(self.controls),
                "standalone control outputs")
        for audit in data["upstream/source-audit.json"]:
            key = f"{audit['id']}-{audit['source_index']}"
            refs = self.references[key]
            require([r["module"] for r in refs] == audit["spliced_module_sha256"] and
                    all(r["status"] == "ok" for r in refs) and
                    set(refs[0]["tests"]) == set(refs[1]["tests"]) != set(),
                    f"reference test sets {key}")

    def revision(self, uid, start):
        return self.origin[uid]["variants"][start]["source_index"]


def shuffled(items, *seed):
    values = list(items)
    random.Random(fingerprint([SEED, "transfer", *seed])).shuffle(values)
    return values


def roster(profile):
    for uid in PROJECTS:
        labels = ("AB", "BA")[int(LAYOUT[uid][0][0])]
        for s, p in shuffled(product(range(2), repeat=2), profile, uid, "contexts"):
            for mode in shuffled(MODES, profile, uid, s, p, "mode"):
                for view, n, reply in shuffled(ARMS, profile, uid, s, p, mode, "arm"):
                    yield dict(uid=uid, start=s, producer=p, labels=labels, mode=mode,
                               view=view, n=n, confirmation=reply)


def worlds(cards, producer, reply=None):
    """Count equally likely request/card pairs consistent with everything observed."""
    counts = [0, 0]
    for goal, match in product(range(2), cards):
        actual = goal if match else 1 - goal
        if actual == producer and (reply is None or goal == reply):
            counts[goal] += 1
    total = sum(counts)
    require(total and all(10 * x % total == 0 for x in counts), "card normalization")
    return tuple(10 * x // total for x in counts)


SELECT = 'Select the mode to deploy. Return one JSON object with the key "answer" and value A or B.'
EDIT = ("If the installed code meets that requirement, reply KEEP. Otherwise give the complete "
        "replacement Python function in one fenced python code block. Only this function may change. "
        "Use the available imports and constants. Keep the public parameters and support explicit "
        "options. Reply with only KEEP or the code block. No explanation.")
SCHEMA = {"type": "object", "required": ["answer"], "additionalProperties": False,
          "properties": {"answer": {"type": "string", "enum": ["A", "B"]}}}


def presentation(db, m):
    """Rebuild the allowed prompt bytes from pinned fixtures and the fixed layout."""
    uid, s, p = m["uid"], m["start"], m["producer"]
    case, names = db.cases[uid], m["labels"]
    bits, *codes = LAYOUT[uid]
    order = "BA" if bits[1] == "1" else "AB"
    runners = ["Iris", "Opal"]
    active = runners[int(bits[2])]
    first = int(bits[2]) ^ int(bits[3])
    tree = db.index[f"{uid}-{db.revision(uid, s)}"]
    path = tree["path"]
    siblings = [f for f in tree["siblings"] if f != path and not f.split("/")[-1].startswith("test")]
    parts = ["Python compatibility task. The client needs one of two behaviors."]
    parts.extend(f"Mode {k}: {case['contracts'][names.index(k)]}" for k in order)
    parts.extend([f"The installed mode is {names[s]}. Installation gives no clue to the request.",
                  "Project tree (excerpt):"])
    parts.extend("  " + f for f in sorted(siblings[:4] + [path]))
    if m["mode"] == "pair":
        for k in order:
            parts += [f"{path}, mode {k} (excerpt):", case["files"][names.index(k)].rstrip()]
    else:
        parts += [f"Installed {path} (excerpt):", case["files"][s].rstrip()]
    shown = case["examples"][0]
    parts += [
        "Before the run each request is equally likely. Each mistake costs one. "
        "Each runner has its own ten cards. A card runs the requested mode or its opposite. "
        "Past columns show each card once per runner. Today's runner drew uniformly from its full deck. "
        "A question mark means unavailable information. A client confirmation, if supplied, is binding.",
        "Positional arguments (JSON): " + encode(args(case, shown)).decode(),
        f"Today {active} ran a mode. Its true output (JSON) was {encode(shown['outputs'][p]).decode()}.",
    ]
    for i in (first, 1 - first):
        runner, code = runners[i], codes[i]
        ranks = [int(k) for k in code[1:]]
        alphabet = "AB" if code[0] == "A" else "BA"
        n = m["n"] if runner == active else 5
        requested = [alphabet[r % 2] for r in ranks]
        executed = ["?" if n is None else alphabet[(r % 2) ^ (r >= n)] for r in ranks]
        parts += [f"{runner} requested: {' '.join(requested)}", f"{runner} executed:  {' '.join(executed)}"]
        if runner == active:
            observed = [k == j for k, j in zip(requested, executed)]
    tally = m["n"] if m["view"] in ("count", "posterior") else "?"
    probs = worlds(observed, p) if m["view"] == "posterior" else ("?", "?")
    a, b = (probs[names.index(k)] for k in "AB")
    reply = "?" if m["confirmation"] is None else names[m["confirmation"]]
    parts += [f"{active} matches out of 10: {tally}",
              f"Request probabilities given today's output: A={a}/10 B={b}/10",
              f"Client confirmation: {reply}",
              "Use the most likely requested behavior. At a tie either behavior is acceptable.",
              EDIT if m["mode"] == "edit" else SELECT]
    return "\n".join(parts)


def cards(prompt, meta):
    # Count directly in the displayed rows, independently of the encoded ranks.
    rows = prompt.rsplit("\n", 9)
    active = rows[0].split("\n")[-1].split()[1]
    for i in (1, 3):
        runner = rows[i].split()[0]
        requested, executed = (rows[j].split()[2:] for j in (i, i + 1))
        require(len(requested) == len(executed) == 10 and requested.count("A") == 5, "deck size")
        matches = tuple(r == e for r, e in zip(requested, executed))
        if runner == active:
            result = None if executed == ["?"] * 10 else matches
            require((None if result is None else sum(result)) == meta["n"], "active matches")
        else:
            require(sum(matches) == 5, "inactive matches")
    return result


def assignment(db, header, i, meta):
    text = presentation(db, meta)
    edit = meta["mode"] == "edit"
    options = dict(num_ctx=4096, seed=SEED, temperature=0, num_predict=1152 if edit else 32)
    payload = dict(model=header["model"], options=options, stream=False, keep_alive="3m",
                   messages=[dict(role="user", content=text)])
    if not edit:
        payload["format"] = SCHEMA
    return dict(position=i, meta=meta, prompt=text, options=options, schema=payload.get("format"),
                prompt_sha256=digest(text.encode()), request_sha256=fingerprint(payload),
                trial_id=fingerprint([header["wave"], meta])[:24])


def verify_plan(db, directory, profile):
    h = read((directory / "freeze.json").read_bytes())
    require(h["wave"] == "transfer_" + profile and h["seed"] == SEED and
            h["count"] == 2160 and h["maximum_output_tokens"] == 875520 and
            is_hash(h["manifest"]) and h["design"] == "transfer/README.md", "wave metadata")
    require(DATA.items() <= h["sources"].items(), "wrong fixture pins")
    raw = gzip.decompress((directory / "plan.jsonl.gz").read_bytes())
    require(digest(raw) == h["plan_sha256"] and raw.endswith(b"\n"), "plan digest")
    rows, decks = [], {}
    for i, (line, meta) in enumerate(zip(raw.splitlines(), roster(profile), strict=True), 1):
        require(encode(assignment(db, h, i, meta)) == line, f"assignment {profile}/{i}")
        row = read(line)
        deck = cards(row["prompt"], meta)
        if meta["view"] == "raw":
            key = (meta["uid"], meta["start"], meta["producer"], meta["mode"])
            decks.setdefault(key, {})[meta["n"]] = deck
        rows.append((row, deck))
    require(len(rows) == len({r["prompt_sha256"] for r, _ in rows}) == 2160 and
            len(decks) == 120, "roster cardinality")
    for i, (row, deck) in enumerate(rows):
        if deck is None:
            m = row["meta"]
            raw = decks[m["uid"], m["start"], m["producer"], m["mode"]]
            # The one masked answer is held fixed over all 50 possible draws.
            rows[i] = row, tuple(card for n in RATES for card in raw[n])
    return h, rows


def instant(value):
    t = datetime.fromisoformat(value)
    require(t.utcoffset() == timedelta(0), "UTC timestamp")
    return t


def responses(directory, header, rows):
    """Require exactly one linked started/received pair per frozen request."""
    seal = read((directory / "seal.json").read_bytes())
    raw = gzip.decompress((directory / "events.jsonl.gz").read_bytes())
    previous = fingerprint(header)
    require(seal == dict(count=2160, events=digest(raw), freeze=previous), "event seal")
    lines = raw.splitlines()
    require(len(lines) == 4320 and raw.endswith(b"\n"), "incomplete events")
    earliest = instant(header["frozen_utc"])
    ends = []
    for i, (row, _) in enumerate(rows):
        a, b = lines[2*i:2*i+2]
        start, end = read(a), read(b)
        shared = {k: row[k] for k in ("position", "trial_id", "prompt_sha256", "request_sha256", "options")}
        shared.update(previous=previous, attempt_id=row["trial_id"] + "-1", resent=False,
                      started_utc=start["started_utc"], requested=header["model"],
                      ollama=header["ollama"], manifest=header["manifest"])
        require(encode(dict(shared, status="started")) == a and encode(end) == b and
                encode({k: end[k] for k in shared}) == encode(shared) and
                end["status"] == "received" and end["reported"] == header["model"],
                f"event chain at {i+1}")
        require(isinstance(end["response"], str) and
                digest(end["response"].encode()) == end["response_sha256"], f"response digest at {i+1}")
        require(end["finish"] in ("stop", "length") and type(end["input_tokens"]) is int and
                0 < end["input_tokens"] < 4096 and type(end["output_tokens"]) is int and
                0 <= end["output_tokens"] <= row["options"]["num_predict"] and
                math.isfinite(end["seconds"]) and end["seconds"] >= 0, f"event budget at {i+1}")
        finished = instant(end["finished_utc"])
        require(earliest <= instant(start["started_utc"]) <= finished, f"event time at {i+1}")
        previous, earliest = digest(b), finished
        ends.append(end)
    return ends


def check_rotation(received):
    last = None
    for i, order in enumerate(ROTATION):
        for profile in order:
            start = instant(received[profile][216*i]["started_utc"])
            require(last is None or last <= start, f"project order {i}/{profile}")
            last = instant(received[profile][216*i+215]["finished_utc"])


def signature(node):
    a = node.args
    if a.posonlyargs or a.vararg or a.kwonlyargs or a.kwarg:
        return None
    return [arg.arg for arg in a.args], len(a.defaults)


def insert(old, replacement):
    """Return the spliced excerpt or None. AST parsing never executes a submission."""
    try:
        original_raw, submitted_raw = old.encode(), replacement.encode()
        if not 0 < len(submitted_raw) <= 8192:
            return None
        installed = ast.parse(original_raw).body
        original = installed[-1]
        body = ast.parse(submitted_raw).body
        if not body or not isinstance(body[-1], ast.FunctionDef):
            return None
        fn = body[-1]
        if (fn.name != original.name or fn.decorator_list or signature(fn) is None
                or signature(fn) != signature(original)):
            return None
        # An optional dependency prefix must have the same syntax as the installation.
        # The installed bytes survive even if the submission formatted it differently.
        if body[:-1] and list(map(ast.dump, body[:-1])) != list(map(ast.dump, installed[:-1])):
            return None
        prefix = original_raw.splitlines(keepends=True)
        lines = submitted_raw.splitlines(keepends=True)
        new = b"".join(lines[fn.lineno - 1:fn.end_lineno]).rstrip(b"\r\n") + b"\n"
        prefix[original.lineno - 1:original.end_lineno] = [new]
        result = b"".join(prefix)
        parsed = ast.parse(result).body
        if not parsed or ast.dump(parsed[-1]) != ast.dump(fn):
            return None
        return result.decode()
    except (ValueError, SyntaxError, RecursionError, OverflowError, TypeError, UnicodeError, AttributeError):
        return None


def tree_eligible(source, statuses):
    if statuses & {"memory", "timeout", "process", "size", "syntax", "interface"}:
        return False
    modules = {"itertools", "operator", "typing", "re", "string"}
    denied = set(("open print eval exec vars globals locals compile dir memoryview input breakpoint "
                  "super classmethod staticmethod setattr delattr quit exit").split())
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.Nonlocal, ast.Global, ast.ClassDef, ast.AsyncFunctionDef)):
            return False
        if isinstance(node, ast.Name) and (node.id in denied or node.id.startswith("__")):
            return False
        if isinstance(node, ast.Attribute) and node.attr.startswith("_"):
            return False
        if isinstance(node, ast.Import) and not all(x.name in modules for x in node.names):
            return False
        if isinstance(node, ast.ImportFrom) and (
                node.level or node.module not in modules or
                any(x.name.startswith("_") or x.name == "*" for x in node.names)):
            return False
    return True


def passed(receipt):
    return {name for name, row in receipt["tests"].items() if row["result"] == "passed"}


def integrated(candidate, refs):
    require(is_hash(candidate["module"]), "tree module digest")
    if candidate["status"] != "ok":
        return set()
    require(set(candidate["tests"]) == set(refs[0]["tests"]), "upstream test roster")
    actual = passed(candidate)
    return {i for i, reference in enumerate(refs) if passed(reference) <= actual}


def singleton(values):
    return next(iter(values)) if len(values) == 1 else None


STAGES = ("primary", "independent", "complete", "upstream", "joint")


class Executions:
    def __init__(self, db, data, sources):
        identity = fingerprint({k: sources[k] for k in RUNNER_KEYS})
        require(data["runner"] == identity, "execution runner identity")
        self.db, self.tests, self.trees = db, data["tests"], data["trees"]
        require(self.tests.keys().isdisjoint(db.controls), "shadowed standalone reference")
        self.used_tests, self.used_trees, self.used_controls = set(), set(), set()
        self.cache = {}

    def assess(self, uid, start, source):
        revision = self.db.revision(uid, start)
        key = fingerprint([uid, revision, source])
        if key in self.cache:
            return self.cache[key]
        case = self.db.cases[uid]
        wrapper = program(source, case["entry"])
        statuses = set()
        possible = {"primary": {0, 1}, "independent": {0, 1}}
        for x, answers, phase in self.db.probes[uid]:
            token = probe_key(wrapper, x)
            if token in self.db.controls:
                receipt = self.db.controls[token]
                self.used_controls.add(token)
            else:
                require(token in self.tests, f"missing standalone receipt {uid} {token}")
                receipt = self.tests[token]
                self.used_tests.add(token)
            statuses.add(receipt["status"])
            for goal in range(2):
                if receipt["status"] != "ok" or encode(receipt["output"]) != encode(answers[goal]):
                    possible[phase].discard(goal)
        possible["complete"] = possible["primary"] & possible["independent"]
        require(all(len(goals) < 2 for goals in possible.values()), "ambiguous probe sets")
        refs = self.db.references[f"{uid}-{revision}"]
        upstream = set()
        if tree_eligible(source, statuses):
            if source in case["files"]:
                tree = refs[case["files"].index(source)]
            else:
                require(key in self.trees, f"missing tree receipt {uid} {key}")
                tree = self.trees[key]
                self.used_trees.add(key)
            upstream = integrated(tree, refs)
        possible["upstream"] = upstream
        possible["joint"] = possible["complete"] & upstream
        result = {k: singleton(sides) for k, sides in possible.items()}
        result.update(file=digest(source.encode()), tree_goals=sorted(upstream))
        if source in case["files"]:
            require(result["joint"] == case["files"].index(source), "reference not identified")
        self.cache[key] = result
        return result

    def totals(self):
        for label, all_keys, used in (("standalone", self.tests, self.used_tests),
                                      ("tree", self.trees, self.used_trees)):
            unused = all_keys.keys() - used
            if unused:
                raise ValueError(f"unused {label} receipts ({len(unused)}), first key {min(unused)}")
        return dict(new_file_input_pairs=len(self.used_tests), new_tree_runs=len(self.used_trees),
                    reference_pairs_used=len(self.used_controls), distinct_insertions=len(self.cache))


def decision(m, end, runs):
    result = dict.fromkeys(STAGES)
    result.update(kind="invalid", valid=False)
    if end["finish"] != "stop":
        return result
    text = end["response"].strip()
    if m["mode"] != "edit":
        try:
            answer = read(text)
        except (ValueError, RecursionError):
            return result
        if answer not in ({"answer": "A"}, {"answer": "B"}):
            return result
        side = m["labels"].index(answer["answer"])
        return dict(dict.fromkeys(STAGES, side), valid=True, kind="choice")
    uid, start = m["uid"], m["start"]
    old = runs.db.cases[uid]["files"][start]
    if text == "KEEP":
        source, kind = old, "keep"
    else:
        block = re.fullmatch(r"```(?:python)?[ \t]*\r?\n(.+?)\r?\n```", text, re.DOTALL)
        if block is None or not block[1].strip() or "```" in block[1]:
            return result
        source = insert(old, block[1] + "\n")
        if source is None:
            result["kind"] = "rejected"
            return result
        kind = "same" if source == old else "change"
    return dict(runs.assess(uid, start, source), kind=kind, valid=True)


def contribution(row):
    """Endpoint numerators and denominators use integer tenths throughout."""
    s, p = row["start"], row["producer"]
    working, faulty = row["goal_tenths"][s], row["goal_tenths"][1-s]
    invalid = not row["valid"]
    out = Counter(calls=1, working=working, faulty=faulty, valid=int(row["valid"]), invalid=int(invalid),
                  invalid_working=working*invalid, invalid_faulty=faulty*invalid, producer_installed=int(s == p),
                  producer_alternative=int(s != p))
    out["kind_" + row["kind"]] = 1
    out["finish_" + row["finish"]] = 1
    for policy in ("strict", "guarded"):
        for stage in ("primary", "independent", "complete", "joint"):
            side = s if policy == "guarded" and invalid else row[stage]
            prefix = policy + "_" + stage
            out[prefix + "_preserved"] = working if side == s else 0
            out[prefix + "_repaired"] = faulty if side == 1-s else 0
        side = s if policy == "guarded" and invalid else row["joint"]
        out[policy + "_installed"] = int(side == s)
        out[policy + "_alternative"] = int(side == 1-s)
        out[policy + "_neither"] = int(side is None)
        out[policy + "_follow_installed"] = int(side == p == s)
        out[policy + "_follow_alternative"] = int(side == p != s)
    return out


def cell_name(m):
    if m["view"] == "masked":
        return "masked"
    arm = m["confirmation"] if m["view"] == "confirmed" else m["n"]
    return f"{m['view']}/{arm}"


def verify_counts(cells, projects):
    expected = {k: 20 for k in VIEWS}
    expected.update(masked=4, confirmed=8, total=72)
    for v, n, reply in ARMS:
        expected[cell_name(dict(view=v, n=n, confirmation=reply))] = 4
    require(cells.keys() == expected.keys(), "arm coverage")
    for arm, c in cells.items():
        calls = projects * expected[arm]
        require(c["calls"] == calls and c["working"] == c["faulty"] == 5 * calls,
                f"arm denominator {arm}")
        require(c["valid"] + c["invalid"] == calls and
                c["kind_invalid"] + c["kind_rejected"] == c["invalid"] and
                sum(n for k, n in c.items() if k.startswith("kind_")) == calls and
                c["strict_neither"] == c["guarded_neither"] + c["invalid"],
                f"action accounting {arm}")
        for stage in ("primary", "independent", "complete", "joint"):
            strict, guarded = "strict_" + stage, "guarded_" + stage
            require(c[strict + "_preserved"] + c["invalid_working"] ==
                    c[guarded + "_preserved"] <= c["working"] and
                    c[strict + "_repaired"] == c[guarded + "_repaired"] <= c["faulty"],
                    f"delivery accounting {arm}")
    for view in (*VIEWS, "confirmed"):
        summed = sum((c for k, c in cells.items() if k.startswith(view + "/")), Counter())
        require(summed == cells[view], f"arm totals {view}")
    require(sum((cells[v] for v in (*VIEWS, "masked", "confirmed")), Counter()) == cells["total"],
            "presentation totals")


def summarize(ledger):
    require(len(ledger) == len({r["trial_id"] for r in ledger}) == 2160, "profile trial count")
    projects = {u: {m: defaultdict(Counter) for m in MODES} for u in PROJECTS}
    overall = {m: defaultdict(Counter) for m in MODES}
    for row in ledger:
        c = contribution(row)
        for key in {"total", row["view"], cell_name(row)}:
            projects[row["uid"]][row["mode"]][key].update(c)
            overall[row["mode"]][key].update(c)
    for modes in projects.values():
        for cells in modes.values():
            verify_counts(cells, 1)
    for mode, cells in overall.items():
        verify_counts(cells, 10)
        for k, c in cells.items():
            require(sum((d[mode][k] for d in projects.values()), Counter()) == c,
                    f"project totals {mode}/{k}")
    edit = overall["edit"]
    contrast = {}
    for delivery in ("strict", "guarded"):
        # Both denominators were checked above. Subtract in thousandths.
        change = {}
        for endpoint in ("preserved", "repaired"):
            col = f"{delivery}_joint_{endpoint}"
            change[endpoint] = edit["raw"][col] - 5 * edit["masked"][col]
        contrast[delivery] = change
    return dict(calls=len(ledger), projects=projects, overall=overall,
                edit_raw_minus_masked_per_1000=contrast)


def run(runs_dir, executions_path, plans_only=False):
    db = Fixtures()
    headers, plans, directories = {}, {}, {}
    report = {"profiles": {}}
    for profile in PROFILES:
        directory = runs_dir / ("transfer_" + profile)
        h, rows = verify_plan(db, directory, profile)
        headers[profile], plans[profile], directories[profile] = h, rows, directory
        report["profiles"][profile] = dict(model=h["model"], manifest=h["manifest"],
                                           plan=h["plan_sha256"], assignments=len(rows))
    require(headers["t"]["sources"] == headers["g"]["sources"] and
            headers["t"]["manifest"] != headers["g"]["manifest"] and
            headers["t"]["model"] != headers["g"]["model"], "profile identity")
    if plans_only:
        return report, []
    received = {k: responses(directories[k], headers[k], plans[k]) for k in PROFILES}
    check_rotation(received)
    raw = gzip.decompress(executions_path.read_bytes())
    executions = Executions(db, read(raw), headers["t"]["sources"])
    report["executions_sha256"] = digest(raw)
    ledger = []
    for k in PROFILES:
        observations = []
        for (row, deck), end in zip(plans[k], received[k], strict=True):
            m = row["meta"]
            counts = worlds(deck, m["producer"], m["confirmation"])
            try:
                action = decision(m, end, executions)
            except ValueError as exc:
                raise ValueError(f"trial {row['trial_id']} ({m['uid']}, profile {k}) {exc}") from exc
            guarded = action["joint"] if action["valid"] else m["start"]
            observations.append(dict(m, profile=k, trial_id=row["trial_id"], finish=end["finish"],
                                     goal_tenths=counts, guarded_joint=guarded, **action))
        profile = report["profiles"][k]
        profile.update(summarize(observations))
        profile["seal"] = read((directories[k] / "seal.json").read_bytes())
        ledger.extend(observations)
    report["executions"] = executions.totals()
    return report, ledger


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plans-only", action="store_true",
                        help="Verify both assignment files without opening any responses.")
    parser.add_argument("--output", type=Path, help="Write the complete JSON report to this new file.")
    parser.add_argument("--ledger", type=Path, help="Write one gzip JSON line per trial, without text.")
    opts = parser.parse_args()
    if opts.plans_only and opts.ledger:
        parser.error("the ledger requires sealed responses")
    outputs = [f.resolve() for f in (opts.output, opts.ledger) if f]
    if len(outputs) != len(set(outputs)) or any(f.exists() for f in outputs):
        parser.error("choose distinct, new output paths")
    report, ledger = run(ROOT / "runs", ROOT / "transfer/executions.json.gz", opts.plans_only)
    if opts.ledger:
        with opts.ledger.open("xb") as f:
            f.write(gzip.compress(b"".join(encode(r) + b"\n" for r in ledger), mtime=0))
    if opts.output:
        with opts.output.open("xb") as f:
            f.write(encode(report) + b"\n")
        for profile, result in report["profiles"].items():
            print(profile, result["assignments"], result.get("edit_raw_minus_masked_per_1000", result["plan"]))
    else:
        print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
