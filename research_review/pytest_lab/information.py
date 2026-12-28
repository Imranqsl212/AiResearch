"""SYNTHETIC DATA. Exact bounds for hindsight rules on the *same* set of files.

Only the saved toy experiment and invented fixtures are supported. No network,
model, external data input, acquisition or task execution. See INFORMATION.md.
"""
from collections import defaultdict
from dataclasses import dataclass
from itertools import product
from fractions import Fraction
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import joined as j
sys.path.pop(0)

need = j.need
TAG = "SYNTHETIC DATA"
W, S = "withheld", "shown"
ARMS = (W, S)
LAYOUTS = ("00", "01", "10", "11")
INVALID = "invalid"


@dataclass(frozen=True)
class Toy:
    code: str
    sources: tuple     # previous, merged after the display transform
    issue: str         # body only, title is the mandatory synthetic marker
    verdicts: tuple    # previous, merged. Losses in {0, 1, None}


@dataclass(frozen=True)
class Row:
    uid: str
    body: bytes
    reply: str | None  # decoded A or B, verified invalid, or unknown


@dataclass(frozen=True)
class Completed:
    code: str
    verdicts: tuple
    fill: tuple        # one optimal fill per arm for missing positions, by file or invalid


@dataclass(frozen=True)
class Panel:
    tasks: dict
    rows: dict
    families: dict     # withheld request set -> shown request set -> codes
    choices: dict      # physical choices, never letters, in layout order
    counts: dict


def request(task, arm, bits, envelope):
    """Assemble the complete expected bytes independently of protocol.displays."""
    need(arm in ARMS and bits in LAYOUTS, "condition")
    issue = dict(title=TAG, body=task.issue) if arm == S else None
    a = int(bits[0])
    pair = [dict(label="A", source=task.sources[a]), dict(label="B", source=task.sources[1-a])]
    if bits[1] == "1":
        pair.reverse()
    data = json.dumps(dict(issue=issue, candidates=pair), ensure_ascii=False, separators=(",", ":"))
    msg = dict(role="user", content=j.protocol.PROMPT + data)
    return j.frame.wire(dict(envelope, messages=[msg]))


def envelope():
    req = j.responses.configuration()["request"]
    need((req.pop("user_messages"), req.pop("additional_messages")) == (1, 0), "toy template")
    return req


def prepare(tasks, rows, *, domain):
    """Check the complete toy design, including the order of interrupted requests."""
    need(domain == TAG, "synthetic only")
    tasks, rows = tuple(tasks), tuple(rows)
    need(all(type(t) is Toy for t in tasks) and all(type(r) is Row for r in rows), "toy types")
    order = j.protocol.order([t.code for t in tasks])
    need(order == [r.uid for r in rows], "incomplete or displaced schedule")
    by_code = {t.code: t for t in tasks}
    for t in tasks:
        need(type(t.sources) is tuple and len(t.sources) == 2 and
             all(type(s) is str and s.strip() for s in t.sources) and
             t.sources[0] != t.sources[1] and type(t.issue) is str, "source pair")
        need(type(t.verdicts) is tuple and len(t.verdicts) == 2 and
             all(v is None or type(v) is int and v in (0, 1) for v in t.verdicts), "file losses")
    by_uid = {row.uid: row for row in rows}
    env = envelope()
    stopped = False
    seen = {W: defaultdict(set), S: defaultdict(set)}
    for row in rows:
        code, arm, bits = row.uid.split(".")
        need(type(row.body) is bytes and row.body == request(by_code[code], arm, bits, env),
             "request mismatch")
        need(row.reply is None or (not stopped and type(row.reply) is str and
                                    row.reply in ("A", "B", INVALID)), "unknown or late reply")
        stopped = row.reply is None
        answers = seen[arm][row.body]
        if not stopped:
            answers.add(row.reply)
    families, parents = {}, {}
    body_groups = {W: {}, S: {}}
    choices = {}
    for t in tasks:
        key = {}
        for arm in ARMS:
            slots = [by_uid[f"{t.code}.{arm}.{bits}"] for bits in LAYOUTS]
            orbit = frozenset(r.body for r in slots)
            need(len(orbit) == 4, "four distinct presentations required")
            for body in orbit:
                need(body_groups[arm].setdefault(body, orbit) == orbit, "partial overlap")
            key[arm] = orbit
            choices[t.code, arm] = tuple(
                (int(bits[0]) ^ int(row.reply == "B")) if row.reply in ("A", "B") else row.reply
                for row, bits in zip(slots, LAYOUTS, strict=True))
        need(parents.setdefault(key[S], key[W]) == key[W], "non-nested presentation")
        families.setdefault(key[W], {}).setdefault(key[S], []).append(t.code)
    counts = {}
    for arm in ARMS:
        values = [x for t in tasks for x in choices[t.code, arm]]
        counts[arm] = dict(distinct_bodies=len(seen[arm]),
                           conflicting_bodies=sum(len(v) > 1 for v in seen[arm].values()),
                           invalid=values.count(INVALID), missing=values.count(None))
    return Panel(by_code, by_uid, families, choices, counts)


