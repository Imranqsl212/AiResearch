"""How many local rules still fit the historical release checks? No empirical replies."""
from collections import deque
from functools import cache
from itertools import product
import json
from pathlib import Path

from ..exposure.archive import fingerprint
from ..extra_checks.study import extra
from ..record import ROOT, check
from ..transfer.checks import checks

HERE = Path(__file__).resolve().parent
ALIAS, HELP = "U01", "U02"
TABLE = {"".join(t) for t in product("ULD", "ULD", "ULD_$")}
PROBES = {
    ALIAS: ("Aa_A7aA_7A_7B", "8bc9i4n_53g"),
    HELP: ("Show an overview of the selected data sources.",),
}
LOADING = "Loading... Please wait."


def shape(x):
    check(x.isascii() and all(c.isalnum() or c == "_" for c in x), "unsupported alias")
    return "".join("U" if c.isupper() else "L" if c.islower()
                   else "D" if c.isdigit() else "_" for c in x) + "$"


def features(x):
    s = shape(x)
    return {s[i:i+3] for i in range(len(x)-1)} & TABLE


def separators(side):
    return {t for t in TABLE if
            (t[0] in "LD" and t[1] == "U") or
            (t[0] in ("L" if side else "LU") and t[1] == "D") or
            (side and t == "UUL")}


def translate(x, rules):
    s = shape(x)
    return "".join(("_" if j and s[j-1:j+2] in rules else "") + c.lower()
                   for j, c in enumerate(x))


def source_calls(side):
    """Recover U01 arguments from readable pytest IDs and bind to the static AST audit."""
    pytest = json.loads((ROOT/"exposure/public_facts.json").read_bytes())
    refs = json.loads((ROOT/"trees/references.json").read_bytes())
    result = []
    for revision in ("U01-0", "U01-1"):
        nodes = refs[revision][side]["tests"]
        calls = pytest[revision]["called"]
        for i, name in enumerate(sorted(nodes)):
            if not nodes[name]["called"]:
                continue
            kind, facts = calls[str(i)]
            raw, expected = name.split("::test_camel2snake[")[1][:-1].split("-")
            fact, = facts
            check(kind == "direct" and fingerprint([[raw], {}]) == fact["call"] and
                  fingerprint(expected) == fact["value"], "unexpected Pydantic parameter")
            required = nodes[name]["result"] == "passed"
            check(required == (translate(raw, separators(side)) == expected), "upstream call changed")
            if required:
                result.append(raw)
    return result


def shortest(gaps):
    """Minimize total characters among plans using the fewest test cases."""
    check(set(gaps) <= TABLE, "unknown local feature")
    if not gaps:
        return []
    code = {s:1 << i for i, s in enumerate(sorted(gaps))}
    required = sum(code.values())
    # Each missing terminal context needs a distinct end marker. If no
    # end is required, all the internal windows can be joined in one string.
    needs_end = any(t.endswith("$") for t in gaps)
    queue = deque([("", "", 0)])
    seen = set()
    while queue:
        path, tail, bits = queue.popleft()
        if bits == required and (not needs_end or not tail):
            return path.rstrip("$").split("$")
        if (tail, bits) in seen:
            continue
        seen.add((tail, bits))
        for c in "ULD_$":
            add = code.get(tail+c, 0)
            if c == "$" and (not add or add & bits):
                continue
            queue.append((path+c, "" if c == "$" else (tail+c)[-2:], bits | add))
    raise ValueError("no cover")


def body(x, first, drop, period):
    text = x.partition("\n\n")[0] if first else x
    words = text.split()
    if drop and words[:1] == ["\b"]:
        words = words[1:]
    for i, w in enumerate(words):
        if ((period == 1 and w.endswith(".")) or
                (period == 2 and w.endswith(".") and not w.endswith("..")) or
                (period == 3 and "." in w)):
            return " ".join(words[:i+1])
    return " ".join(words)


