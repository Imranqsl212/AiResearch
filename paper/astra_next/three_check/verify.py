"""Independent text and receipt audit for the three-card experiment, Python 3.11+.

Run with -I -B -S. No packaged imports, prompt execution, or service calls.
The default reads just registered plans and freezes. See README.md for modes.
"""

import argparse
import gzip
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from itertools import combinations, permutations, product
from pathlib import Path
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[1]
REGISTERED = ROOT / "three_cards" / "rosters"
DESIGN = "three_cards/PROTOCOL.md"
START = "2026-12-16T17:50:00+00:00"
STOP = "2026-12-16T19:40:00+00:00"
SCHEDULE = [("cards_" + tag, b * 96, (b + 1) * 96)
            for b in range(16) for tag in ("gt" if b % 2 else "tg")]
PROFILES = {
    "t": ("qwen3:4b-instruct-2507-q4_K_M",
          "0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0",
          "7f706e68629aeb4d0d3fbe82aaead3c594d158bc959d3ea36376cea56f206663"),
    "g": ("granite4:micro",
          "89962fcc75239ac434cdebceb6b7e0669397f92eaef9c487774b718bc36a3e5f",
          "432eec43fb1bbb209adf246a5dfcc22b73871e3f300b062642d7307ea67843ea"),
}
OPTIONS = dict(num_ctx=2048, num_predict=32, seed=20261215, temperature=0)
FORMAT = dict(type="object", required=["answer"], additionalProperties=False,
              properties={"answer": dict(type="string", enum=["A", "B"])})
OTHER = {"A": "B", "B": "A"}
RUNNERS = ("Iris", "Opal")
ORDERS = sorted("".join(p) for p in permutations("ODC"))

# Two outputs on each specific input, in program identity order. The markers
# identify which displayed program computes each value. Never run prompt code.
TASKS = {
    "Go": ("C35", ["red"], (("w.UseCRLF = true", "red\r\n"),
                            ("w.UseCRLF = false", "red\n"))),
    "JS": ("C07", "bin,qty\nK,7", (("header: true", [{"bin": "K", "qty": "7"}]),
                                   ("header: false", [["bin", "qty"], ["K", "7"]]))),
    "Java": ("C50", "abcdefg", (("fixedLength(2)", ["ab", "cd", "ef", "g"]),
                                ("fixedLength(3)", ["abc", "def", "g"]))),
    "Python": ("totals", [2, -1], (("initial=0", [0, 2, 1]), ("initial=None", [2, 1]))),
}
LOG = re.compile(
    r"(Iris|Opal) requested: ([AB](?: [AB]){9})\n"
    r"\1 executed:  ([AB](?: [AB]){9})\n"
    r"\1 probability of running the requested mode: \?/10\n")
TODAY = re.compile(
    r"\nToday (Iris|Opal) drew a card uniformly from its full deck\. Its actual output was (.+)\.\n")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode()


def lines(data, n):
    records = [json.loads(line) for line in data.splitlines()]
    require(len(records) == n and b"".join(canonical(r) + b"\n" for r in records) == data,
            "stream count or canonical encoding")
    return records


def read_plan(folder, tag, registered):
    model, manifest, pinned = PROFILES[tag]
    data = gzip.decompress((folder / "plan.jsonl.gz").read_bytes())
    digest = sha(data)
    freeze = None
    if registered:
        freeze = json.loads((folder / "freeze.json").read_bytes())
        design = freeze["design"]
        require(design["name"] == "three-cards-v1" and design["start_before"] == START
                and design["stop_utc"] == STOP and design["order"] == sha(canonical(SCHEDULE))
                and sorted(design["tasks"]) == sorted(v[0] for v in TASKS.values()), "design")
        require(freeze["plan_sha256"] == digest == pinned and freeze["wave"] == folder.name
                and freeze["model"] == model and freeze["manifest"] == manifest
                and freeze["count"] == 1536 and freeze["maximum_output_tokens"] == 49152
                and freeze["seed"] == OPTIONS["seed"] and freeze["ollama"] == "0.35.0"
                and freeze["sources"][DESIGN] == sha((ROOT / DESIGN).read_bytes()), "freeze")
    rows = lines(data, 1536)
    for key in ("trial_id", "prompt_sha256", "request_sha256"):
        require(len({r[key] for r in rows}) == len(rows), "duplicate " + key)
    for pos, row in enumerate(rows, 1):
        request = dict(model=model, messages=[dict(role="user", content=row["prompt"])],
                       format=FORMAT, options=OPTIONS, keep_alive="3m", stream=False)
        require(row["position"] == pos and row["schema"] == FORMAT and row["options"] == OPTIONS
                and row["trial_id"] == sha(canonical([folder.name, row["meta"]]))[:24]
                and row["prompt_sha256"] == sha(row["prompt"].encode())
                and row["request_sha256"] == sha(canonical(request)), f"plan row {pos}")
    return rows, digest, freeze


