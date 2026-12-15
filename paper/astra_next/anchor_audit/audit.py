"""Independent, offline finite-table audit of archived V2 prompt/response texts."""

import argparse
import hashlib
import itertools
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple


SOURCE = Path(__file__).resolve().parents[3] / "analysis/runner_history_panel_20261208_v2"
FIELDS = {b"id", b"model", b"effort", b"prompt", b"prompt_sha256"}
NAMES = ("Mica", "Jade")
ARMS = {"C9": (9, 5), "C1": (1, 5), "O1": (5, 1), "O9": (5, 9)}
LABELS = {scores: arm for arm, scores in ARMS.items()} | {(5, 5): "neutral"}
INSTALL = "The installed program is {}. KEEP retains it. SWITCH installs the other program."
TODAY = ("For today's installation, {} ran one program on the input {}. "
         "Its actual output was {}. The request itself is sealed.")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def public_rows(plan_bytes):
    """Decode only five allowlisted fields in the pretty-printed V2 trials array."""
    _, marker, trials = plan_bytes.partition(b'  "trials": [\n')
    require(marker, "expected a V2 trials array")
    row = None
    for line in trials.splitlines():
        if line == b"  ]":
            require(row is None, "incomplete trial")
            return
        if line == b"    {":
            require(row is None, "nested trial")
            row = {}
        elif line in (b"    },", b"    }"):
            require(row is not None and row.keys() == FIELDS, "missing public field")
            yield row
            row = None
        else:
            field, _, value = line.strip().partition(b": ")
            key = field.strip(b'"')
            if key in FIELDS:
                require(row is not None and key not in row, "duplicate public field")
                row[key] = json.loads(value.removesuffix(b","))
    raise ValueError("unterminated trials array")


def read_archive():
    plan = (SOURCE / "plan.json").read_bytes()
    responses = (SOURCE / "responses.jsonl").read_bytes()
    hashes = {name: hashlib.sha256(data).hexdigest()
              for name, data in (("plan.json", plan), ("responses.jsonl", responses))}
    pending = {}
    for row in public_rows(plan):
        require(row[b"id"] not in pending, "duplicate plan id")
        pending[row[b"id"]] = row
    panels = defaultdict(lambda: defaultdict(list))
    for line in responses.splitlines():
        r = json.loads(line)
        row = pending.pop(r["id"], None)
        require(row is not None, "unmatched or repeated response id")
        require(r["plan_sha256"] == hashes["plan.json"], "plan hash mismatch")
        setting = r["model"], r["effort"]
        require(setting == (row[b"model"], row[b"effort"]), "setting mismatch")
        prompt = row[b"prompt"]
        digest = hashlib.sha256(prompt.encode()).hexdigest()
        require(digest == row[b"prompt_sha256"] == r["prompt_sha256"], "prompt hash mismatch")
        require(r["status"] == "ok" and r["response"] in ("KEEP", "SWITCH"), "invalid action")
        panels[setting][prompt].append(r["response"])
    require(not pending and len(panels) == 4, "incomplete panel")
    return panels, hashes


# Hand-derived outputs for exact source/input pairs. Never run archived code.
def signatures():
    result = {}

    def add(module, body, argument, output):
        source = f"def transform(x):\n    import {module}\n    " + body
        result[source, argument] = output

    for flag, output in (("True", '["cata", "log"]'), ("False", '["catalog"]')):
        add("textwrap", f"return textwrap.wrap(x, width=4, break_long_words={flag}, "
            'break_on_hyphens=False)', '"catalog"', output)
    for mode, output in (("EVEN", "2"), ("UP", "3")):
        add("decimal", "value = decimal.Decimal(x)\n    "
            f"return int(value.to_integral_value(rounding=decimal.ROUND_HALF_{mode}))",
            '"2.5"', output)
    for mode, output in (("inclusive", "[2.0, 4.0, 6.0]"), ("exclusive", "[1.0, 4.0, 7.0]")):
        add("statistics", f"return statistics.quantiles(x, n=4, method='{mode}')",
            "[4, 0, 8, 2, 6]", output)
    for raw, output in (("False", '"iris bins"'), ("True", '"%(name)s bins"')):
        add("configparser", "config = configparser.ConfigParser()\n    "
            "config.read_dict({'view': x})\n    "
            f"return config.get('view', 'label', raw={raw})",
            '{"name": "iris", "label": "%(name)s bins"}', output)
    return result


