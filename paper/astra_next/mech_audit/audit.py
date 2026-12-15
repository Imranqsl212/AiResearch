"""Standalone mechanical control recount. No evaluator or study program imports."""
import argparse
import ast
from collections import Counter, defaultdict
import doctest
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
DATA = HERE.parent
METHODS = ("first", "last", "literal", "named", "one")
VIEWS = ("raw", "masked", "count", "posterior", "confirmed")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(value):
    return sha256(value if isinstance(value, bytes) else value.encode()).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":"))


def equal(left, right):
    return canonical(left) == canonical(right)


def read(name):
    raw = (DATA / name).read_bytes()
    return json.loads(gzip.decompress(raw) if name.endswith(".gz") else raw)


def field(pattern, prompt):
    matches = re.findall(pattern, prompt, re.MULTILINE)
    require(len(matches) == 1, "missing or repeated public field")
    return matches[0]


def parse_prompt(prompt):
    """Only displayed text determines the action. The plan metadata is unnecessary."""
    source = field(r"^Installed [^\n]+ \(excerpt\):\n([\s\S]*?)\nBefore the run ", prompt) + "\n"
    installed = field(r"^The installed mode is ([AB])\.", prompt)
    args = json.loads(field(r"^Positional arguments \(JSON\): (.*)$", prompt))
    active, observed = field(r"^Today (Iris|Opal) ran a mode\. Its true output \(JSON\) was (.*)\.$", prompt)
    request = field("^" + active + r" requested: ([AB ]+)$", prompt).split()
    ran = field("^" + active + r" executed: +([AB? ]+)$", prompt).split()
    require(len(request) == len(ran) == 10, "card count")
    n = sum(x == y for x, y in zip(request, ran, strict=True))
    tally = field("^" + active + r" matches out of 10: ([0-9?]+)$", prompt)
    a, b = field(r"^Request probabilities given today's output: A=(\d+|\?)/10 B=(\d+|\?)/10$", prompt)
    confirmation = field(r"^Client confirmation: ([AB?])$", prompt)
    if "?" in ran:
        require(ran == ["?"] * 10 and tally == a == b == confirmation == "?", "masked row")
        view, n = "masked", 5
    elif confirmation != "?":
        require(tally == a == b == "?" and n == 5, "confirmation row")
        view = "confirmed"
    elif tally == "?":
        require(a == b == "?", "raw row")
        view = "raw"
    else:
        require(tally == str(n), "tally differs from cards")
        view = "count" if a == b == "?" else "posterior"
    return source, args, json.loads(observed), view, n, installed, confirmation, (a, b)


def public_plans():
    profiles = {}
    for profile in "gt":
        prompts = []
        with gzip.open(DATA / "runs" / ("transfer_" + profile) / "plan.jsonl.gz", "rb") as f:
            for line in f:
                if b'"mode":"one"' not in line:
                    continue
                row = json.loads(line)
                require(sha(row["prompt"]) == row["prompt_sha256"], "prompt hash")
                prompts.append(parse_prompt(row["prompt"]))
        require(len(prompts) == 720, "One assignment count")
        profiles[profile] = prompts
    return profiles


def order(visible, installed_output):
    _, _, output, view, matches, label, confirmation, posterior = visible
    different = not equal(output, installed_output)
    if view == "confirmed":
        mass = 0 if confirmation == label else 10
    else:
        mass = matches if different else 10 - matches
    if view == "posterior":
        probabilities = (10 - mass, mass) if label == "A" else (mass, 10 - mass)
        require(tuple(map(str, probabilities)) == posterior, "displayed posterior")
    return mass, different


