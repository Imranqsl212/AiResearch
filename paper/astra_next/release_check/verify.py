"""Independent checks of two families using only frozen inputs and release snippets."""
from hashlib import sha256
from itertools import product
import json
from math import inf
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
CELLS = {"".join(t) for t in product("ULD", "ULD", "ULD_$")}
PAIR = ("Aa_A7aA_7A_7B", "8bc9i4n_53g")
AFTER_WITNESSES = "A7b9mC_51n_6B_Xh_4t"
WIDTH = "Show an overview of the selected data sources."
STOP = "Loading... Please wait."


def read(path):
    return json.loads((ROOT / path).read_bytes())


def digest(obj):
    return sha256(json.dumps(obj, separators=(",", ":")).encode()).hexdigest()


def samples(case, side, target):
    uid = case["id"]
    initial = [(row["input"], row["outputs"][side]) for row in case["examples"]]
    hold = read("independent/holdout.json")[uid]
    witnesses = read("suite_strength/witnesses.json")[uid]

    def row(args, kw, labels):
        x, = args
        assert not kw or (uid == "U02" and kw == {"max_length": 45})
        return x, labels[side]

    ordinary = initial + [row(r["args"], r["kwargs"], r["outputs"]) for r in hold]
    extra = [row(*r) for r in witnesses.values()]
    assert (len(initial), len(ordinary), len(extra)) == (13, 37, 5 if uid == "U01" else 6)
    assert all(target(x) == y for x, y in ordinary + extra)
    return ordinary, extra


def required_aliases(checkout, side, target):
    key = f"U01-{checkout}"
    tests = read("trees/references.json")[key][side]["tests"]
    facts = read("exposure/public_facts.json")[key]
    names = sorted(tests)
    assert digest(names) == facts["nodes_sha256"]
    assert {str(i) for i, n in enumerate(names) if tests[n]["called"]} == set(facts["called"])
    for i, (kind, calls) in facts["called"].items():
        assert kind == "direct" and len(calls) == 1
        name = names[int(i)]
        x, y = re.fullmatch(r"tests/test_utils\.py::test_camel2snake\[(\w+)-(\w+)\]", name).groups()
        required = tests[name]["result"] == "passed"
        assert required == (target(x) == y)
        if required:
            yield x, y


def gaps(rows):
    """Read each Boolean directly from the labeled output and check repeats."""
    seen = {}
    for x, y in rows:
        assert re.fullmatch("[a-zA-Z0-9_]*", x)
        shape = re.sub("[0-9]", "D", re.sub("[A-Z]", "U", x))
        shape = re.sub("[a-z]", "L", shape) + "$"
        pos = 0
        for i, char in enumerate(x):
            cell = shape[i-1:i+2] if i else ""
            if cell in CELLS:
                split = y[pos] == "_"
                assert seen.setdefault(cell, split) == split
                pos += split
            assert y[pos] == char.lower()
            pos += 1
        assert pos == len(y)
    return CELLS - seen.keys()


def cost(cell):
    """Nonnegative charges telescope along each alphanumeric run."""
    def potential(pair):
        return int(pair[0] == "L") + int(pair == "LL")

    end = cell[2]
    base = 2 + (end == "_") if end in "_$" else 1 + potential(cell[1:])
    return base - potential(cell[:2])


def aliases(side, target, ordinary, extra):
    assert min(map(cost, CELLS)) >= 0
    pair = [(x, target(x)) for x in PAIR]
    single = [(AFTER_WITNESSES, target(AFTER_WITNESSES))]
    assert len(gaps(ordinary[:1])) == 40
    initial = [len(gaps(ordinary[:n])) for n in (13, 37)]
    assert initial == [26, 14]
    for checkout in (0, 1):
        tests = list(required_aliases(checkout, side, target))
        assert len(tests) == 17 + checkout * side
        base = ordinary + tests
        missing = gaps(base)
        assert missing == set("DDL DL$ DLD DLL DLU DL_ DU$ DU_ LDL LU_ UDL UL_".split())
        assert len(gaps(base + extra)) == 9 and not gaps(base + extra + pair)
        assert [len(gaps(base + [p])) for p in pair] == [6, 6]
        assert [len(gaps(base + extra + [p])) for p in pair] == [4, 5]
        for rows, plan in ((base, pair), (base + extra, single)):
            unseen = gaps(rows)
            assert not gaps(rows + plan)
            assert sum(c.endswith("$") for c in unseen) == len(plan)
            assert sum(map(cost, unseen)) == sum(len(x) for x, _ in plan)
        stages = initial + [len(missing), len(gaps(base + extra)), len(gaps(base + pair))]
        print(f"U01 target {side} checkout {checkout}  pytest {len(tests)}  "
              f"survivors {[2**n for n in stages]}  min chars {sum(map(cost, missing))}")


