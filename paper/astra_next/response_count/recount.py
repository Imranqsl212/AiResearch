"""Read-only recount of within-context Edit partitions. Python 3.11+, stdlib only."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import re


ROOT = Path(__file__).resolve().parent
# Pin the observed seal files. Verify all plan and event bytes below them.
PROFILES = {
    "transfer_t": ("qwen3:4b-instruct-2507-q4_K_M",
                   "133488380339513c7a038c34e44da7607a297596066ea5823ecbac3759d7edee"),
    "transfer_g": ("granite4:micro",
                   "edc6f7c0109d63f917f271458db23714fec064cd731a29953d32c35b36ecc7b7"),
}

# Read by hand from the mode descriptions and the diagnostic arguments.
# Compare JSON literals to keep false, null, strings, and arrays distinct.
# arguments -> (task, displayed result for A, displayed result for B)
DIAGNOSTICS = {
    '["XMLParser"]': ("U01", '"xmlparser"', '"xml_parser"'),
    r'["Build maps\n\nInclude a legend."]': ("U02", '"Build maps Include a legend."', '"Build maps"'),
    '["market_rate"]': ("U03", '"MarketRate"', '"marketRate"'),
    '[[3,5,5,7]]': ("U04", 'true', 'false'),
    '["None"]': ("U05", 'null', 'false'),
    '["20"]': ("U06", '32', '20'),
    '["  [rock-and-roll!]  "]': ("U07", '"rock-and-roll"', '"rockandroll"'),
    '[[1,0.2,0]]': ("U08", '"#ff3300"', '"#f30"'),
    '["blue planet",7]': ("U09", '"blue"', '"blue pl"'),
    '[[4,9,4,4]]': ("U10", '[[4,4,4]]', '[4]'),
}
RATES = (1, 4, 5, 6, 9)
VIEWS = dict(raw=RATES, count=RATES, posterior=RATES, masked=(None,), confirmed=("A", "B"))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    if not isinstance(value, bytes):
        if not isinstance(value, str):
            value = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                               allow_nan=False)
        value = value.encode()
    return sha256(value).hexdigest()


def check_receipt(header, position, plan, start, end, previous):
    trial = digest([header["wave"], plan["meta"]])[:24]
    options = plan["options"]
    request = dict(model=header["model"], messages=[dict(role="user", content=plan["prompt"])],
                   options=options, stream=False, keep_alive="3m")
    if plan["schema"] is not None:
        request["format"] = plan["schema"]
    identity = dict(trial_id=trial, position=position, prompt_sha256=digest(plan["prompt"]),
                    request_sha256=digest(request))
    require(identity.items() <= plan.items(), "plan identity mismatch")
    identity.update(attempt_id=trial + "-1", previous=previous, requested=header["model"],
                    ollama=header["ollama"], manifest=header["manifest"], resent=False,
                    options=options, started_utc=start["started_utc"])
    require(start == dict(identity, status="started") and end["status"] == "received" and
            all(end[k] == v for k, v in identity.items()), "receipt / plan mismatch")
    require(end["reported"] == header["model"] and isinstance(end["response"], str) and
            digest(end["response"]) == end["response_sha256"], "bad response")
    require(end["finish"] in ("length", "stop") and
            type(end["input_tokens"]) is int and 0 < end["input_tokens"] < options["num_ctx"] and
            type(end["output_tokens"]) is int and 0 <= end["output_tokens"] <= options["num_predict"],
            "bad token or finish record")


def receipts(wave):
    path = ROOT.parent / "runs" / wave
    model, pin = PROFILES[wave]
    seal = (path / "seal.json").read_bytes()
    require(digest(seal) == pin, "unknown seal")
    header = json.loads((path / "freeze.json").read_bytes())
    plans = gzip.decompress((path / "plan.jsonl.gz").read_bytes())
    events = gzip.decompress((path / "events.jsonl.gz").read_bytes())
    previous = digest(header)
    require(json.loads(seal) == dict(count=2160, freeze=previous, events=digest(events)), "bad seal")
    require(header["wave"] == wave and header["model"] == model and header["count"] == 2160
            and header["plan_sha256"] == digest(plans), "wrong freeze or plan")
    seen = set()
    stream = map(json.loads, events.splitlines())
    for i, (plan, start, end) in enumerate(zip(map(json.loads, plans.splitlines()), stream, stream,
                                                strict=True), 1):
        check_receipt(header, i, plan, start, end, previous)
        previous = digest(end)
        require(plan["trial_id"] not in seen, "duplicate trial")
        seen.add(plan["trial_id"])
        if plan["meta"]["mode"] == "edit":
            require(plan["schema"] is None and plan["options"]["num_predict"] == 1152, "wrong Edit")
            yield plan, end
    require(len(seen) == 2160, "incomplete wave")


def parse(prompt):
    """Derive context, presentation, and target mass from the visible prompt only."""
    lines = prompt.split("\n")
    labels = "".join(re.fullmatch(r"Mode ([AB]): .+", line)[1] for line in lines[1:3])
    installed = re.fullmatch(r"The installed mode is ([AB])\. Installation gives no clue to the request\.",
                             lines[3])[1]
    task, a, b = DIAGNOSTICS[lines[-11].removeprefix("Positional arguments (JSON): ")]
    active, result = re.fullmatch(r"Today (Iris|Opal) ran a mode\. Its true output \(JSON\) was (.+)\.",
                                  lines[-10]).groups()
    producer = {a: "A", b: "B"}[result]
    require(set(labels) == {"A", "B"} and lines[-1].startswith("If the installed code meets "),
            "wrong modes or instruction")
    decks = {}
    for i in (-9, -7):
        runner, requested = lines[i].split(" requested: ")
        require(runner not in decks and lines[i+1].startswith(runner + " executed:  "), "runner")
        executed = lines[i+1].split(" executed:  ")[1]
        req, ran = requested.split(), executed.split()
        require(len(req) == len(ran) == 10 and set(req) <= {"A", "B"} and
                (set(ran) <= {"A", "B"} or set(ran) == {"?"}), "cards")
        decks[runner] = None if ran[0] == "?" else sum(x == y for x, y in zip(req, ran))
        if runner == active:
            lines[i+1] = runner + " executed:  *"
    n = decks.pop(active)
    require(list(decks.values()) == [5], "unrelated deck")
    tally, posterior, confirmation = lines[-5:-2]
    letter = re.fullmatch(r"Client confirmation: ([AB?])", confirmation)[1]
    if letter != "?":
        require(n == 5, "confirmation with unfair deck")
        view, mass_a = "confirmed", 10 if letter == "A" else 0
    elif n is None:
        view, mass_a = "masked", 5
    else:
        view = "posterior" if "?" not in posterior else "count" if "?" not in tally else "raw"
        mass_a = n if producer == "A" else 10 - n
    count = n if view in ("posterior", "count") else "?"
    pa, pb = (mass_a, 10 - mass_a) if view == "posterior" else ("?", "?")
    require(tally == f"{active} matches out of 10: {count}" and posterior ==
            f"Request probabilities given today's output: A={pa}/10 B={pb}/10", "bad summary")
    context = (task, installed, producer)
    fixed = "\n".join(lines[:-5] + lines[-2:])
    return context, view, letter if view == "confirmed" else n, mass_a, fixed, n


def panel(pairs):
    groups = {view: defaultdict(list) for view in VIEWS}
    roster, fixed = {}, {}
    for plan, end in pairs:
        context, view, level, mass, skeleton, n = parse(plan["prompt"])
        # Label encoding of the two underlying modes is independent of display order.
        labels = plan["meta"]["labels"]
        task, installed, producer = context
        require(labels in ("AB", "BA"), "bad label encoding")
        meta = dict(uid=task, mode="edit", labels=labels, start=labels.index(installed),
                    producer=labels.index(producer), view=view, n=n,
                    confirmation=labels.index(level) if view == "confirmed" else None)
        require(meta == plan["meta"], "metadata disagrees with prompt")
        require(fixed.setdefault(context, skeleton) == skeleton, "context drift")
        key = (context, view, level)
        require(key not in roster, "duplicated Edit presentation")
        roster[key] = plan["prompt"]
        counts = (end["input_tokens"], end["output_tokens"], end["finish"])
        groups[view][context].append((mass, end["response"], counts))
    contexts = set(product((d[0] for d in DIAGNOSTICS.values()), "AB", "AB"))
    require(set(roster) == {(c, v, l) for c in contexts for v, levels in VIEWS.items() for l in levels},
            "incomplete Edit panel")
    return groups, roster


FEATURES = ("text", "counts", "both", "output")


def partition(rows, index):
    """Return optimum in tenths, cell count, and all co-clustered row pairs."""
    cells = defaultdict(list)
    for i, (_, text, counts) in enumerate(rows):
        cells[(text, counts, (text, counts), counts[1])[index]].append(i)
    best, tied = 0, set()
    for cell in cells.values():
        a = sum(rows[i][0] for i in cell)
        best += max(a, 10 * len(cell) - a)
        tied.update(combinations(cell, 2))
    return best, len(cells), tied


def summarize(groups):
    totals, cells = Counter(), Counter()
    comparisons = {(x, y): dict(equal=0, left_strictly_finer=0, right_strictly_finer=0, incomparable=0)
                   for x, y in combinations(FEATURES, 2)}
    n = ceiling = 0
    for rows in groups.values():
        n += len(rows)
        require(sum(row[0] for row in rows) == 5 * len(rows), "unbalanced context")
        ceiling += sum(max(a, 10 - a) for a, _, _ in rows)
        relations = {}
        for i, name in enumerate(FEATURES):
            score, size, relations[name] = partition(rows, i)
            totals[name] += score
            cells[name] += size
        for (x, y), counts in comparisons.items():
            left, right = relations[x], relations[y]
            which = ("equal" if left == right else "left_strictly_finer" if left < right
                     else "right_strictly_finer" if left > right else "incomparable")
            counts[which] += 1
    return dict(contexts=len(groups), rows=n, total_tenths=10*n, context_only_tenths=5*n,
                full_evidence_tenths=ceiling, best_tenths=totals, cells=cells,
                partition_contexts={f"{x}_vs_{y}": v for (x, y), v in comparisons.items()})


def recount():
    reports = {}
    matched = None
    for wave, (model, _) in PROFILES.items():
        groups, roster = panel(receipts(wave))
        require(matched is None or matched == roster, "unmatched profile prompts")
        matched = roster
        reports[wave] = dict(model=model, views={v: summarize(groups[v]) for v in VIEWS})
    return reports


if __name__ == "__main__":
    print(json.dumps(recount(), indent=2))