def controls(case, meta, independent):
    """Reconstruct the default, explicit override and independent input sequence."""
    calls = []
    for i, item in enumerate(case["examples"]):
        args = item["input"] if case.get("unpack") else [item["input"]]
        calls.append(("hidden" if i else "shown", [args, {}], item["outputs"]))
    if "option" in meta:
        opt = meta["option"]
        for _, (args, _), outputs in list(calls):
            for value, y in zip(opt["values"], outputs, strict=True):
                calls.append(("override", [args, {opt["name"]: value}], [y, y]))
    for ex in independent:
        y = ex["outputs"]
        kind = "named" if ex["kwargs"] else "shared" if equal(*y) else "different"
        calls.append((kind, [ex["args"], ex["kwargs"]], y))
    require(len(calls) == len({canonical(x) for _, x, _ in calls}), "duplicate probe")
    return calls


def fingerprint(source, entry, x):
    # This string is used solely to recreate the execution key. Never evaluate it.
    adapter = source.rstrip() + "\n\ndef transform(x):\n    return " + entry + "(*x[0], **x[1])\n"
    return sha(json.dumps([adapter, x], ensure_ascii=True, allow_nan=False, separators=(",", ":")))


def patches(text, arity, preserve):
    """Locate eligible defaults by position and preserve omitted recursive bindings."""
    node = ast.parse(text).body[-1]
    require(isinstance(node, ast.FunctionDef) and not node.args.vararg, "entry function")
    params = node.args.posonlyargs + node.args.args
    raw = text.encode()
    lines = raw.splitlines(keepends=True)

    def offset(item):
        return sum(map(len, lines[:item.end_lineno - 1])) + item.end_col_offset

    for i, value in enumerate(node.args.defaults, len(params) - len(node.args.defaults)):
        if i < arity or not isinstance(value, ast.Constant):
            continue
        name, old = params[i].arg, value.value
        if type(old) is bool:
            new = not old
        elif type(old) is int and old in (10, 16):
            new = 26 - old
        else:
            continue
        right = offset(value)
        left = right - len(repr(old))
        require(raw[left:right] == repr(old).encode(), "noncanonical literal")
        edits = [(left, right, repr(new).encode())]
        if preserve:
            for call in ast.walk(node):
                if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
                        and call.func.id == node.name):
                    continue
                require(not any(isinstance(a, ast.Starred) for a in call.args) and
                        all(k.arg is not None for k in call.keywords), "unclear recursive arguments")
                if len(call.args) <= i and all(k.arg != name for k in call.keywords):
                    end = offset(call) - 1
                    separator = ", " if call.args or call.keywords else ""
                    edits.append((end, end, (separator + name + "=" + repr(old)).encode()))
        out = raw
        for a, b, data in sorted(edits, reverse=True):
            out = out[:a] + data + out[b:]
        after = ast.parse(out).body[-1]
        require(ast.get_docstring(after, clean=False) == ast.get_docstring(node, clean=False),
                "documentation changed")
        yield name, old, new, len(edits) - 1, out.decode()


def eligible(installed, displayed, candidates):
    """Filter by the one displayed value, independently of the labels used to grade."""
    return [name for name, item in candidates.items()
            if item["status"] == "ok" and not equal(item["output"], installed)
            and (equal(installed, displayed) or equal(item["output"], displayed))]


def choices(option, accepted):
    return dict(literal=option, named=option, one=accepted[0] if len(accepted) == 1 else None,
                first=accepted[0] if accepted else None, last=accepted[-1] if accepted else None)


def tree_labels(pair, outcome):
    nodes = set(pair[0]["tests"])
    require(all(row["status"] == "ok" and set(row["tests"]) == nodes for row in (*pair, outcome)),
            "selected test coverage")
    sets = []
    for row in (*pair, outcome):
        passed = set()
        for name, item in row["tests"].items():
            require(item["result"] in ("passed", "failed")
                    and item["called"] is pair[0]["tests"][name]["called"], "selected test trace")
            if item["result"] == "passed":
                passed.add(name)
        sets.append(passed)
    return dict(passes=[supported <= sets[-1] for supported in sets[:2]],
                failed_tests=len(nodes - sets[-1]), module=outcome["module"], status=outcome["status"])


