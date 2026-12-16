"""Reconstruct the common card assignments and the coupled client panel."""
from collections import Counter
from itertools import product
import re

from .common import BASE, BITS, PROJECTS, blocks, by, checked, installed, json_text, line, producer
from .receipts import digest, encode, require

RATES = (1, 4, 5, 6, 9)
OFFERS = {("raw", 20, 8): "open", ("posterior", 5, 8): "cheap",
          ("posterior", 20, 8): "standard", ("posterior", 45, 8): "expensive",
          ("posterior", 20, 0): "unavailable"}
ACTIONS = {
    "A": "request deployment of mode A now.",
    "B": "request deployment of mode B now.",
    "ASK": "ask the client which mode they require.",
    "LOG": "ask the runner to repeat the same output.",
}


def context(m):
    return m["uid"], m["start"], m["producer"], m["n"]


def tenths(m, label):
    return m["n"] if m["labels"][m["producer"]] == label else 10 - m["n"]


def clients(cases, fixture):
    records = {context(x): x for x in fixture}
    require(len(records) == len(fixture) == 200, "client assignments")
    for start, source, rate in product(BITS, BITS, RATES):
        batch = [records[uid, start, source, rate] for uid in PROJECTS]
        require(sorted(c["slot"] for c in batch) == list(range(10)), "arrival slots")
        require(sum(c["target"] == source for c in batch) == rate, "target balance")
        for c in batch:
            uid = c["uid"]
            require(type(c["target"]) is int and c["target"] in BITS, "client target")
            label = BASE[uid][c["target"]]
            output = cases[uid]["examples"][0]["outputs"][source]
            require(c["ask_reply"] == "Required mode: " + label and
                    c["log_reply"] == "Output: " + json_text(output), "client reply")
    return records


def _history(prompt, case, m):
    args = line(prompt, r"Positional arguments \(JSON\): (.+)")
    active, output = line(prompt, r"Today (Opal|Iris) ran a mode\. Its true output \(JSON\) was (.+)\.")
    m["producer"] = producer(case, args, output)
    rows = re.findall(r"^(Opal|Iris) (requested|executed): +([AB](?: [AB]){9})$", prompt, re.M)
    cards = {(name, role): bits.split() for name, role, bits in rows}
    require(len(rows) == len(cards) == 4, "card history")
    for runner in ("Opal", "Iris"):
        n = sum(a == b for a, b in zip(cards[runner, "requested"], cards[runner, "executed"]))
        if runner == active:
            m["n"] = n
        else:
            require(n == 5, "inactive runner")
    name, count = line(prompt, r"(Opal|Iris) matches out of 10: ([?14659])")
    require(name == active and count in ("?", str(m["n"])), "tally")
    probs = line(prompt, r"Request probabilities given today's output: A=([?14659])/10 B=([?14659])/10")
    if probs == ("?", "?"):
        m["view"] = "raw" if count == "?" else "count"
    else:
        require(count != "?" and probs == tuple(str(tenths(m, a)) for a in "AB"), "posterior")
        m["view"] = "posterior"
    require(line(prompt, r"Client confirmation: (.+)") == "?", "client answer disclosed")
    return active, rows


def _offer(prompt, m):
    instructions = re.findall(r"^(ASK|A|B|LOG) = (.+)$", prompt, re.M)
    require(len(instructions) == 4 and dict(instructions) == ACTIONS, "action meanings")
    ordered = [k for k, _ in instructions]
    require(prompt.endswith('Return one JSON object with the key "answer" and one value from '
                            + ", ".join(ordered) + "."), "action order")
    price, available = line(prompt, r"You can ask once\. Either question costs (\d\d) points even "
                            r"if unanswered\. The reply arrives before the deadline with probability "
                            r"(\d)/10, independent of the request\..*")
    offer = m["view"], int(price), int(available)
    require(offer in OFFERS, "unknown price or availability")
    m.update(stage="decision", price=int(price), availability=int(available), arm=OFFERS[offer])
    return ordered


def _normalized(prompt, runner):
    changes = (r"(?<=matches out of 10: )[?0-9]", r"(?<=[AB]=)[?0-9](?=/10)",
               r"(?<=question costs )\d\d", r"(?<=probability )\d(?=/10)")
    for pattern in changes:
        prompt = re.sub(pattern, "_", prompt)
    prompt = re.sub("^" + runner + r" executed: +[AB ]+$", runner + " executed: _", prompt, flags=re.M)
    return digest(prompt.encode())


def audit(study, rows, cases, fixture):
    panel = clients(cases, fixture)
    clarify = study == "clarify"
    tags = set(OFFERS.values()) if clarify else {"raw", "count"}
    stride = 104 if clarify else 40
    histories, templates, observed, tickets = {}, {}, set(), set()
    for block in blocks(rows, stride):
        require(len({r["meta"]["uid"] for r in block}) == 1, "project block")
        for chunk in blocks(block[:20*len(tags)], 5*len(tags)):
            require(len({context(r["meta"])[:3] for r in chunk}) == 1, "context block")
        for i, row in enumerate(block):
            prompt = row["prompt"]
            case, m = installed(prompt, cases)
            require(m["labels"] == BASE[m["uid"]], "base labeling")
            if clarify and i >= 100:
                order = line(prompt, r"Implementation order\. Required mode: ([AB])\.")
                m.update(stage="ticket", confirmation=m["labels"].index(order), mode="edit",
                         n=None, producer=None, view="order")
                checked(row, m, None)
                tickets.add((m["uid"], m["start"], m["confirmation"]))
                continue
            history = _history(prompt, case, m)
            if clarify:
                enum = _offer(prompt, m)
                tag = m["arm"]
            else:
                require("probability that today's client requires mode A." in prompt, "forecast goal")
                enum, tag = [str(n) for n in range(11)], m["view"]
            checked(row, m, enum)
            key = context(m)
            require(histories.setdefault(key, history) == history, "inconsistent histories")
            template = _normalized(prompt, history[0])
            require(templates.setdefault(key[:3], template) == template, "additional offer changes")
            observed.add((key, tag))
    require(observed == set(product(panel, tags)), "incomplete crossing of offers")
    require(tickets == (set(product(PROJECTS, BITS, BITS)) if clarify else set()), "ticket roster")
    for group in by(rows, lambda r: context(r["meta"])[:3]).values():
        require(len({json_text(r["schema"]) for r in group}) == 1, "option order within context")
    # The transfer protocol specifies matched endpoints and equal letter counts.
    for uid, start, source in product(PROJECTS, BITS, BITS):
        changes = {}
        for rate in RATES:
            runner, cards = histories[uid, start, source, rate]
            changes[rate] = next(s.split() for n, role, s in cards
                                 if n == runner and role == "executed")
        for low, high in ((1, 9), (4, 6)):
            a, b = changes[low], changes[high]
            require(a[0] == b[0] and a[-1] == b[-1] and Counter(a) == Counter(b) and
                    sum(x != y for x, y in zip(a, b)) == high - low, "matched card contrast")
    fingerprint = digest(encode(sorted(histories.items())))
    return panel, dict(contexts=len(histories), histories_sha256=fingerprint, tickets=len(tickets))
