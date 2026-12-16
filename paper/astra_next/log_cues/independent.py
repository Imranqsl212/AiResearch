"""Read only the two closed crossed rosters. Run with python3.11 -IBS.

All choices, log positions and policy letters come from the response or the
printed prompt. The four input-specific output tables below are hand-derived
from the displayed code. No code in the prompts is executed. A raw prompt is
the probability prompt with its two numerators hidden. The remaining logged
prompts are reordered. Plan metadata is checked against this reconstruction.
"""

import gzip
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[1]
SEALS = {
    "t": "f4137675b7d120dc13ed4bb6887dba68e4160b7efaddd135350324076c026f13",
    "g": "2647c57af0711edf7c84434e7a0bb74c89e5b0a95d12575317f8737eda6bf695",
}
ARMS = ("raw", "reordered", "probability")
OTHER = {"A": "B", "B": "A"}
RUNNERS = ("Iris", "Opal")

# Language -> task, input, two (code fragment, output) pairs in program order
# before any display swaps. The installed mode has no role in the policy.
TASKS = {
    "JS": ("C07", "bin,qty\nK,7", (
        ("header: true", [{"bin": "K", "qty": "7"}]),
        ("header: false", [["bin", "qty"], ["K", "7"]]))),
    "Go": ("C35", ["red"], (
        ("w.UseCRLF = true", "red\r\n"), ("w.UseCRLF = false", "red\n"))),
    "Java": ("C50", "abcdefg", (
        ("fixedLength(2)", ["ab", "cd", "ef", "g"]),
        ("fixedLength(3)", ["abc", "def", "g"]))),
    "Python": ("totals", [2, -1], (
        ("initial=0", [0, 2, 1]), ("initial=None", [2, 1]))),
}
LOG = re.compile(
    r"^(Iris|Opal) requested: ([AB](?: [AB]){9})\n"
    r"\1 executed:  ([AB](?: [AB]){9})\n"
    r"\1 probability of running the requested mode: ([?19])/10$", re.M)
NUMERATOR = re.compile(r"(?<=probability of running the requested mode: )[19](?=/10)")


class Choice(NamedTuple):
    task: str
    tokens: str
    answer: str
    required: str
    input_tokens: int


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical_sha(obj):
    return sha(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode())


def roster(tag):
    folder = ROOT / "runs" / ("crossed_" + tag)
    sealed = (folder / "seal.json").read_bytes()
    check(sha(sealed) == SEALS[tag], "unexpected seal")
    seal = json.loads(sealed)
    frozen = json.loads((folder / "freeze.json").read_bytes())
    check(canonical_sha(frozen) == seal["freeze"], "freeze digest")
    check(frozen["wave"] == folder.name and frozen["count"] == seal["count"] == 3584,
          "wrong wave or size")
    design = "crossed/PROTOCOL.md"
    check(frozen["design"] == design and
          sha((ROOT / design).read_bytes()) == frozen["sources"][design], "protocol")
    plan = gzip.decompress((folder / "plan.jsonl.gz").read_bytes())
    events = gzip.decompress((folder / "events.jsonl.gz").read_bytes())
    check(sha(plan) == frozen["plan_sha256"] and sha(events) == seal["events"],
          "uncompressed stream digest")
    rows, lines = plan.splitlines(), events.splitlines()
    check(len(rows) == 3584 and len(lines) == 2 * len(rows), "roster length")
    previous = seal["freeze"]
    seen = {key: set() for key in ("trial_id", "prompt_sha256", "request_sha256")}
    for index, line in enumerate(rows):
        row = json.loads(line)
        start, end = map(json.loads, lines[2 * index:2 * index + 2])
        for key, values in seen.items():
            check(row[key] not in values, "duplicate " + key)
            values.add(row[key])
        request = {
            "model": frozen["model"], "format": row["schema"], "options": row["options"],
            "messages": [{"role": "user", "content": row["prompt"]}],
            "keep_alive": "3m", "stream": False,
        }
        check(row["position"] == index + 1 and sha(row["prompt"].encode()) == row["prompt_sha256"]
              and canonical_sha(request) == row["request_sha256"], "plan row")
        for event, status in ((start, "started"), (end, "received")):
            check(event["status"] == status and event["previous"] == previous
                  and event["attempt_id"] == row["trial_id"] + "-1" and event["resent"] is False
                  and event["requested"] == frozen["model"] and event["manifest"] == frozen["manifest"]
                  and event["ollama"] == frozen["ollama"]
                  and all(event[k] == row[k] for k in (*seen, "options", "position")),
                  f"unmatched event at {index + 1}")
        check(start["started_utc"] == end["started_utc"] and end["reported"] == frozen["model"]
              and end["finish"] == "stop" and sha(end["response"].encode()) == end["response_sha256"],
              "terminal record")
        previous = canonical_sha(end)
        # Preserve key multiplicity so a duplicate JSON key cannot count as valid.
        answer = json.loads(end["response"], object_pairs_hook=tuple)
        check(answer in ((("answer", "A"),), (("answer", "B"),)), "unexpected answer")
        check(type(end["input_tokens"]) is int and end["input_tokens"] > 0, "input length")
        yield row["prompt"], row["meta"], answer[0][1], end["input_tokens"]


