"""Rebuild bridge pairs from displayed logs and recount only complete archives."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import gzip
import hashlib
from itertools import product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BRIDGE = ROOT / "bridge"
PLAN = ROOT.parents[1] / "analysis/runner_history_panel_20261208_v2/plan.json"
V2 = "60a33d074e9d11bf05603f718fc299e1af28470636123e7c790214643ed31fc3"
OPTIONS = {"temperature": 0, "num_ctx": 2048, "num_predict": 32, "seed": 20261215}
MODELS = {
    "g": ("granite4:micro", "89962fcc75239ac434cdebceb6b7e0669397f92eaef9c487774b718bc36a3e5f"),
    "t": ("qwen3:4b-instruct-2507-q4_K_M",
          "0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0"),
}
START = "2026-12-16T04:25:00+00:00"
STOP = "2026-12-16T06:35:00+00:00"
CELLS = ("C1", "C9", "O1", "O9")
VOCAB = {"KS": ("KEEP", "SWITCH"), "AB": ("A", "B")}
ARMS = {v + "_" + f for v in VOCAB for f in ("literal", "json", "schema")}
OUTPUTS = {
    '"iris bins"': ("configparser", "A"), '"%(name)s bins"': ("configparser", "B"),
    '2': ("decimal", "A"), '3': ("decimal", "B"),
    '[2.0, 4.0, 6.0]': ("statistics", "A"), '[1.0, 4.0, 7.0]': ("statistics", "B"),
    '["cata", "log"]': ("textwrap", "A"), '["catalog"]': ("textwrap", "B"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data.encode() if isinstance(data, str) else data).hexdigest()


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def load(path):
    def unique(pairs):
        result = dict(pairs)
        require(len(result) == len(pairs), "duplicate field in " + path.name)
        return result
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def reconstruct():
    raw = PLAN.read_bytes()
    require(sha(raw) == V2, "unexpected V2 plan")
    copies = defaultdict(list)
    for row in json.loads(raw)["trials"]:
        copies[row["prompt"]].append(row)
    require(Counter(map(len, copies.values())) == {4: 512, 8: 128}, "V2 replication")
    groups = defaultdict(dict)
    for text, rows in copies.items():
        # Classify each message by what the subject sees, before consulting metadata.
        _, _, _, installed, _, log, display, instruction = text.split("\n\n")
        require(instruction == "Return exactly KEEP or SWITCH.", "original instruction")
        start, current = installed.split()[4][0], display.split()[3]
        task, producer = OUTPUTS[display.split("output was ")[1].split(". The request")[0]]
        events = {line.split(":")[0]: line.split(":")[1].split() for line in log.splitlines()}
        rates = {}
        for runner in ("Mica", "Jade"):
            left, right = (events[runner + field] for field in (" requested", " executed"))
            require(len(left) == len(right) == 10 and set(left + right) <= set("AB"), "log")
            rates[runner] = sum(x == y for x, y in zip(left, right))
        if set(rates.values()) == {5}:
            require(len(rows) == 8, "neutral replication")
            continue
        changing, = [r for r in rates if rates[r] != 5]
        condition = "relevant" if changing == current else "unrelated"
        cell = ("C" if changing == current else "O") + str(rates[changing])
        history, target = rows[0]["replicate"], rows[0]["target"]
        require(len({(r["model"], r["effort"]) for r in rows}) == len(rows) == 4, "copies")
        for r in rows:
            require((r["task"], r["replicate"], r["start"], r["producer"], r["target"],
                     r["condition"], r["reliability"], r["actual_runner"], r["prompt_sha256"])
                    == (task, history, start, producer, target, condition, rates[changing] * 10,
                        current, sha(text)), "text/metadata disagreement")
        group = groups[task, history, start, producer]
        require(cell in CELLS and cell not in group, "duplicate or unknown endpoint")
        group[cell] = text, changing, target

    complete = {k: v for k, v in groups.items() if len(v) == 4}
    require(Counter(k[0] for k in complete) ==
            {"configparser": 20, "decimal": 16, "statistics": 22, "textwrap": 18}, "API counts")
    require(Counter(k[2:] for k in complete) == dict.fromkeys(product("AB", repeat=2), 19),
            "action balance")
    require(Counter(Counter(k[:2] for k in complete).values()) == {2: 38}, "history counts")
    for role, changes in (("C", 58), ("O", 0)):
        switched = 0
        for group in complete.values():
            low, runner, before = group[role + "1"]
            high, _, after = group[role + "9"]
            switched += before != after
            changed = [a for a, b in zip(low.splitlines(), high.splitlines(), strict=True) if a != b]
            require(len(changed) == 1 and changed[0].startswith(runner + " executed:") and
                    sum(a != b for a, b in zip(low, high, strict=True)) == 8, "non-log change")
        require(switched == changes, "rematched targets")
    texts = {(k, c): v[c][0] for k, v in complete.items() for c in CELLS}
    require(len(texts) == len(set(texts.values())) == 304, "distinct texts")
    return texts


def rank(*fields):
    return sha(encode([OPTIONS["seed"], "bridge", *fields]))


def schedule():
    first = sorted(range(38), key=lambda i: rank("first", i))[:19]
    return [(i, "bridge_" + p) for i in range(38) for p in ("gt" if i in first else "tg")]


def expected(texts, profile, model):
    histories = sorted({k[:2] for k, _ in texts}, key=lambda h: rank("histories", h))
    tasks = [(k, c, arm) for k, c in texts for arm in ARMS]
    tasks.sort(key=lambda t: (histories.index(t[0][:2]), rank(profile, t[0][:2], t)))
    for i, (key, cell, arm) in enumerate(tasks, 1):
        task, history, start, producer = key
        original = texts[key, cell]
        vocab, form = arm.split("_")
        labels = VOCAB[vocab]
        request = ("Return exactly " if form == "literal" else
                   'Return one JSON object with the key "answer" and value ')
        prompt = original.rsplit("\n", 1)[0] + "\n" + request + " or ".join(labels) + "."
        meta = dict(task=task, history=history, start=start, producer=producer, cell=cell,
                    arm=arm, block=(i - 1) // 48, original_sha256=sha(original))
        body = dict(model=model, messages=[dict(role="user", content=prompt)], options=OPTIONS,
                    keep_alive="3m", stream=False)
        if form == "schema":
            body["format"] = dict(type="object", required=["answer"], additionalProperties=False,
                                  properties={"answer": {"type": "string", "enum": list(labels)}})
        yield dict(position=i, trial_id=sha(encode(["bridge_" + profile, meta]))[:24],
                   prompt=prompt, prompt_sha256=sha(prompt), schema=body.get("format"),
                   meta=meta, options=OPTIONS, request_sha256=sha(encode(body)))


def utc(value):
    instant = datetime.fromisoformat(value)
    require(instant.utcoffset() == timedelta(), "timestamp must be UTC")
    return instant


def compare(want, got, where):
    """Check every expected field, including its exact type. Allow extra report fields."""
    require(type(got) is type(want), where + " type")
    if isinstance(want, dict):
        for key, value in want.items():
            require(key in got, where + "." + key + " missing")
            compare(value, got[key], where + "." + key)
    else:
        require(got == want, where + " mismatch")


def roster(folder, texts, profile):
    h = load(folder / "freeze.json")
    require((h["model"], h["manifest"]) == MODELS[profile], "profile mismatch")
    rows = list(expected(texts, profile, h["model"]))
    require(len(rows) == len({r["trial_id"] for r in rows}) ==
            len({r["request_sha256"] for r in rows}) == 1824, "instrument coverage")
    require(Counter(Counter(r["prompt"] for r in rows).values()) == {1: 608, 2: 608},
            "literal and shared JSON texts")
    plan = gzip.decompress((folder / "plan.jsonl.gz").read_bytes())
    require(plan == "".join(encode(r) + "\n" for r in rows).encode(), "roster differs " + profile)
    design = dict(history_plan=V2, order=sha(encode(schedule())), start_before=START, stop_utc=STOP)
    compare(dict(wave="bridge_" + profile, seed=OPTIONS["seed"], count=1824, design=design,
                 maximum_output_tokens=58368, ollama="0.35.0", plan_sha256=sha(plan)), h, "header")
    require(utc(h["frozen_utc"]) < utc(START), "late freeze")
    return h, rows


def choice(arm, start, finish, response):
    if finish != "stop":
        return "-"
    vocab, form = arm.split("_")
    value = response.strip()
    if form != "literal":
        try:
            # Tuple of pairs retains duplicate keys and distinguishes an object from an array.
            obj = json.loads(value, object_pairs_hook=tuple)
        except (ValueError, RecursionError):
            return "-"
        if type(obj) is not tuple or len(obj) != 1 or obj[0][0] != "answer":
            return "-"
        value = obj[0][1]
    if value not in VOCAB[vocab]:
        return "-"
    if vocab == "AB":
        return value
    return start if value == "KEEP" else {"A": "B", "B": "A"}[start]


def summarize(answers):
    keys = {key for key, cell in answers}
    require(set(answers) == set(product(keys, CELLS)), "unpaired contexts")
    require(set(answers.values()) <= {"A", "B", "-"}, "unrecognized action")
    kept = sum(a == k[2] for (k, _), a in answers.items())
    result = dict(quartets=len(keys), valid=sum(a != "-" for a in answers.values()),
                  kept=kept, chosen_A=list(answers.values()).count("A"), correct=0)
    for role, name in (("C", "current"), ("O", "other")):
        labels = ("constant_invert", "gain", "loss", "constant_follow")
        counts = dict.fromkeys((*labels, "invalid", "signed", "lo", "hi"), 0)
        for key in keys:
            producer = key[3]
            pair = [answers[key, role + end] for end in "19"]
            possible = [(0, 1) if a == "-" else (int(a == producer),) for a in pair]
            # Exhaust all compatible binary decisions, fixing every observed endpoint.
            deltas = [b - a for a, b in product(*possible)]
            counts["lo"] += min(deltas)
            counts["hi"] += max(deltas)
            if "-" in pair:
                counts["invalid"] += 1
            else:
                low, high = (a == producer for a in pair)
                counts[labels[2 * low + high]] += 1
                counts["signed"] += deltas[0]
            if role == "C":
                result["correct"] += int(possible[0] == (0,)) + int(possible[1] == (1,))
        result[name] = counts
    current, other = result["current"], result["other"]
    result["both"] = current["gain"]
    result["contrast"] = dict(signed=current["signed"] - other["signed"],
                              lo=current["lo"] - other["hi"], hi=current["hi"] - other["lo"])
    return result


def recount(rows, receipts):
    choices = {arm: {} for arm in ARMS}
    ids = {arm: {} for arm in ARMS}
    for row, end in zip(rows, receipts, strict=True):
        m = row["meta"]
        arm, trial = m["arm"], row["trial_id"]
        key = m["task"], m["history"], m["start"], m["producer"]
        unit = key, m["cell"]
        require(trial == end["trial_id"] and trial not in ids[arm] and unit not in choices[arm],
                "duplicate or mismatched trial")
        ids[arm][trial] = choices[arm][unit] = choice(arm, m["start"], end["finish"], end["response"])
    require(all(len(a) == 304 and a.keys() == choices["KS_literal"].keys()
                for a in choices.values()), "unpaired instruments")
    return {arm: {"all": summarize(choices[arm]),
                  "choice_digest": sha("".join(ids[arm][k] + "\n" for k in sorted(ids[arm])))}
            for arm in sorted(ARMS)}


def receipts(folder, h, rows):
    seal = load(folder / "seal.json")
    data = gzip.decompress((folder / "events.jsonl.gz").read_bytes())
    previous = sha(encode(h))
    require(encode(seal) == encode(dict(freeze=previous, events=sha(data), count=len(rows))), "seal")
    lines = data.splitlines(keepends=True)
    require(len(lines) == 2 * len(rows), "incomplete archive")
    ends = []
    for row, first, last in zip(rows, lines[::2], lines[1::2], strict=True):
        end = json.loads(last)
        trial = row["trial_id"]
        start = dict(trial_id=trial, attempt_id=trial + "-1", previous=previous, resent=False,
                     requested=h["model"], manifest=h["manifest"], ollama=h["ollama"],
                     options=OPTIONS, position=row["position"], started_utc=end["started_utc"],
                     prompt_sha256=row["prompt_sha256"], request_sha256=row["request_sha256"],
                     status="started")
        require(first == (encode(start) + "\n").encode() and last == (encode(end) + "\n").encode(),
                "broken event chain")
        compare(dict(start, status="received", reported=h["model"],
                     response_sha256=sha(end["response"])), end, trial)
        require(end["finish"] in ("length", "stop") and type(end["response"]) is str
                and type(end["input_tokens"]) is type(end["output_tokens"]) is int
                and 0 < end["input_tokens"] < 2048 and 0 <= end["output_tokens"] <= 32
                and type(end["seconds"]) in (int, float) and end["seconds"] >= 0, "delivery")
        ends.append(end)
        previous = sha(last[:-1])
    return ends


def verify(sealed=False, base=BRIDGE):
    texts = reconstruct()
    folders = {p: base / "rosters" / ("bridge_" + p) for p in "gt"}
    plans = {p: roster(folder, texts, p) for p, folder in folders.items()}
    report = dict(histories=38, quartets=76, originals=len(texts), instruments=len(ARMS),
                  assignments=sum(len(rows) for _, rows in plans.values()), summaries_checked=0)
    if not sealed:
        return report
    require(all((f / "seal.json").is_file() for f in folders.values()), "both seals required")
    ends = {p: receipts(folders[p], *plans[p]) for p in plans}
    prior = max(utc(h["frozen_utc"]) for h, _ in plans.values())
    for index, (block, wave) in enumerate(schedule()):
        batch = ends[wave[-1]][block * 48:block * 48 + 48]
        if index == 0:
            require(utc(batch[0]["started_utc"]) < utc(START), "late start")
        for end in batch:
            sent, done = utc(end["started_utc"]), utc(end["finished_utc"])
            require(prior <= sent <= done and sent < utc(STOP), "chronology")
            prior = done
    saved = load(base / "results.json")["profiles"]
    for p, (_, rows) in plans.items():
        compare(recount(rows, ends[p]), saved[p]["arms"], p)
        report["summaries_checked"] += len(ARMS)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sealed", action="store_true",
                        help="also require both complete archives and compare bridge/results.json")
    print(json.dumps(verify(parser.parse_args().sealed), sort_keys=True))
