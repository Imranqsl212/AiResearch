"""Read only the two frozen clarification plans and manifests. Audit decision prompts."""
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

if __package__:
    from . import verify as v
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import verify as v


FREEZE = {
    "g": "9d29e8d03096c632c725825a18867b2aebdef65e25e8f81f3dfb64b8094a409c",
    "t": "86851376da5e80a9679c1082454fad6764ac87bd3d5c2adb818c028662a51ab1",
}
ACTIONS = {"A": "request deployment of mode A now.",
           "B": "request deployment of mode B now.",
           "ASK": "ask the client which mode they require.",
           "LOG": "ask the runner to repeat the same output."}
CARDS = ("Before the run each request is equally likely. Each mistake costs 100 points. "
         "Each runner has its own ten cards. A card runs the requested mode or its opposite. "
         "Past columns show each card once per runner. Today's runner drew uniformly from its full deck. "
         "A question mark means unavailable information. A client confirmation, if supplied, is binding.")
OFFER = ("You can ask once. Either question costs {fee:02d} points even if unanswered. "
         "The reply arrives before the deadline with probability {rate}/10, independent of the request. "
         "A timely client answer states the required mode exactly and we deploy it. "
         "If no answer arrives or if you choose LOG, we keep the installed mode. "
         "A or B costs nothing besides any mistake.")
ARMS = {(name != "open", *terms): name for name, terms in v.OFFERS.items()}


def decisions(profile):
    path = v.ROOT / "runs" / ("clarify_" + profile)
    raw = (path / "freeze.json").read_bytes()
    v.check(sha256(raw).hexdigest() == FREEZE[profile], "manifest digest")
    head = json.loads(raw)
    v.check(head["wave"] == path.name and head["seed"] == 20261215 and
            all(head["sources"][k] == x for k, x in v.PINS.items()), "manifest fields")
    digest = sha256()
    rows = []
    total = 0
    with gzip.open(path / "plan.jsonl.gz", "rb") as stream:
        for total, line in enumerate(stream, 1):
            digest.update(line)
            # Only check the stage marker in the metadata prefix of other records.
            if b'"stage":"decision"' not in line[:line.index(b'},"options":')]:
                continue
            rows.append((total, line))
    v.check(digest.hexdigest() == head["plan_sha256"] and len(rows) == 1000 and
            head["count"] == total == 1040, "plan digest or size")
    for position, line in rows:
        row = json.loads(line)
        v.check(row["position"] == position and row["meta"]["stage"] == "decision" and
                sha256(row["prompt"].encode()).hexdigest() == row["prompt_sha256"], "decision record")
        yield row


def parse(text):
    """Derive the entire Display without consulting metadata or interpreting program/output."""
    def one(pattern):
        hits = re.findall(pattern, text, re.M)
        v.check(len(hits) == 1, "missing or repeated field")
        return hits[0]

    v.check(CARDS in text.splitlines(), "deck or prior")
    modes = re.findall(r"^Mode ([AB]): ", text, re.M)
    v.check(sorted(modes) == ["A", "B"], "contract headers")
    installed = one(r"^The installed mode is ([AB])\. Installation gives no clue to the request\.$")
    active = one(r"^Today (Iris|Opal) ran a mode\. Its true output \(JSON\) was ")
    cards = re.findall(r"^(Iris|Opal) (requested: |executed:  )([AB](?: [AB]){9})$", text, re.M)
    requests = {}
    for name, kind, letters in cards:
        requests[name, kind[:3]] = letters.split()
    v.check(len(requests) == len(cards) == 4, "card rows")
    matches = {}
    for name in ("Iris", "Opal"):
        a, b = requests[name, "req"], requests[name, "exe"]
        matches[name] = tuple(x == y for x, y in zip(a, b, strict=True))
        v.check(a.count("A") == 5 and matches[name][0] and not matches[name][-1], "card anchors")
        if name != active:
            v.check(sum(matches[name]) == 5, "inactive count")
    runner, shown = one(r"^(Iris|Opal) matches out of 10: ([1-9?])$")
    n = sum(matches[active])
    pa, pb = one(r"^Request probabilities given today's output: A=([1-9?])/10 B=([1-9?])/10$")
    v.check(runner == active and n in v.RATES and one(r"^Client confirmation: (.*)$") == "?",
            "active runner or client field")
    if shown == "?":
        v.check(pa == pb == "?", "partial redaction")
        tally = prob_a = None
    else:
        tally, prob_a = int(shown), int(pa)
        v.check(tally == n and prob_a + int(pb) == 10 and prob_a in (n, 10-n), "posterior")
    lines = re.findall(r"^(A|B|ASK|LOG) = (.+)$", text, re.M)
    v.check(len(lines) == 4 and dict(lines) == ACTIONS, "action descriptions")
    order = tuple(key for key, _ in lines)
    fee, rate = map(int, one(r"^You can ask once\. Either question costs ([0-9]{2}) points even "
                             r"if unanswered\. The reply arrives before the deadline with probability ([0-9])/10,"))
    tail = ["Minimize expected loss. Choose one action. Assume the requested deployment succeeds.",
            *(key+" = "+ACTIONS[key] for key in order), OFFER.format(fee=fee, rate=rate),
            'Return one JSON object with the key "answer" and one value from '+", ".join(order)+"."]
    v.check(text.endswith("\n".join(tail)), "action order, deployment or reply assumptions")
    display = v.Display(installed, active, modes[0], order, matches[active], fee, rate, tally, prob_a)
    return ARMS[tally is not None, fee, rate], display, tuple(cards)