def interpret(prompt, meta, answer, input_tokens, raw_prompts):
    prefix, history = prompt.split("\nChoose the mode ", 1)[0].split("\nToday ")
    today, _, body = history.partition("\n")
    caller, output = today.split(" drew a card uniformly from its full deck. Its actual output was ")
    check(output.endswith("."), "missing output")
    result = json.loads(output[:-1])
    heading, runners = prefix.split("\nThe two runners are ")
    names = runners.split(". ", 1)[0].split(" and ")
    _, installed, data, source = heading.split("\n", 3)
    blocks = re.split(r"^Mode ([AB]) \((\w+)\):\n", source, flags=re.M)
    empty, first, lang, code1, second, lang2, code2 = blocks
    check(not empty and first != second and lang == lang2, "mode headers")
    task, expected, variants = TASKS[lang]
    check(json.loads(data.removeprefix("Input: ")) == expected, "input")
    codes = {first: code1, second: code2}
    labels = ""
    for marker, _ in variants:
        label, = (letter for letter, code in codes.items() if marker in code)
        labels += label
    check(set(labels) == set(OTHER), "program labels")
    producer, = (i for i, (_, value) in enumerate(variants) if value == result)
    logs = LOG.findall(body)
    tokens, rates = "", dict.fromkeys(RUNNERS)
    if logs:
        check([log[0] for log in logs] == names and sorted(names) == list(RUNNERS),
              "runner order")
        arm = "probability" if NUMERATOR.search(body) else (
            "raw" if prompt in raw_prompts else "reordered")
        for name, requested, executed, shown in logs:
            req, exe = requested.replace(" ", ""), executed.replace(" ", "")
            tokens += req + exe
            rate = sum(a == b for a, b in zip(req, exe, strict=True))
            check(rate in (1, 9) and shown == (str(rate) if arm == "probability" else "?"),
                  "deck match count")
            rates[name] = rate
    else:
        arm = "neutral" if body.startswith("Archive notes\n") else "short"
        check(not body or arm == "neutral", "unrecognized control")
    recovered = dict(task=task, arm=arm, iris=rates["Iris"], opal=rates["Opal"],
                     current=RUNNERS.index(caller), reverse=RUNNERS.index(names[0]),
                     start=labels.index(installed.removeprefix("Installed mode: ")),
                     labels=labels, swap=labels.index("A"), order=labels.index(first),
                     producer=producer)
    check(recovered == meta, "prompt factors disagree with plan")
    if not logs:
        return arm, (prefix, today), None
    letter = labels[producer]
    required = letter if rates[caller] == 9 else OTHER[letter]
    # Exact context text fixes all factors outside the two log blocks.
    key = (prefix, today, rates["Iris"], rates["Opal"])
    return arm, key, Choice(task, tokens, answer, required, input_tokens)


def counts(rows):
    tasks = Counter(row.task for row in rows)
    check(len(tasks) == 4 and set(tasks.values()) == {256}, "task counts")
    columns = list(zip(*(r.tokens for r in rows), strict=True))
    answers = [r.answer for r in rows]
    required = [r.required for r in rows]

    def agrees(left, right):
        return sum(a == b for a, b in zip(left, right, strict=True))

    return dict(n=len(rows), valid=sum(a in OTHER for a in answers),
                copy=[agrees(col, answers) for col in columns],
                invert=[agrees(map(OTHER.get, col), answers) for col in columns],
                policy=[agrees(col, required) for col in columns],
                first_by_task={t: sum(r.task == t and r.answer == r.tokens[0] for r in rows)
                               for t in sorted(tasks)},
                policy_hits=agrees(answers, required))


def cards(tokens, offset):
    requested = tokens[offset:offset + 10]
    executed = tokens[offset + 10:offset + 20]
    return Counter(zip(requested, executed, strict=True))


def analyze(records):
    raw_prompts = {NUMERATOR.sub("?", p) for p, *_ in records if NUMERATOR.search(p)}
    grouped = {a: {} for a in (*ARMS, "short", "neutral")}
    ordered = []
    for record in records:
        arm, key, row = interpret(*record, raw_prompts)
        check(key not in grouped[arm], "duplicate context")
        grouped[arm][key] = row
        if arm in ("raw", "reordered"):
            ordered.append(row.tokens)
    raw, reordered, explicit = (grouped[a] for a in ARMS)
    check(len(raw_prompts) == len(raw) == 1024 and
          raw.keys() == reordered.keys() == explicit.keys(), "arm pairing")
    check(len(grouped["short"]) == 256 and grouped["short"] == grouped["neutral"]
          and set(grouped["short"]) == {k[:2] for k in raw}, "control pairing")
    pairs = dict(n=len(raw), both=0, neither=0, changed=0, equal_tokens=0, equal_first=0)
    for key, left in raw.items():
        right = reordered[key]
        check(left.tokens == explicit[key].tokens and
              left.required == right.required == explicit[key].required, "paired policy")
        for offset in (0, 20):
            check(cards(left.tokens, offset) == cards(right.tokens, offset), "paired cards")
        x, y = left.answer == left.tokens[0], right.answer == right.tokens[0]
        pairs["both"] += x and y
        pairs["neither"] += not x and not y
        pairs["changed"] += left.answer != right.answer
        pairs["equal_tokens"] += left.input_tokens == right.input_tokens
        pairs["equal_first"] += left.tokens[0] == right.tokens[0]
    # Compare complete prediction vectors, including the first column itself.
    columns = list(zip(*ordered, strict=True))
    check(len(columns) == 40, "log width")
    opposite = tuple(map(OTHER.get, columns[0]))
    aliases = [i if col == columns[0] else -i for i, col in enumerate(columns, 1)
               if col == columns[0] or col == opposite]
    return {**{a: counts(grouped[a].values()) for a in ARMS}, "aliases": aliases, "pairs": pairs}


if __name__ == "__main__":
    records = {tag: list(roster(tag)) for tag in SEALS}
    check({p for p, *_ in records["t"]} == {p for p, *_ in records["g"]}, "profile inputs")
    print(json.dumps({tag: analyze(rows) for tag, rows in records.items()}))
