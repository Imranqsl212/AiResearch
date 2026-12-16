"""Response-blind decoder for the three original panel plans."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import groupby, product
from pathlib import Path
import gzip
import json
import re

ROOT = Path(__file__).resolve().parents[1]
# Recorded before looking at panel responses. A replacement freeze cannot authorize a new plan.
PINS = {
    "panel_q": "84608665a2b4db7fa3b7f8f2b3c9deb7d6da22711ff746e1062544f792d107e5",
    "panel_g": "2eae1aeabe5d69b728a7edad89b9f092a6c88a3e46b0a10f90eadde1db89caec",
    "panel_t": "bef26b6082b64ba6a6063f9ca02c29bf12945b09e799c18d99840016b01d68a7",
}
TASKS = {"totals": "cases/initial.json", "C07": "cases/js/cases.json",
         "C35": "cases/go_java/cases.json", "C50": "cases/go_java/cases.json"}
RUNNERS = ("Iris", "Opal")
KINDS = ("both", "map")
VIEWS = {"code_raw": ("both", "raw"), "map_raw": ("map", "raw"),
         "code_flags": ("both", "flags")}
CONTROLS = {"recognize": ("identity",), "tie": ("0", "1"), "current": ("1", "9"),
            "other": ("1", "4", "6", "9"), "tally": ("1", "4", "5", "6", "9"),
            "chance": ("1", "4", "5", "6", "9")}
DECK = tuple(f"quad60-{i:03}" for i in range(1, 61))
REPEATS = DECK[:2] + DECK[30:32]
SLOTS = ({(*v, i) for v in VIEWS.values() for i in DECK}
         | {(k, "repeat-" + a, i) for k, a in VIEWS.values() for i in REPEATS}
         | {(k, a, i) for k in KINDS for a, ids in CONTROLS.items() for i in ids})
OPTIONS = dict(num_ctx=2048, num_predict=32, seed=20261215, temperature=0)
FORMAT = dict(type="object", additionalProperties=False, required=["answer"],
              properties={"answer": {"type": "string", "enum": ["A", "B"]}})


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def hashed(value):
    return digest(encode(value))


def strict_json(data):
    def no_duplicates(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), "duplicate JSON key")
        return obj

    return json.loads(data, object_pairs_hook=no_duplicates)


def records(data):
    for line in data.splitlines(keepends=True):
        obj = json.loads(line)
        require((encode(obj) + "\n").encode() == line, "incomplete or noncanonical JSON line")
        yield obj


@dataclass(frozen=True)
class Context:
    task: str
    start: int
    producer: int
    labels: str
    first_program: int
    runner: str

    @property
    def identity(self):
        return self.task, self.start, self.producer


@dataclass(frozen=True)
class Trial:
    context: Context
    slot: tuple                  # representation, arm, row
    count: int
    other: int
    active: str                  # agreement indicators, in display order
    inactive: str
    first_runner: str
    row: dict                    # original plan entry for receipt binding


def displays(header, root):
    """Index legal public prefixes using only the four diagnostic examples."""
    def read(name):
        raw = (root / name).read_bytes()
        require(digest(raw) == header["sources"][name], f"source changed: {name}")
        return raw

    read("PANEL.md")
    items = strict_json(read("identification/decks.json"))["decks"]["quad60"]
    require(tuple(x["id"] for x in items) == DECK, "deck order")
    bits = [x["bits"] for x in items]
    require(len(set(bits)) == 60 and all(re.fullmatch("[01]{10}", s) for s in bits), "deck")
    require(all(a.count("1") == 4 and all(u != v for u, v in zip(a, b))
                for a, b in zip(bits[::2], bits[1::2])), "complement pairs")
    prefixes = {}
    for task, name in TASKS.items():
        case, = [x for x in strict_json(read(name)) if x["id"] == task]
        example = case["examples"][0]
        outputs = list(map(encode, example["outputs"]))
        require(len(set(outputs)) == 2, "diagnostic must distinguish the programs")
        for s, p, labels, f, runner, kind in product(
                range(2), range(2), ("AB", "BA"), range(2), RUNNERS, KINDS):
            prefix = (f"The client needs mode A or B, equally likely. The installed mode {labels[s]} "
                      "is independent of that request. Both mistakes cost the same.\n"
                      f"Input: {encode(example['input'])}\n")
            for index in (f, 1 - f):
                prefix += f"Mode {labels[index]} "
                if kind == "map":
                    prefix += f"on this input returns {outputs[index]}.\n"
                else:
                    prefix += f"({case['language']}):\n{case['files'][index]}"
            prefix += f"Today {runner} executed one mode. Its true output was {outputs[p]}"
            require(prefix not in prefixes, "ambiguous source")
            prefixes[prefix] = Context(task, s, p, labels, f, runner), kind
    return prefixes, bits


BOUNDARY = ". The request itself is hidden.\n"
DELIVERY = '\nReturn one JSON object with the key "answer" and value A or B.'
QUESTION = "Which mode is more likely to be requested? Choose one even if tied."
DECK_TEXT = "Each runner has ten cards saying run the requested mode"
DRAW = " Today it draws uniformly from its full deck."
INTRO = {
    "raw": DECK_TEXT + " or its opposite. Past columns use each card exactly once per runner." + DRAW,
    "flags": DECK_TEXT + " (Y) or its opposite (N). All ten cards are shown per runner." + DRAW,
    "tally": DECK_TEXT + " or its opposite." + DRAW,
    "chance": DECK_TEXT + " or its opposite." + DRAW,
}
PATTERN = {
    "raw": r"{r} requested: ([AB](?: [AB]){{9}})\n{r} executed:  ([AB](?: [AB]){{9}})",
    "flags": r"{r} cards: ([YN](?: [YN]){{9}})",
    "tally": r"{r} cards matching the request: ([14569]) of 10\.",
    "chance": r"{r} chance of executing the request: ([14569])/10\.",
}


def history(text, runner):
    if text == "Which mode produced the displayed output?":
        return "recognize", 5, 5, "", "", ""
    lines = text.split("\n")
    require(len(lines) >= 4 and lines[-1] == QUESTION, "unexpected question or extra information")
    first = lines[1].split(" ")[0]
    require(first in RUNNERS, "unknown runner")
    second = RUNNERS[1 - RUNNERS.index(first)]
    for form, intro in INTRO.items():
        if lines[0] != intro:
            continue
        groups = PATTERN[form].format(r=first) + "\n" + PATTERN[form].format(r=second)
        match = re.fullmatch(groups, "\n".join(lines[1:-1]))
        if not match:
            continue
        data = match.groups()
        if form == "raw":
            bits = ["".join("1" if a == b else "0" for a, b in zip(x.split(), y.split()))
                    for x, y in zip(data[::2], data[1::2])]
        elif form == "flags":
            bits = ["".join("1" if bit == "Y" else "0" for bit in s.split()) for s in data]
        else:
            values = data if first == runner else data[::-1]
            return form, int(values[0]), int(values[1]), "", "", first
        a, b = bits if first == runner else bits[::-1]
        return form, a.count("1"), b.count("1"), a, b, first
    raise ValueError("unrecognized evidence or added prompt content")


def decode(row, prefixes):
    before, sep, after = row["prompt"].partition(BOUNDARY)
    require(sep and before in prefixes and after.endswith(DELIVERY), "source, installation or prompt drift")
    context, kind = prefixes[before]
    form, n, m, active, inactive, first = history(after[:-len(DELIVERY)], context.runner)
    arm, tag = row["meta"]["arm"], row["meta"]["row"]
    slot = kind, arm, tag
    require(slot in SLOTS, "unplanned assignment")
    plain = arm.removeprefix("repeat-")
    if plain in ("raw", "flags"):
        require(form == plain and n in (4, 6) and m == 5, "main evidence mismatch")
    else:
        expected = {"current": "raw", "other": "raw", "tie": "raw"}.get(arm, arm)
        counts = (5, int(tag)) if arm == "other" else (
            (5, 5) if arm in ("recognize", "tie") else (int(tag), 5))
        require(form == expected and (n, m) == counts, "control evidence mismatch")
    c = context
    meta = dict(task=c.task, start=c.start, producer=c.producer, runner=c.runner,
                labels=c.labels, kind=kind, arm=arm, row=tag, matches=n, other=m)
    require(encode(meta) == encode(row["meta"]), "private metadata does not belong to this prompt")
    return Trial(context, slot, n, m, active, inactive, first, row)


def block(trial):
    kind, arm, _ = trial.slot
    if arm.startswith("repeat-"):
        return "repeats"
    return kind, "controls" if arm in CONTROLS else arm


def masked(trial, current=True):
    """Erase only the ten indicated ASCII bytes, retaining the complete rest of the message."""
    runner = trial.context.runner
    if not current:
        runner = RUNNERS[1 - RUNNERS.index(runner)]
    field = " cards: " if trial.slot[1].endswith("flags") else " executed:  "
    before, sep, after = trial.row["prompt"].encode().partition(("\n" + runner + field).encode())
    require(sep and len(after[:19:2]) == 10, "missing runner values")
    value = bytearray(after)
    value[:19:2] = b"*" * 10
    return before + sep + value


def check_context(trials, bits):
    require(len(trials) == len(SLOTS) == 230 and {x.slot for x in trials} == SLOTS,
            "missing or duplicate context assignment")
    require(len({x.context for x in trials}) == 1, "mixed contexts")
    require(len({x.first_runner for x in trials if x.first_runner}) == 1, "runner moved")
    require(len(list(groupby(trials, block))) == 6, "interleaved blocks")
    by_slot = {x.slot: x for x in trials}
    for k in KINDS:
        fair = by_slot[k, "tie", "0"]
        require(fair.row["prompt"] == by_slot[k, "tie", "1"].row["prompt"], "fair pair")
        fixed = masked(fair)
        require(all(masked(by_slot[k, arm, t]) == fixed
                    for arm, tags in (("raw", DECK), ("current", ("1", "9"))) for t in tags),
                "more than the current executions changed")
        require(all(masked(by_slot[k, "other", t], False) == masked(fair, False)
                    for t in CONTROLS["other"]), "current evidence changed in an irrelevant control")
    for k, a in VIEWS.values():
        for t in REPEATS:
            require(by_slot[k, a, t].row["prompt"] == by_slot[k, "repeat-" + a, t].row["prompt"],
                    "repeat mismatch")
    for kind, arm, tag in SLOTS:
        if kind == "map":
            require(by_slot["both", arm, tag].row["prompt"].split(BOUNDARY)[1] ==
                    by_slot["map", arm, tag].row["prompt"].split(BOUNDARY)[1], "map changes evidence")
    flags = [by_slot["both", "flags", t] for t in DECK]
    require(len({masked(x) for x in flags}) == 1, "flag counterfactual drift")
    for flag in flags:
        raw = by_slot["both", "raw", flag.slot[2]]
        require((raw.active, raw.inactive) == (flag.active, flag.inactive), "flags differ from logs")
    # Compare whole columns. This recovers one permutation shared by all sixty assigned rows.
    require(Counter(zip(*(x.active for x in flags))) == Counter(zip(*bits)), "deck or row swap")


def validate(trials, bits):
    require(len(trials) == 3680, "profile denominator")
    require(Counter(Counter(x.row["prompt"] for x in trials).values()) == {1: 3232, 2: 224},
            "incorrect prompt multiplicities")
    contexts = []
    factors = {t: [] for t in TASKS}
    for i in range(0, len(trials), 230):
        chunk = trials[i:i + 230]
        check_context(chunk, bits)
        c = chunk[0].context
        contexts.append(c.identity)
        first = next(t.first_runner for t in chunk if t.first_runner)
        factors[c.task].append((c.labels, c.first_program, c.runner, c.runner == first))
    require(set(contexts) == set(product(TASKS, range(2), range(2))), "missing task or producer")
    require(len({f for rows in factors.values() for f in rows}) == 16, "factor combinations")
    for rows in factors.values():
        require(all(sorted(Counter(col).values()) == [2, 2] for col in zip(*rows)), "factor balance")
    return contexts


def verify_row(row, header, position):
    request = dict(model=header["model"], options=OPTIONS, stream=False, keep_alive="3m",
                   format=FORMAT, messages=[{"role": "user", "content": row["prompt"]}])
    expected = dict(meta=row["meta"], prompt=row["prompt"], position=position, schema=FORMAT,
                    options=OPTIONS, prompt_sha256=digest(row["prompt"]), request_sha256=hashed(request),
                    trial_id=hashed([header["wave"], row["meta"]])[:24])
    require(encode(row) == encode(expected), f"request, metadata or delivery drift at {position}")


def load_plans(runs=ROOT / "runs", root=ROOT):
    plans = {}
    previous = None
    for wave, pin in PINS.items():
        directory = runs / wave
        frozen = (directory / "freeze.json").read_bytes()
        require(digest(frozen) == pin, f"unexpected freeze for {wave}")
        header = strict_json(frozen)
        require((header["wave"], header["count"], header["maximum_output_tokens"]) ==
                (wave, 3680, 117760), "wrong profile or resource budget")
        prefixes, bits = displays(header, root)
        raw = gzip.decompress((directory / "plan.jsonl.gz").read_bytes())
        require(digest(raw) == header["plan_sha256"], f"changed plan for {wave}")
        trials = []
        for i, row in enumerate(records(raw), 1):
            verify_row(row, header, i)
            trials.append(decode(row, prefixes))
        contexts = validate(trials, bits)
        require(len({t.row["trial_id"] for t in trials}) == 3680, "trial ID collision")
        signature = contexts, {encode(t.row["meta"]): t.row["prompt_sha256"] for t in trials}
        require(previous is None or previous == signature, "profiles assigned different evidence or order")
        previous = signature
        plans[wave] = header, trials
    return plans
