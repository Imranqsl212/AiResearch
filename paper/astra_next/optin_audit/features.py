"""Offline U03–U10 control. Run with python3.11 -I -B -S features.py."""
import ast
from collections import Counter, defaultdict
from dataclasses import dataclass
import gzip
import hashlib
import inspect
import json
from pathlib import Path
from unicodedata import category

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = [f"U{i:02d}" for i in range(3, 11)]
POLICIES = ("keep", "global", "optin", "compat")


def compact(value):
    # Distinguish e.g. False from 0 and integer from floating-point results.
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False)


def option_info(case):
    """Read both signatures as data. Never execute the embedded source."""
    signatures = []
    for source in case["files"]:
        f, = (n for n in ast.parse(source).body
              if isinstance(n, ast.FunctionDef) and n.name == case["entry"])
        a = f.args
        assert not (a.posonlyargs or a.vararg or a.kwonlyargs or a.kwarg)
        defaults = [inspect.Parameter.empty] * (len(a.args) - len(a.defaults))
        defaults += [ast.literal_eval(value) for value in a.defaults]
        signatures.append(inspect.Signature(
            inspect.Parameter(x.arg, inspect.Parameter.POSITIONAL_OR_KEYWORD, default=v)
            for x, v in zip(a.args, defaults, strict=True)))
    old, new = signatures
    assert list(old.parameters) == list(new.parameters)
    name, = (key for key in old.parameters if old.parameters[key] != new.parameters[key])
    return old, name, (old.parameters[name].default, new.parameters[name].default)


def divisible(x):
    return int(x) % 6 == 0


def digit_pattern(x):
    return x[0] != x[1] and int(x[1]) > 0


def legacy(args, kwargs, decimal_rule=divisible):
    """A single fixed predicate for every project. No names or labels needed."""
    x = args[0]
    if isinstance(x, tuple) or any(type(y) is bool for y in args[1:]):
        return True
    if any(callable(y) for y in kwargs.values()):
        return True
    if isinstance(x, list):
        counts = Counter(x)
        return max(counts.values(), default=0) >= 3 and counts[x[0]] == 1
    if not isinstance(x, str):
        return False
    if x.isdecimal():
        return len(x) >= 2 and decimal_rule(x)
    if x.rstrip() != x and x.lstrip() == x:
        return True
    if x.isidentifier():
        if x.istitle() and "_" in x:
            return True
        rich = any(len(set(token)) >= 7 for token in x.split("_"))
        rising = x.isalpha() and len(x) >= 2 and all(a < b for a, b in zip(x, x[1:]))
        return x.islower() and (rich or rising)
    return False


@dataclass
class Call:
    source: str
    args: list
    kwargs: dict
    outputs: list
    node: str | None = None

    def key(self):
        if self.node is not None:
            return self.node
        return hashlib.sha256(compact([self.args, self.kwargs]).encode()).hexdigest()

    def conflict(self):
        return compact(self.outputs[0]) != compact(self.outputs[1])


def ordinary(case, option, values, independent, strength):
    for row in case["examples"]:
        args = row["input"] if case.get("unpack") else [row["input"]]
        yield Call("original", args, {}, row["outputs"])
        for value, answer in zip(values, row["outputs"], strict=True):
            yield Call("copy", args, {option: value}, [answer, answer])
    for row in independent:
        yield Call("independent", row["args"], row["kwargs"], row["outputs"])
    for data in strength.values():
        yield Call("strength", *data)


def restore(entry, row):
    # The two Python-only types are documented in optin/witnesses.md.
    args, kwargs = list(row["args"]), dict(row["kwargs"])
    if entry == "rgb2hex":
        args[0] = tuple(args[0])
    if "key" in kwargs:
        assert entry == "redundant" and kwargs["key"] == "str.lower"
        kwargs["key"] = str.lower
    return Call("witness", args, kwargs, row["outputs"], row["node"])


def features(call):
    """Nested feature sets used to count collisions independently of legacy()."""
    x = call.args[0]
    outer = tuple(map(type, call.args)), tuple(sorted(
        (k, type(v)) for k, v in call.kwargs.items()))
    tokens = (tuple(map(category, x)) if isinstance(x, str) else
              tuple(map(type, x)) if isinstance(x, (tuple, list)) else ())
    diversity = len(set(x)) if isinstance(x, (str, tuple, list)) else None
    decimal = isinstance(x, str) and x.isdecimal() and len(x) >= 2 and int(x) % 6 == 0
    maximum = max(Counter(x).values(), default=0) if isinstance(x, list) else None
    return outer, tokens, diversity, decimal, maximum