def intervals(rows):
    """Intersect integer intervals, retaining R <= W throughout. No width cap."""
    fits = {}
    for first, drop, rule in product((0, 1), (0, 1), ("never", "dot", "single", "any")):
        wlo = rlo = 0
        whi = rhi = inf
        for x, y in rows:
            words = (x.split("\n\n", 1)[0] if first else x).split()
            if drop and words[:1] == ["\b"]:
                words.pop(0)
            prefixes = [""]
            for word in words:
                prefixes.append((prefixes[-1] + " " + word).lstrip())
                if ((rule == "any" and "." in word) or (rule == "dot" and word.endswith("."))
                        or (rule == "single" and re.search(r"(?<!\.)\.$", word))):
                    break
            n = len(prefixes[-1])
            if y == prefixes[-1]:
                if y != "...":  # A lone ellipsis is unchanged even if it is truncated.
                    wlo = max(wlo, n)
            elif y.endswith("...") and y[:-3] in prefixes[:-1]:
                k = prefixes.index(y[:-3])
                whi = min(whi, n - 1)
                rlo = max(rlo, len(prefixes[k]))
                rhi = min(rhi, len(prefixes[k + 1]) - 1)
            else:
                break
        else:
            if max(wlo, rlo) <= whi and rlo <= rhi:
                fits[first, drop, rule] = wlo, whi, rlo, rhi
    return fits


def short_help(side, target, ordinary, extra):
    first = intervals(ordinary[:13])
    initial = (45, 50, 39, 42) if side else (45, 50, 45, 46)
    r = 42 if side else 45
    both = [(side, side, s) for s in ("dot", "single")]
    assert first == dict.fromkeys(both, initial)
    count = sum(min(w, d) - c + 1 for a, b, c, d in first.values() for w in range(a, b + 1))
    assert count == (22, 48)[side]
    stop = (STOP, target(STOP))
    width = (WIDTH, target(WIDTH))
    assert stop in extra and stop[1] == "Loading..."
    assert len(WIDTH) == 46 and width[1] == "Show an overview of the selected data..."
    without_stop = ordinary + [p for p in extra if p != stop]
    assert intervals(ordinary) == intervals(without_stop) == dict.fromkeys(both, (45, 47, r, r))
    assert intervals(ordinary + [stop]) == intervals(ordinary + extra) == {both[0]: (45, 47, r, r)}
    assert intervals(ordinary + [width]) == dict.fromkeys(both, (45, 45, r, r))
    for evidence in (extra, [stop], [(".. x", target(".. x"))]):
        assert intervals(ordinary + evidence + [width]) == {both[0]: (45, 45, r, r)}
    print(f"U02 target {side}  first 13 {count}  first 37 6  first 43 3  final 1  R {r}")


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    cases = {c["id"]: c for c in read("upstream/cases.json")}
    # Only execute the four reviewed release snippets. Fail closed if any source changes.
    sources = [cases[uid]["files"] for uid in ("U01", "U02")]
    assert digest(sources) == "7023188f57a27900fe4b624a42b7fee9ebb37dfcc0bf8e741beb487d74fc1906"
    for uid, verify in (("U01", aliases), ("U02", short_help)):
        for side, source in enumerate(cases[uid]["files"]):
            namespace = {}
            exec(source, namespace)
            target = namespace[cases[uid]["entry"]]
            verify(side, target, *samples(cases[uid], side, target))


if __name__ == "__main__":
    main()