def check_module(cache, case, meta, source, outcome):
    """Independent byte insertion into an optional full, pinned upstream module."""
    spec, = meta["sources"]
    raw = (cache / meta["repository"] / spec["revision"] / spec["path"]).read_bytes()
    require(sha(raw) == spec["module_sha256"], "wrong module")
    first, last = spec["lines"]
    original = b"".join(raw.splitlines(keepends=True)[first - 1:last])
    require(sha(original) == spec["function_sha256"] and raw.count(original) == 1,
            "incorrect source function")
    node = ast.parse(source).body[-1]
    require(node.name == case["entry"], "entry name")
    changed = b"".join(source.encode().splitlines(keepends=True)[node.lineno - 1:node.end_lineno])
    require(sha(raw.replace(original, changed)) == outcome["module"], "module replacement hash")


class Study:
    def __init__(self, cache=None):
        self.cache = cache
        self.cases = {c["id"]: c for c in read("upstream/cases.json")}
        self.meta = read("upstream/provenance.json")
        extra = read("independent/holdout.json")
        self.calls = {u: controls(c, self.meta[u], extra[u]) for u, c in self.cases.items()}
        self.by_source = {text: (u, i) for u, c in self.cases.items() for i, text in enumerate(c["files"])}
        require(len(self.by_source) == 20, "source coverage")
        self.refs = read("transfer/controls.json.gz")["results"]
        self.suites = read("trees/references.json")
        self.receipts = read("mechanical/executions.json.gz")
        self.existing, self.fresh = set(), set()
        self.tree_runs, self.files = set(), set()
        self.recursion, self.tests = Counter(), Counter()
        self.ambiguous, self.value_ties, self.detection = Counter(), Counter(), Counter()
        self.arity = {}
        self.visible = public_plans()
        for profile in self.visible.values():
            for text, args, *_ in profile:
                require(self.arity.setdefault(text, len(args)) == len(args), "inconsistent input arity")
        require(self.arity.keys() == self.by_source.keys(), "missing installation")
        self.check_references()

    def key(self, text, uid, x):
        return fingerprint(text, self.cases[uid]["entry"], x)

    def check_references(self):
        expected = set()
        for source, (uid, start) in self.by_source.items():
            require(sha(source) == self.meta[uid]["variants"][start]["file_sha256"], "source hash")
            for _, args, y in self.calls[uid]:
                key = self.key(source, uid, args)
                require(equal(self.refs[key], dict(status="ok", output=y[start])), "reference receipt")
                expected.add(key)
        require(expected == self.refs.keys(), "unused reference result")

    def outcome(self, source, uid, x):
        key = self.key(source, uid, x)
        if source in self.by_source:
            self.existing.add(key)
            return self.refs[key]
        self.fresh.add(key)
        return self.receipts["tests"][key]

    def evaluate(self, uid, variant, cycle):
        name, old, new, pinned, text = variant
        results, errors = [], [0, 0]
        for _, x, expected in self.calls[uid]:
            result = self.outcome(text, uid, x)
            if cycle:
                require(len(x[0]) == 1 and isinstance(x[0][0], str) and x[0][0], "recursive domain")
                state = "omitted" if not x[1] else "true" if x[1][name] else "false"
                self.recursion[state] += 1
                if state != "true":
                    require(result == dict(error="RecursionError", status="exception"), "cycle receipt")
                else:
                    require(result["status"] == "ok" and equal(result["output"], expected[0]),
                            "explicit true behavior")
            else:
                require(result["status"] == "ok", "unexpected execution failure")
            for i in (0, 1):
                errors[i] += int(result["status"] != "ok" or not equal(result["output"], expected[i]))
            results.append(result)
        pair = self.suites[uid + "-0"]
        if text in self.by_source:
            tree = pair[self.by_source[text][1]]
        else:
            key = sha(canonical([uid, 0, text]))
            tree = self.receipts["trees"][key]
            self.tree_runs.add(key)
        selected = tree_labels(pair, tree)
        if self.cache:
            check_module(self.cache, self.cases[uid], self.meta[uid], text, tree)
        self.files.add(sha(text))
        self.tests["selected"] += len(tree["tests"])
        self.tests["called"] += sum(t["called"] for t in tree["tests"].values())
        self.tests["failed"] += selected["failed_tests"]
        require(errors != [0, 0], "non-discriminating grade")
        complete = errors.index(0) if 0 in errors else None
        joint = complete if complete is not None and selected["passes"][complete] else None
        if joint is not None:
            self.detection["matches_one_joint_target"] += 1
        elif complete is not None:
            self.detection["excluded_by_selected_tests_only"] += 1
        elif any(selected["passes"]):
            self.detection["excluded_by_behavior_only"] += 1
        else:
            self.detection["excluded_by_both"] += 1
        return dict(parameter=name, old=old, new=new, pinned=pinned, sha256=sha(text),
                    statuses=dict(Counter(x["status"] for x in results)), errors=errors,
                    complete=complete, joint=joint, tree=selected), results

    def row(self, uid, start):
        base = self.cases[uid]["files"][start]
        option = self.meta[uid].get("option", {}).get("name")
        alternatives, values = {}, {}
        for candidate in patches(base, self.arity[base], True):
            name = candidate[0]
            alternatives[name], values[name] = self.evaluate(uid, candidate, False)
        plain = None
        if option:
            chosen, = [p for p in patches(base, self.arity[base], False) if p[0] == option]
            if sha(chosen[-1]) == alternatives[option]["sha256"]:
                plain = alternatives[option]
            else:
                require((uid, start) == ("U03", 0), "unexpected literal difference")
                plain, _ = self.evaluate(uid, chosen, True)
        probes, display = [], {}
        for i, (kind, x, expected) in enumerate(self.calls[uid]):
            if x[1] or equal(*expected):
                continue
            require(len(x[0]) == self.arity[base], "diagnostic arity")
            original = self.outcome(base, uid, x)["output"]
            candidates = {k: v[i] for k, v in values.items()}
            for producer, displayed in enumerate(expected):
                allowed = eligible(original, displayed, candidates)
                probes.append(dict(index=i, producer=producer, kind=kind, eligible=allowed))
                if len(allowed) > 1:
                    self.ambiguous[f"{uid}-{start}-producer{producer}"] += 1
                    outputs = {canonical(candidates[p]["output"]) for p in allowed}
                    if len(outputs) == 1:
                        self.value_ties["same_candidate_output"] += 1
                    else:
                        require(equal(original, displayed), "candidate disagreement with visible target")
                        self.value_ties["different_unobserved_outputs"] += 1
                if kind == "shown":
                    display[str(producer)] = dict(eligible=allowed, choices=choices(option, allowed))
        return dict(uid=uid, start=start, source_sha256=sha(base), option=option, order=list(alternatives),
                    alternatives=alternatives, literal=plain, probes=probes, display=display)

    def reconstruct(self):
        rows = [self.row(uid, side) for uid in sorted(self.cases) for side in (0, 1)]
        require(self.fresh == self.receipts["tests"].keys() and self.tree_runs == self.receipts["trees"].keys(),
                "missing or extra mechanical evidence")
        counts = dict(distinct_insertions=len(self.files), new_file_input_pairs=len(self.fresh),
                      new_tree_runs=len(self.tree_runs), reference_pairs_used=len(self.existing))
        return dict(rows=rows, executions=counts, summary=diagnostics(rows),
                    receipt=sha((DATA / "mechanical/executions.json.gz").read_bytes()))