# Linear functionals on (recorded W, recorded S, minimum W, minimum S,
# task-specific minimum). Unit = failures among 4n positions in one arm.
METRICS = {
    "identity": (0, 0, 0, 0, 1),
    "min_W": (0, 0, 1, 0, 0),
    "min_S": (0, 0, 0, 1, 0),
    "reduction_in_minimum": (0, 0, 1, -1, 0),
    "recorded_W": (1, 0, 0, 0, 0),
    "recorded_S": (0, 1, 0, 0, 0),
    "recorded_contrast": (1, -1, 0, 0, 0),
    "difference_W": (1, 0, -1, 0, 0),
    "difference_S": (0, 1, 0, -1, 0),
    "residual_contrast": (1, -1, -1, 1, 0)
}


def keep(table, margin, candidate):
    # Only the total oriented margin affects later penalties for this group.
    if margin not in table or candidate[0] < table[margin][0]:
        table[margin] = candidate


def combine(left, right):
    joined = {}
    for (i, (a, u)), (k, (b, v)) in product(left.items(), right.items()):
        keep(joined, i+k, (a+b, u+v))
    return joined


def leaf(panel, code, coef):
    w, s, h, v, ideal = coef
    task = panel.tasks[code]
    # Orient votes toward the same source even if chronological order reverses.
    first = int(task.sources[0] > task.sources[1])
    options = {}
    for losses in product(*[(0, 1) if x is None else (x,) for x in task.verdicts]):
        margin = losses[1-first] - losses[first]
        # Group minimum over all four layouts = 2(sum of both losses - |net margin|).
        total = 2*(h+v)*sum(losses) + 4*ideal*min(losses)
        fills = []
        for arm, weight in zip(ARMS, (w, s), strict=True):
            # Each unresolved reply may pick either file or be invalid.
            fill = INVALID if weight < 0 else losses.index(min(losses))
            fills.append(fill)
            for x in panel.choices[code, arm]:
                choice = fill if x is None else x
                total += weight * (1 if choice == INVALID else losses[choice])
        keep(options, margin, (total, (Completed(code, losses, tuple(fills)),)))
    return options


def optimize(panel, weights, direction):
    """Minimize (+1) or maximize (-1) with one completion per file in the panel."""
    coef = tuple(direction*x for x in weights)
    result, witness = 0, ()
    for children in panel.families.values():
        by_parent = {0: (0, ())}
        for codes in children.values():
            by_child = {0: (0, ())}
            for code in codes:
                by_child = combine(by_child, leaf(panel, code, coef))
            closed = {d: (cost-2*coef[3]*abs(d), assignment)
                      for d, (cost, assignment) in by_child.items()}
            by_parent = combine(by_parent, closed)
        value, path = min(((cost-2*coef[2]*abs(d), assignment)
                           for d, (cost, assignment) in by_parent.items()), key=lambda pair: pair[0])
        result += value
        witness += path
    return direction*result, witness


