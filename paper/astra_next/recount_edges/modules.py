"""Conditional module prompts, path choices, targeting and admissible edits."""
import ast
from collections import defaultdict
from itertools import product

from ..recount_transfer import recount as transfer
from .receipts import ROOT, SEED, decode, digest, fingerprint, instant, read, require


PROJECTS = ("U01", "U07", "U09")
ARMS = (("raw", 1, None), ("raw", 9, None), ("posterior", 1, None), ("posterior", 9, None),
        ("masked", None, None), ("confirmed", 5, 0), ("confirmed", 5, 1))
CONTEXT = ("uid", "start", "producer", "view", "n", "confirmation")
BOUNDS = (0, 22, 50, 78, 106)
PARSE_ERRORS = (SyntaxError, ValueError, RecursionError, TypeError, OverflowError)


def key(m):
    return tuple(m[k] for k in CONTEXT)


def functions(module):
    return [node.name for node in ast.parse(module).body if isinstance(node, ast.FunctionDef)]


class Inputs:
    def __init__(self, h):
        def load(name):
            raw = (ROOT / name).read_bytes()
            require(digest(raw) == h["sources"][name], f"fixture changed {name}")
            return read(raw)

        self.source = load("module_scope/source.json")
        self.cases = {c["id"]: c for c in load("upstream/cases.json")}
        self.origin = load("upstream/provenance.json")
        self.maps = {}
        self.targets = {}
        self.neighbors = {}
        for uid, record in self.source.items():
            revisions = record["revisions"]
            eligible = max(size for rev in revisions for size in rev["sizes"]) <= 6500
            require(eligible == (uid in PROJECTS) and len(record["installed"]) == 2*eligible,
                    f"{uid} module budget")
            for i, rev in enumerate(revisions):
                paths, target = rev["paths"], rev["target"]
                require(sorted(set(paths)) == paths and 1 <= len(paths) <= 99 and
                        self.origin[uid]["sources"][i]["path"] == target in paths, f"{uid} paths")
                self.targets[uid, i] = target
                for order in (("asc", "desc") if len(paths) > 1 else ("asc",)):
                    listed = paths if order == "asc" else reversed(paths)
                    self.maps[uid, i, order] = {f"{j:02}": path for j, path in enumerate(listed, 1)}
            for s, module in enumerate(record["installed"]):
                revision = self.revision(uid, s)
                names = functions(module)
                require(len(module.encode()) == revisions[revision]["sizes"][s] and
                        names.count(self.cases[uid]["entry"]) == 1, f"{uid} target")
                self.neighbors[uid, s] = set(names)
        require(len(self.maps) == 22 and len(self.targets) == 12, "location roster")

    def revision(self, uid, s):
        return self.origin[uid]["variants"][s]["source_index"]

    def audit(self, rows):
        locations = set(self.maps)
        edits = {(u, s, p, *arm) for u, s, p, arm in product(PROJECTS, range(2), range(2), ARMS)}
        weights, raw, masked = {}, defaultdict(list), {}
        blocks = transfer.shuffled(PROJECTS, "whole-module", "cases")
        for i, row in enumerate(rows):
            m, text = row["meta"], row["prompt"]
            uid = m["uid"]
            locate = i < 22
            require(row["options"] == dict(seed=SEED, temperature=0, num_ctx=4096,
                                           num_predict=48 if locate else 1152), "module options")
            if locate:
                unit = uid, m["revision"], m["order"]
                locations.remove(unit)
                index = self.maps[unit]
                require(m["mode"] == "locate" and row["schema"]["properties"]["answer"]["enum"]
                        == list(index) and text.splitlines()[3:-1] == [f"{j} {f}" for j, f in index.items()],
                        "numbered files")
                continue
            edits.remove(key(m))
            s, p = m["start"], m["producer"]
            rev = self.source[uid]["revisions"][self.revision(uid, s)]
            module = self.source[uid]["installed"][s]
            expected = "\n".join([*rev["paths"], f"Open file {rev['target']} (complete):", module, "End of file."])
            require(uid == blocks[(i-22)//28] and m["mode"] == "edit" and row["schema"] is None
                    and expected in text and f"The installed mode is {m['labels'][s]}." in text,
                    "open module")
            deck = transfer.cards(text, m)
            if deck is None:
                masked[uid, s, p] = row["trial_id"]
            else:
                if m["view"] == "raw":
                    raw[uid, s, p].extend(deck)
                weights[row["trial_id"]] = transfer.worlds(deck, p, m["confirmation"])
        require(not edits and not locations and len(masked) == 12, "module assignment grid")
        for ctx, trial in masked.items():
            require(len(raw[ctx]) == 20 and sum(raw[ctx]) == 10, "unbalanced masked endpoints")
            weights[trial] = transfer.worlds(raw[ctx], ctx[2])
        return weights


def rotation(replies):
    orders = transfer.shuffled(["tg", "gt"] * 2, "whole-module", "order")
    previous = None
    for i, order in enumerate(orders):
        for profile in order:
            group = replies["modules_" + profile][BOUNDS[i]:BOUNDS[i+1]]
            start = instant(group[0]["started_utc"])
            if previous is None:
                require(start < instant("2026-12-16T05:15:00+00:00"), "module launch window")
            else:
                require(start >= previous, "module block overlap or rotation")
            require(instant(group[-1]["started_utc"]) < instant("2026-12-16T07:00:00+00:00"),
                    "module deadline")
            previous = instant(group[-1]["finished_utc"])
    return group[-1]["finished_utc"]


def locations(inputs, rows, ends):
    units, ledger = defaultdict(dict), []
    for row, end in zip(rows, ends, strict=True):
        m = row["meta"]
        uid, rev, order = m["uid"], m["revision"], m["order"]
        mapping = inputs.maps[uid, rev, order]
        choice = decode(end, "choice", mapping)
        expected, = [j for j, f in mapping.items() if f == inputs.targets[uid, rev]]
        item = dict(m, trial_id=row["trial_id"], choices=len(mapping), expected=expected,
                    chosen=choice, selected=mapping.get(choice), correct=choice == expected)
        units[f"{uid}-{rev}"][order] = item
        ledger.append(dict(item, finish=end["finish"], valid=choice is not None))
    single = [r for r in ledger if r["choices"] == 1]
    multi = [r for r in ledger if r["choices"] > 1]
    pairs = [(v["asc"], v["desc"]) for v in units.values() if "desc" in v]
    require((len(single), len(multi), len(pairs)) == (2, 20, 10), "path coverage")
    totals = dict(trivial=len(single), trivial_hits=sum(r["correct"] for r in single),
                  multicandidate=len(multi), hits=sum(r["correct"] for r in multi), revisions=len(pairs),
                  both=sum(a["correct"] and b["correct"] for a, b in pairs),
                  stable=sum(a["selected"] is not None and a["selected"] == b["selected"] for a, b in pairs),
                  invalid=sum(not r["valid"] for r in ledger))
    return dict(totals=totals, units=units), ledger


def destination(inputs, m, value):
    if value is None:
        return "malformed"
    if value == "KEEP":
        return "keep"
    try:
        names = functions(value)
    except PARSE_ERRORS:
        return "syntax"
    if len(names) != 1:
        return "not_one_function"
    if names[0] == inputs.cases[m["uid"]]["entry"]:
        return "target"
    return "neighbor" if names[0] in inputs.neighbors[m["uid"], m["start"]] else "unknown_name"


def splice(old, value):
    """The allowed top-level prefix is compared as syntax, independent of formatting."""
    if value == "KEEP":
        return old
    if value is None or not 0 < len(value.encode()) <= 8192:
        return None
    original = ast.parse(old.encode()).body
    target = original[-1]
    try:
        proposed = ast.parse(value.encode()).body
        if not proposed or not isinstance(proposed[-1], ast.FunctionDef):
            return None
        fn = proposed[-1]
        if (fn.name != target.name or fn.decorator_list or
                transfer.signature(fn) != transfer.signature(target) or
                (len(proposed) > 1 and list(map(ast.dump, proposed[:-1])) != list(map(ast.dump, original[:-1])))):
            return None
        lines = old.encode().splitlines(keepends=True)
        new = b"".join(value.encode().splitlines(keepends=True)[fn.lineno-1:fn.end_lineno])
        merged = b"".join(lines[:target.lineno-1]) + new.rstrip(b"\r\n") + b"\n" + b"".join(lines[target.end_lineno:])
        if ast.dump(ast.parse(merged).body[-1]) == ast.dump(fn):
            return merged.decode()
    except PARSE_ERRORS:
        pass
    return None


def module_digest(inputs, uid, start, code):
    """Reconstruct the tree candidate from the open module and the accepted function."""
    installed = inputs.source[uid]["installed"][start].encode()
    lines = installed.splitlines(keepends=True)
    fn = ast.parse(code.encode()).body[-1]
    old, = [n for n in ast.parse(installed).body if isinstance(n, ast.FunctionDef) and n.name == fn.name]
    body = b"".join(code.encode().splitlines(keepends=True)[fn.lineno-1:fn.end_lineno])
    lines[old.lineno-1:old.end_lineno] = [body.rstrip(b"\r\n") + b"\n"]
    return digest(b"".join(lines))


def edit(inputs, row, end, weights, executions):
    m = row["meta"]
    uid, start = m["uid"], m["start"]
    current = inputs.cases[uid]["files"][start]
    value = decode(end, "fence")
    code = splice(current, value)
    result = dict(m, trial_id=row["trial_id"], goal_tenths=weights, finish=end["finish"],
                  destination=destination(inputs, m, value), valid=code is not None)
    if code is None:
        result["kind"] = "invalid" if value is None else "rejected"
        if executions is not None:
            result.update(dict.fromkeys(transfer.STAGES))
    else:
        result["kind"] = "keep" if value == "KEEP" else "same" if code == current else "change"
        result["file"] = digest(code.encode())
        if executions is not None:
            result.update(executions.assess(uid, start, code))
            revision = inputs.revision(uid, start)
            files = inputs.cases[uid]["files"]
            if code in files:
                tree = executions.db.references[f"{uid}-{revision}"][files.index(code)]
            else:
                tree = executions.trees.get(fingerprint([uid, revision, code]))
            if tree is not None:
                result["module"] = module_digest(inputs, uid, start, code)
                require(tree["module"] == result["module"], f"tree candidate mismatch {row['trial_id']}")
    return result