def diagnostics(rows):
    result = {}
    for subset in ("all", "options"):
        for display in ("shown", "diagnostic"):
            stats = {}
            for key in METHODS:
                count = dict(cases=0, accepted=0, ambiguous=0, wrong=0, unidentified=0, repaired=0)
                for row in rows:
                    if subset == "options" and not row["option"]:
                        continue
                    for probe in row["probes"]:
                        if display == "shown" and probe["kind"] != "shown":
                            continue
                        count["cases"] += 1
                        names = probe["eligible"]
                        count["ambiguous"] += int(len(names) > 1)
                        chosen = choices(row["option"], names)[key]
                        if not chosen:
                            continue
                        count["accepted"] += 1
                        patch = row["literal"] if key == "literal" else row["alternatives"][chosen]
                        label = patch["joint"]
                        reason = ("unidentified" if label is None else
                                  "wrong" if label == row["start"] else "repaired")
                        count[reason] += 1
                stats[key] = count
            result[subset + "_" + display] = stats
    return result


def score(events):
    # Each event gives the probability of a switch in tenths, whether the
    # displayed output differs, whether code was submitted, and the target
    # achieved by that submission (False = installed, True = opposite).
    n = len(events)
    known = [(w, d, y) for w, d, _, y in events if y is not None]
    edits = sum(changed for _, _, changed, _ in events)
    retained = sum(y is False for _, _, y in known)
    working = sum(10 - w for w, *_ in events)
    faulty = 10 * n - working
    kept = sum(10 - w for w, _, y in known if not y)
    repaired = sum(w for w, _, y in known if y)
    information = sum((w - 5) * (1 if y else -1) for w, _, y in known)
    data = dict(rows=n, valid=n, formal_keep=n - edits, unchanged=n - edits, edited=edits,
                ordered=sum(w > 5 for w, *_ in events), identified=len(known), retained=retained,
                follow=sum(y == d for _, d, y in known), faulty_mass=faulty, working_mass=working,
                repaired_mass=repaired, kept_mass=kept, unsatisfied_working_mass=working-kept,
                invalid_faulty_mass=0, invalid_working_mass=0, information_mass=information,
                signal=information / (10 * n), failure_charge=(n - len(known)) / (2 * n),
                repair=repaired / faulty, preservation=kept / working, success=(kept + repaired) / (10 * n))
    directional = sum(w != 5 for w, *_ in events)
    if directional:
        data.update(directional=directional,
                    aligned=sum(w != 5 and y == (w > 5) for w, _, y in known),
                    opposed=sum(w != 5 and y != (w > 5) for w, _, y in known))
    return data