def direct(panel, witness):
    """Verify a completed witness by the literal A/B failure totals per byte string.

    No lexicographic orientation, group recurrence or recorded physical mapping
    is used here. Recover each physical option by reading the displayed source.
    """
    complete = {t.code: t for t in witness}
    need(len(witness) == len(complete) and complete.keys() == panel.tasks.keys(), "witness tasks")
    for code, item in complete.items():
        need(len(item.verdicts) == 2 and len(item.fill) == 2 and
             all(type(b) is int and b in (0, 1) and a in (None, b)
                 for a, b in zip(panel.tasks[code].verdicts, item.verdicts, strict=True))
             and all(x == INVALID or type(x) is int and x in (0, 1) for x in item.fill),
             "inconsistent witness")
    total = {W: 0, S: 0}
    by_body = {a: defaultdict(lambda: dict(A=0, B=0)) for a in ARMS}
    for row in panel.rows.values():
        code, arm, _ = row.uid.split(".")
        prompt = json.loads(row.body)["messages"][0]["content"]
        candidates = json.loads(prompt.removeprefix(j.protocol.PROMPT))["candidates"]
        index = {x["label"]: panel.tasks[code].sources.index(x["source"]) for x in candidates}
        result = complete[code]
        for letter, pos in index.items():
            by_body[arm][row.body][letter] += result.verdicts[pos]
        choice = result.fill[ARMS.index(arm)] if row.reply is None else index.get(row.reply, INVALID)
        total[arm] += 1 if choice == INVALID else result.verdicts[choice]
    w, s = [sum(min(count.values()) for count in by_body[a].values()) for a in ARMS]
    best = 4*sum(min(t.verdicts) for t in witness)
    need(0 <= best <= s <= w <= 4*len(witness) and 0 <= w-s <= 4*(len(witness)//2),
         "nested minima")
    return total[W], total[S], w, s, best


def by_endpoints(tasks):
    """A separate sign-count calculation of the reduction in minimum loss.

    The byte validator already fixed the single template and the title. Given
    those checks, sorted sources and issue body identify the two partitions.
    This route needs neither the model replies nor a margin-indexed recurrence.
    """
    families = {}
    for t in tasks:
        key = tuple(sorted(t.sources))
        group = families.setdefault(key, {}).setdefault(t.issue, [0, 0])
        a, b = [t.verdicts[t.sources.index(src)] for src in key]
        group[0] += (0 if b is None else b) - (1 if a is None else a)
        group[1] += (1 if b is None else b) - (0 if a is None else a)
    lower = upper = 0
    for grouped in families.values():
        intervals = list(grouped.values())
        lower += min(sum(max(lo, 0) for lo, _ in intervals),
                     sum(max(-hi, 0) for _, hi in intervals))
        # For a positive margin choose the right endpoint. For a negative
        # margin choose the left. Holding either sign, magnitude only helps.
        possible = {0: 0}
        for interval in intervals:
            next_negative = {}
            for p, q in possible.items():
                for endpoint in interval:
                    pos, neg = p + max(endpoint, 0), q + max(-endpoint, 0)
                    next_negative[pos] = max(neg, next_negative.get(pos, -1))
            possible = next_negative
        upper += max(min(p, q) for p, q in possible.items())
    return [4*lower, 4*upper]


def report(panel, *, certificates=False):
    n = len(panel.tasks)
    result = dict(domain=TAG, repositories=n, positions_per_arm=4*n,
                  withheld_sets=len(panel.families),
                  shown_sets=sum(map(len, panel.families.values())),
                  split_sets=sum(len(g) > 1 for g in panel.families.values()),
                  unknown_files=sum(t.verdicts.count(None) for t in panel.tasks.values()),
                  bodies=panel.counts, bounds=None)
    if not n:
        return result
    result["bounds"] = {}
    scores = {}
    for name, weights in METRICS.items():
        counts = []
        paths = []
        for sense in (1, -1):
            value, witness = optimize(panel, weights, sense)
            if witness not in scores:
                scores[witness] = direct(panel, witness)
            check = sum(a*b for a, b in zip(scores[witness], weights, strict=True))
            need(value == check, "witness failed independent byte scoring")
            counts.append(value)
            if certificates:
                paths.append({r.code: dict(verdicts=r.verdicts, fill=r.fill) for r in witness})
        need(counts[0] <= counts[1], "inverted bounds")
        entry = dict(counts=counts, fractions=[str(Fraction(v, 4*n)) for v in counts])
        if certificates:
            entry["witnesses"] = paths
        result["bounds"][name] = entry
    need(result["bounds"]["reduction_in_minimum"]["counts"] == by_endpoints(panel.tasks.values()),
         "independent sign totals")
    return result


def meter(plan, pattern, *, punctuation=False):
    """Join only the pinned synthetic study. A letter is never transplanted to a changed prompt."""
    need(plan.root() == j.ROOT, "fixture identity")
    _, outcomes = j.execution_rows(plan, j.receipts())
    tasks = []
    for code, name in plan.names.items():
        old = j.cases.CASES[name].files()
        pair = j.oracles.view(j.cases.PATH, old["previous"], old["merged"])
        suffix = "!" if name == "duplicate" and punctuation else "."
        tasks.append(Toy(code, tuple(pair), "An invented instrument"+suffix, outcomes[code]))
    if punctuation:
        need(pattern is None, "no replay of a changed request")
        rows = [Row(s.uid, s.body, None) for s in j.punctuated_slots(plan)]
    else:
        _, _, replies = j.answers(plan, pattern)
        rows = []
        for slot, reply in zip(plan.slots, replies, strict=True):
            need(reply["uid"] == slot.uid and reply["request"] == j.sha(slot.body)
                 and reply["state"] == "completed", "response binding")
            rows.append(Row(slot.uid, slot.body, json.loads(reply["content"])))
    return prepare(tasks, rows, domain=TAG)


def example(verdicts, issues, *, reverse=(), answers=None):
    """Construct one candidate pair across invented histories for stress checks."""
    tasks = []
    files = ("def step(x):\n    return x", "def step(x):\n    return x + 1")
    for i, (losses, text) in enumerate(zip(verdicts, issues, strict=True)):
        tasks.append(Toy(f"{i+1:032x}", files[::-1] if i in reverse else files, text, losses))
    schedule = j.protocol.order([t.code for t in tasks])
    env = envelope()
    rows = []
    for uid in schedule:
        code, arm, bits = uid.split(".")
        task = tasks[int(code, 16)-1]
        body = request(task, arm, bits, env)
        rows.append(Row(uid, body, answers.get(uid) if answers is not None else None))
    return tuple(tasks), tuple(rows)


def audit(*, certificates=False):
    plan = j.prepare()
    result = {}
    for name in j.PATTERNS:
        result[name] = report(meter(plan, name), certificates=certificates)
    # No decision was made on the altered text. Restrict this output to the two
    # known minima and their difference, so it cannot imply a response transfer.
    control = report(meter(plan, None, punctuation=True), certificates=certificates)
    control["bounds"] = {k: v for k, v in control["bounds"].items() if k in
                         ("identity", "min_W", "min_S", "reduction_in_minimum")}
    result["punctuation_no_answers"] = control
    # The other shown group is distinct but all uncertainty is common to both arms.
    pair = example([(None, None), (0, 0)], ["red", "blue"])
    result["common_uncertainty"] = report(prepare(*pair, domain=TAG), certificates=certificates)
    return dict(domain=TAG, plan=plan.root(), examples=result)


if __name__ == "__main__":
    need(sys.argv[1:] in ([], ["--certificates"]), "optional --certificates only")
    print(json.dumps(audit(certificates=len(sys.argv) == 2), sort_keys=True, indent=2))