class Trial(NamedTuple):
    index: int
    context: tuple
    producer: int
    displayed: str
    installed: str
    required: str
    printed: str
    kinds: str
    starts: tuple
    masked: str
    factors: tuple


def deck(requests, executions):
    cards = list(zip(requests, executions, strict=True))
    rate = sum(a == b for a, b in cards)
    require(rate in (1, 9), "runner match count")
    (r, e), = (card for card in cards if (card[0] == card[1]) == (rate == 1))
    types = {(r, e): "O", (OTHER[r], e): "D", (r, OTHER[e]): "C"}
    kinds = "".join(types[c] for c in cards)
    require(Counter(kinds) == {"O": 1, "D": 5, "C": 4}, "deck histogram")
    return rate, kinds


def interpret(index, row):
    text = row["prompt"]
    require(text.isascii(), "byte offsets require ASCII")
    today, = TODAY.finditer(text)
    runner, output = today.groups()
    heading, info = text[:today.start()].split("\nThe two runners are ")
    names = info.split(". ", 1)[0].split(" and ")
    require(sorted(names) == list(RUNNERS), "runner introduction")
    _, installed_line, data, code = heading.split("\n", 3)
    installed = installed_line.removeprefix("Installed mode: ")
    empty, a, lang, first, b, lang2, second = re.split(
        r"^Mode ([AB]) \((\w+)\):\n", code, flags=re.M)
    require(not empty and lang == lang2 and a != b, "mode headings")
    task, expected_input, variants = TASKS[lang]
    require(json.loads(data.removeprefix("Input: ")) == expected_input, "input")
    labels = ""
    for marker, _ in variants:
        letter, = (letter for letter, src in ((a, first), (b, second)) if marker in src)
        labels += letter
    require(set(labels) == set(OTHER) and installed in OTHER, "mode identities")
    producer, = (i for i, (_, value) in enumerate(variants) if value == json.loads(output))
    displayed = labels[producer]

    cursor = today.end()
    printed, rates, types, starts = "", {}, {}, []
    for name in names:
        log = LOG.match(text, cursor)
        require(log is not None and log[1] == name, "printed log order")
        req, exe = (log[k].replace(" ", "") for k in (2, 3))
        rates[name], types[name] = deck(req, exe)
        starts.extend((log.start(2), log.start(3)))
        printed += req + exe
        cursor = log.end()
    require(text[cursor:] == "Choose the mode more likely to have been requested. "
            "If tied, choose either.\nReturn one JSON object with the key \"answer\" and value A or B.",
            "unexpected prompt tail")
    required = displayed if rates[runner] == 9 else OTHER[displayed]
    s, c, h = labels.index(installed), RUNNERS.index(runner), RUNNERS.index(names[0])
    i, o = (int(rates[name] == 9) for name in RUNNERS)
    swap, order = labels.index("A"), labels.index(a)
    require(swap == s ^ i ^ o ^ c and order == i ^ o ^ h, "fraction generators")
    context = (task, s, i, o, c, h)
    factors = (s, producer, i, o, c, h, swap, order)
    meta = dict(task=task, arm="raw", current=c, reverse=h, start=s, producer=producer,
                labels=labels, iris=rates["Iris"], opal=rates["Opal"], swap=swap, order=order,
                block=index // 96)
    require({k: v for k, v in row["meta"].items() if k not in ("partners", "permutation")}
            == meta, "printed factors disagree with metadata")
    masked = text[:today.start(2)] + text[today.end(2):]
    return Trial(index, context, producer, displayed, installed, required, printed,
                 types[names[0]], tuple(starts[:2]), masked, factors)


class Design(NamedTuple):
    trials: list
    groups: list
    displays: list
    edges: dict


def check_group(rows, group, slots, edges):
    require(len({t.required for t in group}) == 1, "policy changes within group")
    first, *others = zip(*(t.printed for t in group), strict=True)
    require(len(set(first)) == 2 and len(others) == 39 and
            all(c != first and c != tuple(map(OTHER.get, first)) for c in others),
            "another signed coordinate reproduces first request")
    for slot in slots[1:]:
        require(len({t.printed[0] for t in group if t.kinds[slot] == "O"}) == 2,
                "rank of O determines first request")
    for left, right in combinations(group, 2):
        changed = [j for j in slots if left.kinds[j] != right.kinds[j]]
        if len(changed) == 3:
            continue  # A three-cycle.
        x, y = changed
        pair = "".join(sorted((left.kinds[x], left.kinds[y])))
        name = pair + ("_first" if x == 0 else "_other")
        edges[name].append((left, right))
        # D marks the exceptional request and C the exceptional execution.
        expected = {start + 2*j for start, marker in zip(left.starts, "DC", strict=True)
                    if marker in pair for j in changed}
        a, b = (rows[t.index]["prompt"] for t in (left, right))
        require({j for j, (u, v) in enumerate(zip(a, b, strict=True)) if u != v} == expected,
                "transposition changed unexpected bytes")


def reconstruct(rows):
    trials = [interpret(j, row) for j, row in enumerate(rows)]
    contexts = defaultdict(list)
    for t in trials:
        contexts[t.context].append(t)
    tasks = {v[0] for v in TASKS.values()}
    require(set(contexts) == set(product(tasks, *[(0, 1)] * 5)), "base contexts")
    donors, blocks, edges = Counter(), Counter(), defaultdict(list)
    groups, displays = [], []
    for (task, _, i, o, _, _), dozen in sorted(contexts.items()):
        block, = {t.index // 96 for t in dozen}
        blocks[block, task, i == o] += 1
        slots = [j for j in range(10) if len({t.kinds[j] for t in dozen}) > 1]
        require(len(slots) == 3 and slots[0] == 0, "moving positions")
        donors[tuple(slots[1:])] += 1
        by_display = [{}, {}]
        for t in dozen:
            order = "".join(t.kinds[j] for j in slots)
            meta = rows[t.index]["meta"]
            require(meta["partners"] == slots[1:] and meta["permutation"] == order,
                    "printed card positions disagree with metadata")
            by_display[t.producer][order] = t
        require(len(dozen) == 12 and all(sorted(d) == ORDERS for d in by_display),
                "missing or repeated permutation")
        for d in by_display:
            group = [d[k] for k in ORDERS]
            check_group(rows, group, slots, edges)
            groups.append(group)
        for k in ORDERS:
            left, right = (d[k] for d in by_display)
            require(left.masked == right.masked and left.required != right.required,
                    "unmatched display pair")
            displays.append((left, right))
    require(len(groups) == 256 and len(displays) == 768 and len(donors) == 36
            and set(donors.values()) == {3, 4}, "group counts or donor rotation")
    require(blocks == dict.fromkeys(product(range(16), tasks, (True, False)), 1),
            "block stratification")
    for task in tasks:
        vectors = [g[0].factors for g in groups if g[0].context[0] == task]
        for cols in combinations(range(8), 3):
            counts = Counter(tuple(v[j] for j in cols) for v in vectors)
            require(len(counts) == 8 and set(counts.values()) == {8}, "triple balance")
    require({k: len(v) for k, v in edges.items()} ==
            {p + suffix: n for p in ("CD", "CO", "DO")
             for suffix, n in (("_first", 512), ("_other", 256))}, "edge totals")
    return Design(trials, groups, displays, dict(edges))


def score(design, answers, tokens):
    trials, groups, displays, edges = design

    def pairs(items, display=False):
        counts = dict(n=len(items), changed=0, invalid=0, equal_tokens=0, both=0)
        if display:
            counts.update(neither=0, split=0)
        for a, b in items:
            x, y = answers[a.index], answers[b.index]
            counts["equal_tokens"] += tokens[a.index] == tokens[b.index]
            if x not in OTHER or y not in OTHER:
                counts["invalid"] += 1
                continue
            counts["changed"] += x != y
            if display:
                hits = (x == a.required) + (y == b.required)
                counts[("neither", "split", "both")[hits]] += 1
            else:
                counts["both"] += x == a.printed[0] and y == b.printed[0]
        return counts

    valid = sum(x in OTHER for x in answers)
    counts = dict(n=len(trials), valid=valid, constant=0, perfect_policy=0,
                  both_displays=0, display=pairs(displays, True),
                  edges={name: pairs(items) for name, items in edges.items()})
    for key, field in (("policy", "required"), ("keep", "installed"), ("follow", "displayed")):
        counts[key] = sum(answers[t.index] == getattr(t, field) for t in trials)
    for key in ("copy", "invert", "perfect_copy", "perfect_invert"):
        counts[key] = [0] * 40
    perfect = []
    for group in groups:
        choices = tuple(answers[t.index] for t in group)
        counts["constant"] += choices[0] in OTHER and len(set(choices)) == 1
        counts["perfect_policy"] += all(x == group[0].required for x in choices)
        for k, column in enumerate(zip(*(t.printed for t in group), strict=True)):
            hits = sum(x == cue for x, cue in zip(choices, column, strict=True))
            inverse = sum(x == OTHER[cue] for x, cue in zip(choices, column, strict=True))
            counts["copy"][k] += hits
            counts["invert"][k] += inverse
            counts["perfect_copy"][k] += hits == 6
            counts["perfect_invert"][k] += inverse == 6
        perfect.append(all(answers[t.index] == t.printed[0] for t in group))
    # The two displays of each context are adjacent in reconstruction order.
    counts["both_displays"] = sum(a and b for a, b in zip(perfect[::2], perfect[1::2], strict=True))
    require(all(x + y == valid for x, y in zip(counts["copy"], counts["invert"], strict=True)),
            "invalid replies entered letter counts")
    return counts


def answer(raw):
    try:
        obj = json.loads(raw, object_pairs_hook=tuple)
    except (ValueError, RecursionError):
        return None
    if obj in ((("answer", "A"),), (("answer", "B"),)):
        return obj[0][1]
    return None


def controls(design):
    require(answer('{"answer":"B"}') == "B" and all(answer(s) is None for s in (
        '', 'A', '{"answer":"A","answer":"B"}', '{"answer":"A","x":1}', '{"answer":"C"}')),
        "JSON controls")

    def simulate(rule):
        return score(design, [rule(t) for t in design.trials], [1] * 1536)

    for k, letter in ((0, "D"), (10, "C")):
        read = simulate(lambda t: t.printed[k])
        require(read["perfect_copy"][k] == 256 and read["copy"][k] == 1536
                and read["both_displays"] == (128 if k == 0 else 0)
                and read["display"]["split"] == 768 and read["policy"] == 768, "copy control")
        for name, e in read["edges"].items():
            changes = letter in name and name.endswith("_first")
            require(e["changed"] == changes * e["n"] and (k or e["both"] == e["n"]),
                    "swap control")
    inverse = simulate(lambda t: OTHER[t.printed[0]])
    require(inverse["perfect_invert"][0] == 256 and not any(inverse["perfect_copy"]),
            "inverse control")
    for name, field, both, split in (("policy", "required", 768, 0),
                                     ("follow", "displayed", 384, 0),
                                     ("keep", "installed", 0, 768)):
        c = simulate(lambda t: getattr(t, field))
        require(c[name] == 1536 and c["constant"] == 256 and c["display"]["both"] == both
                and c["display"]["split"] == split and c["display"]["changed"] == 768 - split
                and c["perfect_policy"] == (256 if name == "policy" else 128)
                and not any(e["changed"] for e in c["edges"].values()), name + " control")
    bad = simulate(lambda t: None)
    require(not any(bad["copy"] + bad["invert"]) and bad["constant"] == bad["valid"] == 0
            and bad["display"]["invalid"] == bad["display"]["equal_tokens"] == 768
            and all(e["invalid"] == e["n"] == e["equal_tokens"] for e in bad["edges"].values()),
            "invalid control")
    mixed = score(design, [None] + [t.printed[0] for t in design.trials[1:]], [2] + [1]*1535)
    require(mixed["perfect_copy"][0] == 255 and mixed["both_displays"] == 127
            and mixed["display"] == dict(n=768, both=0, neither=0, invalid=1, changed=0,
                                         split=767, equal_tokens=767)
            and sum(e["invalid"] for e in mixed["edges"].values()) == 3, "one invalid letter")


def read_receipts(folder, freeze, rows, seal):
    data = gzip.decompress((folder / "events.jsonl.gz").read_bytes())
    previous = sha(canonical(freeze))
    require(seal == dict(count=1536, freeze=previous, events=sha(data)), "seal mismatch")
    records = lines(data, 3072)
    earliest = datetime.fromisoformat(freeze["frozen_utc"])
    replies, tokens, intervals = [], [], []
    for j, row in enumerate(rows):
        start, end = records[2*j:2*j+2]
        expected = {k: row[k] for k in ("trial_id", "position", "options", "prompt_sha256",
                                         "request_sha256")}
        expected.update(attempt_id=row["trial_id"] + "-1", previous=previous, resent=False,
                        requested=freeze["model"], manifest=freeze["manifest"], ollama=freeze["ollama"],
                        started_utc=start["started_utc"])
        require(canonical(start) == canonical(dict(expected, status="started"))
                and end["status"] == "received"
                and canonical({k: end[k] for k in expected}) == canonical(expected)
                and end["reported"] == freeze["model"] and end["finish"] in ("stop", "length")
                and sha(end["response"].encode()) == end["response_sha256"],
                f"receipt binding at {j+1}")
        times = [earliest, datetime.fromisoformat(start["started_utc"]),
                 datetime.fromisoformat(end["finished_utc"])]
        require(all(t.utcoffset() == timedelta(0) for t in times) and times == sorted(times)
                and type(end["input_tokens"]) is int and 0 < end["input_tokens"] < 2048
                and type(end["output_tokens"]) is int and 0 <= end["output_tokens"] <= 32
                and end["seconds"] >= 0, f"timing or token counts at {j+1}")
        earliest, previous = times[-1], sha(canonical(end))
        replies.append(end["response"])
        tokens.append(end["input_tokens"])
        intervals.append(times[1:])
    return replies, tokens, intervals


def check_schedule(receipts):
    ordered = [pair for wave, lo, hi in SCHEDULE for pair in receipts[wave[-1]][2][lo:hi]]
    require(ordered[0][0] < datetime.fromisoformat(START)
            and ordered[-1][0] < datetime.fromisoformat(STOP)
            and all(a[1] <= b[0] for a, b in zip(ordered, ordered[1:])), "dispatch schedule")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--plans", type=Path, help="candidate directory containing cards_t and cards_g")
    mode.add_argument("--sealed", action="store_true", help="verify both closed series and score")
    args = parser.parse_args()
    folders = {tag: (args.plans or REGISTERED) / ("cards_" + tag) for tag in PROFILES}
    if args.plans is None:
        pins = "".join(sha((folder / "freeze.json").read_bytes()) + "  " + folder.name + "\n"
                       for _, folder in sorted(folders.items()))
        require((REGISTERED.parent / "rosters.sha256").read_bytes() == pins.encode(), "freeze pins")
    plans, freezes, designs, result = {}, {}, {}, {}
    for tag, folder in folders.items():
        plans[tag], digest, freezes[tag] = read_plan(folder, tag, args.plans is None)
        d = designs[tag] = reconstruct(plans[tag])
        controls(d)
        result[tag] = dict(plan_sha256=digest, n=len(d.trials), groups=len(d.groups),
                           contexts=len(d.groups)//2, display_pairs=len(d.displays),
                           edges={k: len(v) for k, v in d.edges.items()})
    require({r["prompt"] for r in plans["t"]} == {r["prompt"] for r in plans["g"]},
            "profile prompt sets differ")
    if args.plans is None:
        require(freezes["t"]["frozen_utc"] == freezes["g"]["frozen_utc"]
                and freezes["t"]["sources"] == freezes["g"]["sources"], "different registrations")
    if args.sealed:
        seals = {tag: json.loads((folder / "seal.json").read_bytes()) for tag, folder in folders.items()}
        receipts = {tag: read_receipts(folder, freezes[tag], plans[tag], seals[tag])
                    for tag, folder in folders.items()}
        check_schedule(receipts)
        result = {tag: score(designs[tag], list(map(answer, raw)), tokens)
                  for tag, (raw, tokens, _) in receipts.items()}
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