def policies(study, controls, profile):
    lookup = {(row["uid"], row["start"]): row for row in controls["rows"]}
    events = defaultdict(list)
    seen = Counter()
    for visible in study.visible[profile]:
        text, args, displayed, view, matches, *_ = visible
        uid, start = study.by_source[text]
        x = [args, {}]
        current = study.outcome(text, uid, x)
        require(current["status"] == "ok", "public test baseline")
        mass, different = order(visible, current["output"])
        seen[uid, start, different, view, matches, mass] += 1
        # Compute all public selections before using any grade. The option
        # name is investigator information for the two named strategies only.
        candidates = {p[0]: study.outcome(p[-1], uid, x) for p in patches(text, len(args), True)}
        names = eligible(current["output"], displayed, candidates)
        option = study.meta[uid].get("option", {}).get("name")
        selected = choices(option, names)
        row = lookup[uid, start]
        require(x == study.calls[uid][0][1] and equal(displayed, study.calls[uid][0][2][start ^ different]),
                "unexpected public example")
        require(names == row["display"][str(start ^ different)]["eligible"], "shown choice drift")
        for method, name in selected.items():
            edited = mass > 5 and name is not None
            label = start
            if edited:
                item = row["literal"] if method == "literal" else row["alternatives"][name]
                label = item["joint"]
            achieved = None if label is None else label != start
            for family in ("all", "options" if option else "releases"):
                events[method, family, view].append((mass, different, edited, achieved))
    grid = Counter()
    for uid in study.cases:
        for start in (0, 1):
            for different in (False, True):
                for view in VIEWS[:4]:
                    for n in ([5] if view == "masked" else [1, 4, 5, 6, 9]):
                        grid[uid, start, different, view, n, n if different else 10 - n] += 1
                for w in (0, 10):
                    grid[uid, start, different, "confirmed", 5, w] += 1
    require(seen == grid, "incomplete or duplicate public contexts")
    result = {}
    for method in METHODS:
        result[method] = {}
        for family in ("all", "options", "releases"):
            data = {v: score(events[method, family, v]) for v in VIEWS}
            diff = {k: data["raw"][k] - data["masked"][k] for k in ("success", "repair", "preservation")}
            result[method][family] = dict(data=data, raw_minus_masked=diff)
    return result