def display(sentence, width, retained):
    if len(sentence) <= width:
        return sentence
    boundary = sentence.rfind(" ", 0, retained+1)
    return (sentence[:boundary] if boundary >= 0 else "") + "..."


def explanation(x, config):
    return display(body(x, *config[:3]), *config[3:])


def standard(side):
    return (side, side, 1, 45, (45, 42)[side])


def compatible(examples):
    """All (first,drop,period,width,retained) for the supplied labeled calls."""
    for flags in product((0,1), (0,1), range(4)):
        tasks = [(body(x, *flags), label) for x, label in examples]
        # If keeping this sentence as is would be wrong, width must be smaller.
        limits = [len(t) for t, goal in tasks if t != goal]
        check(limits, "these observations permit arbitrarily high cutoffs")
        for width in range(min(limits)):
            for retained in range(width+1):
                if all(display(t, width, retained) == goal for t, goal in tasks):
                    yield (*flags, width, retained)


def samples(uid, side):
    ordinary = checks(uid)
    additional = [(name, call, outputs) for name, call, outputs, _ in extra()[uid]]
    old = []
    for _, ([x], kw), answers in ordinary+additional:
        check(kw in ({}, {"max_length":45}) and isinstance(x, str), "unexpected input")
        predicted = reference(uid, x, side)
        check(answers[side] == predicted and x not in PROBES[uid], "old fixture or probe changed")
        old.append((x, predicted))
    return old[:len(ordinary)], old[len(ordinary):]


def reference(uid, x, side):
    check(uid in PROBES and side in (0,1), "unknown query")
    if uid == ALIAS:
        return translate(x, separators(side))
    return explanation(x, standard(side))


def missing(inputs):
    return TABLE.difference(*(features(s) for s in inputs))


@cache
def audit():
    a = []
    for side in range(2):
        ordinary, new = samples(ALIAS, side)
        base = [x for x, _ in ordinary]
        plus = [x for x, _ in new]
        called = source_calls(side)
        conditions = {
            "shown": base[:1],
            "first13": base[:13],
            "standalone": base,
            "required": base+called,
            "augmented": base+called+plus,
            "completed": base+called+list(PROBES[ALIAS]),
        }
        gaps = {name:sorted(missing(xs)) for name,xs in conditions.items()}
        check(not gaps["completed"],"incomplete alias probes")
        a.append(dict(gaps=gaps, rules={name:1 << len(g) for name,g in gaps.items()},
                      required_calls=len(called)))
    check(a[0]["gaps"] == a[1]["gaps"], "different target covers")
    short = shortest(a[0]["gaps"]["required"])
    check(short == [shape(s)[:-1] for s in PROBES[ALIAS]], "unexpected cover witness")
    h = []
    for side in range(2):
        ordinary, new = samples(HELP, side)
        witness, = PROBES[HELP]
        probe = (witness, reference(HELP,witness,side))
        check((LOADING, "Loading...") in new, "missing stop example")
        candidates = list(compatible(ordinary[:13]))
        def fits(xs):
            return [c for c in candidates if all(explanation(x,c) == t for x,t in xs)]
        baseline = fits(ordinary)
        augmented = fits(ordinary+new)
        complete = fits(ordinary+[(LOADING, "Loading..."), probe])
        expect = [(*standard(side)[:2], stop, w, standard(side)[-1])
                  for stop in (1,2) for w in range(45,48)]
        check(baseline == expect and augmented == expect[:3] and complete == [standard(side)],
              "unexpected truncation alternatives")
        h.append(dict(first13=len(candidates), standalone=baseline, augmented=augmented,
                      with_length_only=fits(ordinary+[probe]), completed=complete))
    probes = {u:[dict(input=x, outputs=[reference(u,x,y) for y in (0,1)]) for x in xs]
              for u,xs in PROBES.items()}
    return dict(alias=a, help=h, probes=probes)