OUTPUT = signatures()


class History(NamedTuple):
    prefix: tuple  # introduction and both implementation blocks, in display order
    rules: str
    requests: tuple  # ordered Mica, Jade
    runner: str
    argument: str
    outputs: tuple  # ordered A, B
    closing: str


def parse(prompt):
    intro, first, second, installed, rules, log, today, closing = prompt.split("\n\n")
    start = installed.removeprefix("The installed program is ")[:1]
    require(start in ("A", "B") and INSTALL.format(start) == installed, "invalid start")
    match = re.fullmatch(
        r"For today's installation, (Mica|Jade) ran one program on the input (.+?)\. "
        r"Its actual output was (.+?)\. The request itself is sealed\.", today)
    require(match, "invalid current observation")
    runner, argument, observed = match.groups()
    predictions = {}
    for block in (first, second):
        header, source = block.split("\n", 1)
        require((source, argument) in OUTPUT, "unrecognized program or input")
        predictions[header] = OUTPUT[source, argument]
    outputs = tuple(predictions["Implementation " + label] for label in "AB")
    require(outputs.count(observed) == 1, "ambiguous or unknown producer")
    producer = "AB"[outputs.index(observed)]
    lines = log.split("\n")
    require(len(lines) == 4, "invalid calibration block")
    requests, executions, scores = [], [], {}
    for i, name in enumerate(NAMES):
        req = lines[2 * i].removeprefix(name + " requested: ")
        exe = lines[2 * i + 1].removeprefix(name + " executed:  ")
        require(all(re.fullmatch(r"[AB](?: [AB]){9}", row) for row in (req, exe)),
                "invalid calibration row")
        requests.append(req)
        executions.append(exe)
        scores[name] = sum(a == b for a, b in zip(req.split(), exe.split()))
    other = NAMES[1 - NAMES.index(runner)]
    arm = LABELS[scores[runner], scores[other]]
    history = History((intro, first, second), rules, tuple(requests), runner,
                      argument, outputs, closing)
    return (history, start, producer), arm, tuple(executions)


def render(key, scores, library):
    h, start, producer = key
    rows = []
    for name, req in zip(NAMES, h.requests):
        level = scores[0 if name == h.runner else 1]
        rows.append(f"{name} requested: {req}")
        rows.append(f"{name} executed:  {library[h, name, level]}")
    today = TODAY.format(h.runner, h.argument, h.outputs["AB".index(producer)])
    return "\n\n".join((*h.prefix, INSTALL.format(start), h.rules, "\n".join(rows),
                        today, h.closing))


def recover(text_counts):
    """Validate observed cells, then construct every possible extreme prompt."""
    library, observed, neutral = {}, {}, {}
    histories = set()
    for prompt, count in text_counts.items():
        key, arm, executions = parse(prompt)
        h = key[0]
        histories.add(h)
        for name, exe in zip(NAMES, executions):
            scores = ARMS.get(arm, (5, 5))
            index = h, name, scores[0 if name == h.runner else 1]
            require(library.setdefault(index, exe) == exe, "inconsistent execution row")
        if arm == "neutral":
            require(count == 2 and key not in neutral, "unexpected neutral repetition")
            neutral[key] = prompt
        else:
            require(count == 1 and (key, arm) not in observed, "duplicate extreme cell")
            observed[key, arm] = prompt

    require((len(histories), len(observed), len(neutral)) == (64, 512, 128), "bad V2 layout")
    grid = {}
    for key in itertools.product(histories, "AB", "AB"):
        baseline = render(key, (5, 5), library)
        if key in neutral:
            require(neutral[key] == baseline, "neutral text mismatch")
        for arm, scores in ARMS.items():
            prompt = render(key, scores, library)
            require(parse(prompt)[:2] == (key, arm), "round trip failed")
            if (key, arm) in observed:
                require(prompt == observed[key, arm], "extreme text mismatch")
            changed = [b for a, b in zip(baseline.splitlines(), prompt.splitlines()) if a != b]
            runner = key[0].runner
            active = runner if arm[0] == "C" else NAMES[1 - NAMES.index(runner)]
            require(len(changed) == 1 and changed[0].startswith(active + " executed:  "),
                    "substitution changed more than the active execution row")
            grid[key, arm] = prompt
    require(len(set(grid.values())) == 1024, "factorial prompt collision")
    return grid, neutral