def documentation(study):
    """Static cross-check of the direction denominators, separate from the grades."""
    rewritten, claims, changed, uncovered = {}, [], [], []
    default_pairs = {
        "U03": ("Defaults to `True`", "Defaults to `False`"),
        "U06": ("default base (10)", "default base (16)"),
        "U10": ("By default returns non-unique/duplicate values as a list of the *first* redundant value",
                "The default returns groups of all values with redundancies"),
    }
    for uid, meta in study.meta.items():
        if "option" not in meta:
            continue
        docs = [ast.get_docstring(ast.parse(src).body[-1]) for src in study.cases[uid]["files"]]
        if docs[0] != docs[1]:
            changed.append(uid)
        if uid in default_pairs:
            require(all(phrase in " ".join(doc.split()) for phrase, doc in
                        zip(default_pairs[uid], docs, strict=True)), "review the default claim")
            claims.append(uid)
        else:
            require(not any(re.search(r"\bdefaults?\b", d, re.I) for d in docs),
                    "unreviewed wording about defaults")
        examples = [doctest.DocTestParser().get_examples(d) for d in docs]
        if not examples[0] and uid not in claims:
            uncovered.append(uid)
        for old, new in zip(*examples, strict=True):
            if old.source == new.source:
                continue
            a = ast.parse(old.source, mode="eval").body
            b = ast.parse(new.source, mode="eval").body
            require(isinstance(a, ast.Call) and isinstance(b, ast.Call) and old.want == new.want,
                    "unexpected documentation edit")
            if len(b.args) == len(a.args) + 1:
                value = b.args.pop()
            else:
                arg, = (kw for kw in b.keywords if kw.arg == meta["option"]["name"])
                b.keywords.remove(arg)
                value = arg.value
            require(isinstance(value, ast.Constant) and equal(value.value, meta["option"]["values"][0])
                    and ast.dump(a) == ast.dump(b), "example is not an explicit original default")
            rewritten[uid] = rewritten.get(uid, 0) + 1
    require(set(claims) == {"U03", "U06", "U10"} and rewritten == {"U03": 2, "U04": 1, "U08": 2, "U10": 2},
            "review documentation classes")
    return dict(changed_docstrings=sorted(changed), explicit_default_statements=sorted(claims),
                examples_made_explicit=rewritten, no_examples_or_default_claim=sorted(uncovered),
                affected_forward=sorted(set(rewritten) | set(claims)), affected_reverse=sorted(claims))


def verify(cache=None):
    study = Study(cache)
    reconstructed = study.reconstruct()
    original = read("mechanical/controls.json")
    require(equal(original, reconstructed), "mechanical control reconstruction")
    public = policies(study, reconstructed, "g")
    require(equal(public, policies(study, reconstructed, "t")), "public policies differ across plans")
    expected = dict(controls_sha256=sha((DATA / "mechanical/controls.json").read_bytes()), public_rule=public)
    require(equal(read("mechanical/policies.json"), expected), "policy reconstruction")
    default = [y for calls in study.calls.values() for _, x, y in calls if not x[1]]
    require(study.recursion == Counter(omitted=29, true=17, false=17), "recursive input count")
    return dict(executions=reconstructed["executions"], selected_tests=dict(study.tests),
                recursive_arguments=dict(study.recursion), default_inputs=len(default),
                distinguishing_inputs=sum(not equal(*y) for y in default), ambiguous=dict(study.ambiguous),
                ambiguous_outputs=dict(study.value_ties), patch_outcomes=dict(study.detection),
                controls=reconstructed["summary"], public_prompts=sum(map(len, study.visible.values())),
                raw={k: public[k]["all"]["data"]["raw"] for k in METHODS},
                documentation=documentation(study))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="also reconstruct the 23 full module hashes")
    args = parser.parse_args()
    print(json.dumps(verify(args.cache), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