def decode(row):
    arm, x, cards = parse(row["prompt"])
    v.check(row["schema"] == {"type": "object", "additionalProperties": False, "required": ["answer"],
            "properties": {"answer": {"type": "string", "enum": list(x.order)}}}, "schema order")
    # The underlying producer is a scoring condition. It never enters a reader's Display.
    m = row["meta"]
    v.check(m["labels"] in ("AB", "BA") and m["start"] in (0, 1) and m["producer"] in (0, 1),
            "assignment labels")
    producer = m["labels"][m["producer"]]
    n = sum(x.matches)
    v.check(m["uid"] in v.IDS and m["labels"][m["start"]] == x.installed and m["arm"] == arm
            and m["price"] == x.fee and m["availability"] == x.timely and m["n"] == n
            and m["view"] == ("raw" if x.tally is None else "posterior"), "assignment fields")
    if x.tally is not None:
        v.check(x.prob_a == (n if producer == "A" else 10-n), "producer and printed posterior")
    return arm, v.Case(m["uid"], producer, x), cards


def inspect(profile):
    panel = defaultdict(list)
    paired, histories, orders, first = {}, {}, {}, {}
    digests = set()
    for row in decisions(profile):
        arm, case, cards = decode(row)
        x = case.view
        digest = row["prompt_sha256"]
        digests.add(digest)
        panel[arm].append(case)
        n = sum(x.matches)
        v.check(histories.setdefault((case.project, n), cards) == cards, "history changed")
        key = (case.project, x.installed, case.producer)
        v.check(orders.setdefault(key, x.order) == x.order, "order changed within context")
        origin = row["meta"]["labels"][0]
        v.check(first.setdefault(case.project, origin) == origin, "labels changed")
        # Equal text across offers except for the specified information and fee/availability.
        prefix, suffix = row["prompt"].split(" matches out of 10: ")
        tail = suffix.split("\nClient confirmation: ")[1]
        common = prefix + tail.replace(OFFER.format(fee=x.fee, rate=x.timely), "")
        ha = sha256(common.encode()).digest()
        v.check(paired.setdefault((*key, n), ha) == ha, "unmatched offers")

    v.check((len(digests), len(histories), len(orders), len(paired)) == (1000, 50, 40, 200), "coverage")
    for arm in v.OFFERS:
        v.check(Counter(panel[arm]) == Counter(v.menu(arm)), "reconstruction differs "+arm)

    # Recompute the two hypothetical controls by moving the actual printed permutations.
    raw = panel["open"]
    controls = defaultdict(list)
    for case in raw:
        opposite = "B" if case.producer == "A" else "A"
        for label, src in (("swap", opposite), ("shared", first[case.project])):
            order = orders[case.project, case.view.installed, src]
            controls[label].append(case._replace(view=case.view._replace(order=order)))
    for label, rows in controls.items():
        v.check(Counter(rows) == Counter(v.menu("open", label)), "order control")

    hits = {arm: v.summary(panel[arm], v.printed) for arm in v.OFFERS if arm != "open"}
    peer = v.batch(r.view for r in panel["standard"])
    open_rules = {"always": v.summary(raw, lambda x: "ASK"), "fixed": v.summary(raw, lambda x: v.raw(x, "A")),
                  "hand": v.summary(raw, v.hand), "batch": v.summary(raw, peer),
                  **{label: v.summary(rows, v.hand) for label, rows in controls.items()}}
    caps = v.ceilings(raw)
    v.check(v.weighted(raw, lambda r: 1) == caps["plain"], "weighted bound")
    v.check(all(x["hits"] == 160 for x in v.ceilings(controls["shared"]).values()), "shared bound")
    gate = v.gate_complexity(raw)
    return digests, dict(posterior=hits, open=open_rules, ceilings=caps, ask_gate=gate)


def verify():
    g, report = inspect("g")
    t, second = inspect("t")
    v.check(g == t and report == second, "different prompts or estimates by profile")
    v.check(sum(x["correct"] for x in report["posterior"].values()) == 800 and
            [report["open"][k]["correct"] for k in ("always", "fixed", "hand", "batch", "swap", "shared")]
            == [120, 160, 176, 200, 144, 160] and
            [report["ceilings"][k]["hits"] for k in ("plain", "order", "runner", "first_mode")]
            == [160, 190, 198, 200], "printed estimates")
    return dict(decisions_checked=len(g)+len(t), distinct_prompts=len(g), per_profile=report)


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