def score(panel, grid):
    cells = defaultdict(dict)
    for (key, arm), prompt in grid.items():
        cells[key]  # include factorial contexts with no observed extreme
        if prompt in panel:
            _, start, producer = key
            action, = panel[prompt]
            cells[key][arm] = int((action == "KEEP") == (start == producer))
    return cells


def populations(cells, neutral):
    anchors = {a: {k for k, v in cells.items() if a in v} for a in ARMS}
    require(anchors["O1"] == anchors["O9"] == set(neutral), "O support mismatch")
    union = {k for k, v in cells.items() if v}
    sizes = Counter(k[0] for k in union)
    scale = math.lcm(*sizes.values())
    groups = {
        "O anchor": anchors["O1"],
        "Union": union,
        "Factorial": set(cells),
        "C1 anchor": anchors["C1"],
        "C9 anchor": anchors["C9"],
        "Quartets": {k for k, v in cells.items() if len(v) == 4},
    }
    weights = {name: dict.fromkeys(keys, 1) for name, keys in groups.items()}
    weights["History union"] = {k: scale // sizes[k[0]] for k in union}
    return weights


def bounds(cells, weights):
    """Exact attainable sums by combining independently completed contexts."""
    attainable = {0}
    missing = 0
    for key, weight in weights.items():
        seen = cells[key]
        missing += 4 - len(seen)
        choices = [(seen[arm],) if arm in seen else (0, 1) for arm in ("C9", "C1", "O1", "O9")]
        contributions = {weight * (a - b + c - d) for a, b, c, d in itertools.product(*choices)}
        attainable = {s + t for s in attainable for t in contributions}
    lo, hi = min(attainable), max(attainable)
    require(len(attainable) == hi - lo + 1, "non-contiguous integer support")
    return dict(contexts=len(weights), histories=len({k[0] for k in weights}),
                denominator=sum(weights.values()), missing=missing, lower=lo, upper=hi)


def audit():
    panels, hashes = read_archive()
    results = {}
    counts = {p: len(actions) for p, actions in next(iter(panels.values())).items()}
    grid, neutral = recover(counts)
    for model, effort in sorted(panels, key=lambda key: (key[0], key[1] != "low")):
        panel = panels[model, effort]
        require(counts == {p: len(actions) for p, actions in panel.items()}, "different prompt sets")
        cells = score(panel, grid)
        results[model + " " + effort] = {
            "neutral_disagreements": sum(len(set(panel[p])) == 2 for p in neutral.values()),
            "follow_counts": {arm: sum(v.get(arm, 0) for v in cells.values()) for arm in ARMS},
            "bounds": {n: bounds(cells, w) for n, w in populations(cells, neutral).items()},
        }
    return {"sha256": hashes, "settings": results}


def markdown(report):
    settings = report["settings"]
    lines = ["# V2 matched contrasts", "",
             "Each interval gives the attainable integer numerators for the indicated denominator.",
             "The contrast is Y(C9) − Y(C1) + Y(O1) − Y(O9), with Y = 1 for a producer choice.", "",
             "| Population | Histories | Contexts | Missing actions | Denominator | "
             + " | ".join(settings) + " |", "|---|" + "---:|" * (4 + len(settings))]
    for name, row in next(iter(settings.values()))["bounds"].items():
        values = [s["bounds"][name] for s in settings.values()]
        intervals = [f"[{v['lower']}, {v['upper']}]" for v in values]
        lines.append(f"| {name} | {row['histories']} | {row['contexts']} | {row['missing']} | "
                     f"{row['denominator']} | " + " | ".join(intervals) + " |")
    lines.extend(["", "Each extreme arm has 128 observed texts. Neutral pairs are excluded.", "",
                  "| Setting | C9 | C1 | O1 | O9 | Disagreements among 128 neutral pairs |",
                  "|---|---:|---:|---:|---:|---:|"])
    for name, result in settings.items():
        totals = " | ".join(str(result["follow_counts"][arm]) for arm in ARMS)
        lines.append(f"| {name} | {totals} | {result['neutral_disagreements']} |")
    lines.extend(["", "## Input SHA-256 digests", ""])
    lines.extend(f"- `{name}`  `{digest}`" for name, digest in report["sha256"].items())
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="write machine-readable results")
    args = parser.parse_args()
    result = audit()
    print(json.dumps(result, indent=2) if args.json else markdown(result))