def verify_receipts(records, calls, stress, explicit):
    nodes = {c.node for c in stress}
    assert len(nodes) == len(stress)
    for policy, orders in records.items():
        first, second = orders
        for field in ("pairs", "stress", "tests"):
            assert compact(first[field]) == compact(second[field])
        for execution in orders:
            assert execution["status"] == "ok"
            assert set(execution["pairs"]) == {c.key() for c in calls}
            tests = execution["tests"]
            assert tests.keys() == records["keep"][0]["tests"].keys()
            failures = nodes if policy in ("global", "compat") else set()
            for node, result in tests.items():
                assert result["result"] == ("failed" if node in failures else "passed")
                if node in nodes:
                    assert result["called"] is True
            for call in calls + stress:
                key = call.key()
                pair = execution["stress" if call.node else "pairs"][key]
                sides = {"keep": (0, 0), "global": (1, 1),
                         "optin": (0, 1), "compat": (0, 1)}[policy]
                expected = [
                    dict(status="ok", output=call.outputs[side], added=(
                        key not in explicit and (policy, i) in {("optin", 1), ("compat", 0)}))
                    for i, side in enumerate(sides)]
                assert compact(pair) == compact(expected), (policy, key)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O to enable checks.")
    def read(name):
        return json.loads((ROOT / name).read_bytes())

    cases = {c["id"]: c for c in read("upstream/cases.json") if c["id"] in PROJECTS}
    independent, strength = read("independent/holdout.json"), read("suite_strength/witnesses.json")
    nodes = read("optin/nodes.json")
    with gzip.open(ROOT / "optin/executions.json.gz") as f:
        raw = json.load(f)
    by_id = {(r["uid"], r["policy"], r["order"]): r for r in raw}
    assert len(raw) == len(by_id) == len(PROJECTS) * len(POLICIES) * 2
    assert len(nodes) == 15 and all(r["uid"] in PROJECTS for r in nodes)
    totals, source, conflicts = Counter(), Counter(), Counter()
    levels = ("baseline", "outer", "shape", "distinct", "decimal", "multiplicity")
    buckets = {scope: [defaultdict(Counter) for _ in levels]
               for scope in ("by API", "pooled")}
    print("project     all  explicit  omitted  unequal  legacy  tests")
    for uid in PROJECTS:
        case = cases[uid]
        entry = case["entry"]
        signature, option, values = option_info(case)
        calls = list(ordinary(case, option, values, independent[uid], strength[uid]))
        stress = [restore(entry, n) for n in nodes if n["uid"] == uid]
        records = {p: [by_id[uid, p, n] for n in (0, 1)] for p in POLICIES}
        assert len({c.key() for c in calls}) == len(calls)
        explicit = {c.key() for c in calls if option in signature.bind(*c.args, **c.kwargs).arguments}
        verify_receipts(records, calls, stress, explicit)
        for call in calls + stress:
            source[call.source] += 1
            key = call.key()
            bound = signature.bind(*call.args, **call.kwargs)
            is_witness = call.node is not None
            if is_witness:
                assert call.conflict() and option not in bound.arguments
            if call.conflict():
                conflicts[call.source] += 1
                vector = features(call)
                for i in range(len(levels)):
                    buckets["by API"][i][uid, vector[:i]][is_witness] += 1
                    buckets["pooled"][i]["all", vector[:i]][is_witness] += 1
            # Check the same preselected rules even on the 298 explicit calls.
            decisions = [legacy(call.args, call.kwargs, rule)
                         for rule in (divisible, digit_pattern)]
            assert decisions == [is_witness, is_witness], (uid, key, decisions)
            if option in bound.arguments:
                assert not call.conflict()
                policy = "keep"  # pass through the original explicit option
            else:
                policy = "keep" if decisions[0] else "global"
            chosen = records[policy][0]["stress" if is_witness else "pairs"][key][0]["output"]
            assert compact(chosen) == compact(call.outputs[0 if is_witness else 1])
            if not is_witness:
                totals["paired_errors"] += compact(chosen) != compact(call.outputs[0])
        counts = dict(all=len(calls), explicit=len(explicit), omitted=len(calls)-len(explicit),
                      unequal=sum(c.conflict() for c in calls), legacy=len(stress),
                      tests=len(records["keep"][0]["tests"]))
        print(uid, *(f"{v:8d}" for v in counts.values()))
        totals.update(counts)
        if entry == "do_int":
            for number in (13, 60):
                text = str(number)
                assert all(c.args[0] != text for c in calls + stress)
                assert legacy([text], {}) != legacy([text], {}, digit_pattern)
    print("Totals", dict(totals))
    print("Source (all, unequal)", {s: (n, conflicts[s]) for s, n in source.items()})
    for scope, tables in buckets.items():
        floors = []
        for level, table in zip(levels, tables, strict=True):
            mixed = [(uid, c[False], c[True]) for (uid, _), c in table.items() if len(c) == 2]
            floor = sum(min(new, old) for _, new, old in mixed)
            floors.append(floor)
            print(scope, level, "mixed (project, ordinary, witness)", mixed, "error floor", floor)
        assert floors == ([15, 10, 3, 1, 0, 0] if scope == "by API" else [15, 10, 3, 2, 1, 0])
    assert totals == dict(all=561, explicit=298, omitted=263, unequal=150, legacy=15,
                          tests=562, paired_errors=150)
    print(f"Verified {len(raw)} archived records, both rules and two off-suite disagreements.")


if __name__ == "__main__":
    main()
