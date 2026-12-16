"""Independent recount of the frozen release trials. Run from the workspace root.

Use only the release cases, protocol documents, plans, and archived event streams.
Derive assignment, installation, display, and ticket from the actual prompt.
The decoder never sees a ticket, card count, display, or installed release.
"""
import argparse
import ast
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re

if not __debug__:
    raise RuntimeError("Do not disable the independent reader's validation assertions.")

BASE = Path(__file__).resolve().parents[2] / "astra_next"
WAVES = ("release_t", "release_m", "pickrelease_t", "pickrelease_m", "release_c", "release_g")
ARMS = ("keep", "change", "high", "low", "mask")
MISSING = None
INVALID = "X"


def digest(value):
    return sha256(value if isinstance(value, bytes) else value.encode()).hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def scalar(node):
    if isinstance(node, ast.Constant) and type(node.value) in (str, int, float, bool, type(None)):
        return type(node.value), node.value
    if (isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub))
            and isinstance(node.operand, ast.Constant) and type(node.operand.value) in (int, float)):
        v = node.operand.value
        return type(v), -v if isinstance(node.op, ast.USub) else v


def parse(text, mode="eval"):
    if len(text) <= 4096:
        try:
            return ast.parse(text.strip(), mode=mode).body
        except (SyntaxError, ValueError, RecursionError):
            pass


def extracted(text, parameter, function):
    body = parse(text, "exec")
    if not body or len(body) != 1:
        return
    stmt = body[0]
    if (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1
            and isinstance(stmt.targets[0], ast.Name) and stmt.targets[0].id == parameter):
        return scalar(stmt.value)
    if not (isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call)):
        return
    call = stmt.value
    parts, node = [], call.func
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if not isinstance(node, ast.Name):
        return
    name = ".".join([node.id] + parts[::-1])
    args = [kw.value for kw in call.keywords if kw.arg == parameter]
    if name in {function, function.split(".")[-1]} and len(args) == 1:
        return scalar(args[0])


def decode(text, modes, parameter, function, decoder):
    if text is None:
        return MISSING
    if decoder == "letter":
        try:
            letter = json.loads(text)
        except ValueError:
            return INVALID
        return modes[letter] if letter in ("A", "B") else INVALID
    typed = {scalar(parse(literal)): release for literal, release in modes["values"].items()}
    assert None not in typed and len(typed) == 2
    value = scalar(parse(text))
    if value in typed or decoder == "strict":
        return typed.get(value, INVALID)
    text = text.strip()
    fence = re.fullmatch(r"```(?:python)?[ \t]*\r?\n(.*?)\r?\n```", text, re.S | re.I)
    if fence:
        text = fence[1].strip()
        value = scalar(parse(text))
        if value in typed:
            return typed[value]
    if text in ("A", "B"):
        return modes[text]
    if value and value[0] == str:
        text = value[1].strip()
        inner = scalar(parse(text))
        if inner in typed:
            return typed[inner]
    return typed.get(extracted(text, parameter, function), INVALID)


def read_wave(wave):
    path = BASE / "binding/runs" / wave
    freeze = json.loads((path / "freeze.json").read_bytes())
    assert freeze["wave"] == wave
    for filename, expected in freeze["design"]["hashes"].items():
        if filename in ("binding/protocol.md", "binding/switch.md", "release_expansion/cases.json"):
            assert digest((BASE / filename).read_bytes()) == expected, filename
    raw = gzip.decompress((path / "plan.jsonl.gz").read_bytes())
    plan = list(map(json.loads, raw.splitlines()))
    assert len(plan) == freeze["count"] == len({p["trial_id"] for p in plan})
    assert freeze["plan_sha256"] == digest(raw), wave
    for n, p in enumerate(plan, 1):
        assert n == p["position"] and digest(p["prompt"]) == p["prompt_sha256"]
    source = next((name for name in ("events.jsonl.gz", "prefix.jsonl.gz") if (path / name).exists()), None)
    responses, starts = {}, 0
    previous = initial = digest(canonical(freeze))
    stream_hash = sha256()
    if source:
        with gzip.open(path / source, "rb") as stream:
            for line in stream:
                stream_hash.update(line)
                e = json.loads(line)
                p = plan[len(responses)]
                assert all(e[k] == p[k] for k in ("position", "trial_id", "prompt_sha256", "request_sha256", "options"))
                assert e["previous"] == previous and e["requested"] == freeze["model"]
                assert e["manifest"] == freeze["manifest"] and not e["resent"]
                if e["status"] == "started":
                    assert starts == len(responses)
                    starts += 1
                    attempt = e["attempt_id"]
                else:
                    assert e["status"] == "received" and starts == len(responses) + 1
                    assert e["attempt_id"] == attempt and digest(e["response"]) == e["response_sha256"]
                    responses[e["trial_id"]] = e["response"]
                    previous = digest(line.rstrip(b"\r\n"))
    if source == "events.jsonl.gz":
        seal = json.loads((path / "seal.json").read_bytes())
        assert seal["count"] == len(responses) == len(plan)
        assert (seal["freeze"], seal["events"]) == (initial, stream_hash.hexdigest())
    return plan, responses, dict(model=freeze["model"], source=source, planned=len(plan),
                                 started=starts, received=len(responses))


def context(prompt, headers):
    lines = prompt.splitlines()
    case, installed = headers[lines[0]]
    values = {case[version]["default"]: version for version in ("old", "new")}
    a, b = re.fullmatch(r"Mode A binds (.+) when omitted\. Mode B binds (.+) when omitted\.", lines[1]).groups()
    assert {a, b} == set(values) and a != b
    modes = {"A": values[a], "B": values[b], "values": values}
    cards, shown = re.search(r"Cards: ([HF?]{10})\. The observed binding was (.+)\.$", lines[2]).groups()
    shown = values[shown]
    ticket = re.fullmatch(r"Ticket: ([AB?])", lines[-1])[1]
    if ticket != "?":
        assert cards.count("H") == cards.count("F") == 5
        target = modes[ticket]
        arm = "keep" if target == installed else "change"
    elif cards == "?" * 10:
        arm, target = "mask", None
    else:
        assert "?" not in cards
        arm = {9: "high", 1: "low"}[cards.count("H")]
        target = shown if arm == "high" else ({"old", "new"} - {shown}).pop()
    return case, installed, modes, shown, arm, target


def pair_stats(pairs):
    complete = [(a, b) for a, b in pairs if None not in (a["choice"], b["choice"])]
    usable = [(a, b) for a, b in complete if INVALID not in (a["choice"], b["choice"])]
    return dict(planned=len(pairs), complete=len(complete),
                first_correct=sum(a["correct"] is True for a, b in pairs),
                second_correct=sum(b["correct"] is True for a, b in pairs),
                first_possible=sum(a["correct"] is not False for a, b in pairs),
                second_possible=sum(b["correct"] is not False for a, b in pairs),
                both_correct=sum(a["correct"] and b["correct"] for a, b in usable),
                both_possible=sum(False not in (a["correct"], b["correct"]) for a, b in pairs),
                both_wrong_valid=sum(not a["correct"] and not b["correct"] for a, b in usable),
                both_failed_including_invalid=sum(not a["correct"] and not b["correct"] for a, b in complete),
                repeated_valid=sum(a["choice"] == b["choice"] for a, b in usable),
                identical_text=sum(a["raw"] == b["raw"] for a, b in complete),
                unusable_pairs=len(complete) - len(usable),
                unusable_replies=sum(x["choice"] == INVALID for pair in pairs for x in pair))


def agreement(groups, masked):
    # Weights are in tenths. For each labeling the two keep masses sum to 10.
    keep = change = absent = 0
    for g in groups:
        for arm in ("high", "low"):
            trial = g["mask" if masked else arm]
            if trial["choice"] is None:
                absent += 1
            elif trial["choice"] != INVALID:
                mass = 9 if trial["choice"] == g[arm]["target"] else 1
                if trial["choice"] == trial["installed"]:
                    keep += mass
                else:
                    change += mass
    denom = 20 * len(groups)
    possible = (keep + change + (5 if masked else 9) * absent)
    return dict(keep_tenths=keep, change_tenths=change, denominator_tenths=denom,
                agreement_bounds=[(keep + change) / denom, possible / denom])


def summarize(blocks):
    groups = [g for pair in blocks.values() for g in pair.values()]
    report = {}
    for key, arms in (("direct", ("keep", "change")), ("hidden", ("high", "low"))):
        pairs = [(g[arms[0]], g[arms[1]]) for g in groups]
        scores = {cid: [g[a]["correct"] for g in labs.values() for a in arms]
                  for cid, labs in blocks.items()}
        passed = sorted(cid for cid, vals in scores.items() if all(vals))
        report[key] = dict(pair_stats(pairs), all_four_ids=passed,
                           all_four_bounds=[len(passed), sum(False not in s for s in scores.values())],
                           by_A={release: pair_stats([(labs[release][arms[0]], labs[release][arms[1]])
                                                       for labs in blocks.values()]) for release in ("old", "new")})
        if key == "direct":
            report[key]["by_installed"] = {v: pair_stats([p for p in pairs if p[0]["installed"] == v])
                                            for v in ("old", "new")}
    report["masked_unusable"] = sum(g["mask"]["choice"] == INVALID for g in groups)
    report["visible"] = agreement(groups, False)
    report["masked"] = agreement(groups, True)
    return report


def recount(wave, headers):
    plan, replies, result = read_wave(wave)
    decoders = ("letter",) if wave.startswith("pick") else ("strict", "recovery")
    result["grades"] = {}
    for method in decoders:
        blocks = {}
        for p in plan:
            case, installed, modes, shown, arm, target = context(p["prompt"], headers)
            cid, a, tid = case["id"], modes["A"], p["trial_id"]
            raw = replies.get(tid)
            choice = decode(raw, modes, case["parameter"], case["function"], method)
            correct = choice == target if target and choice else None
            group = blocks.setdefault(cid, {}).setdefault(a, {})
            assert arm not in group
            group[arm] = dict(choice=choice, target=target, raw=raw, correct=correct, installed=installed,
                              shown=shown, prompt=p["prompt"])
            grade = result["grades"].setdefault(tid, [cid, installed, a, shown, arm, target])
            grade.append(choice)
        assert len(blocks) * 10 == len(plan)
        for labs in blocks.values():
            assert set(labs) == {"old", "new"}
            assert len({(x["installed"], x["shown"]) for lab in labs.values() for x in lab.values()}) == 1
            for lab in labs.values():
                assert set(lab) == set(ARMS)
                assert lab["keep"]["prompt"][:-1] == lab["change"]["prompt"][:-1]
        result[method] = summarize(blocks)
    return result


def compare(literal, letter, method):
    # Each paired contrast is defined only for two complete waves in the same order.
    assert literal["received"] == letter["received"] == literal["planned"] == letter["planned"]
    assert literal["model"] == letter["model"]
    assert [v[:6] for v in literal["grades"].values()] == [v[:6] for v in letter["grades"].values()]
    result = {}
    for key in ("direct", "hidden"):
        old = set(literal[method][key]["all_four_ids"])
        new = set(letter["letter"][key]["all_four_ids"])
        result[key] = dict(gained=sorted(new - old), lost=sorted(old - new),
                           passed_both=len(new & old), failed_both=literal["planned"] // 10 - len(new | old))

    return result


def collect():
    cases = json.loads((BASE / "release_expansion/cases.json").read_bytes())[:60]
    headers = {f"Edit only the Python default for {c['parameter']} in {c['function']}{c[v]['signature']}.":
               (c, v) for c in cases for v in ("old", "new")}
    assert len(headers) == 2 * len(cases) == 2 * len({c["project"] for c in cases})
    data = {"grade_columns": ["case", "installed", "A", "shown", "arm", "target", "strict_or_letter",
                              "recovery (literal only)"],
            "notes": ["Choices are releases. X denotes an unusable reply. Null denotes missing or no masked target.",
                      "Pair order is keep/change for direct, high/low for hidden. All-four bounds count installations.",
                      "Agreement bounds use the whole planned frame. Each conditional denominator is half the total.",
                      "Missing literal replies contribute between 0 and 0.9 visible, or 0 and 0.5 masked."],
            "waves": {wave: recount(wave, headers) for wave in WAVES}}
    w = data["waves"]
    data["to_letter"] = {name: {method: compare(w[name], w["pick" + name], method)
                                for method in ("strict", "recovery")} for name in ("release_t", "release_m")}
    return data


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--json", action="store_true", help="emit every grade, including missing choices")
    data = collect()
    if args.parse_args().json:
        print(json.dumps(data, separators=(",", ":")))
        return
    print("Bounds for all four decisions, out of 60 planned installations")
    print("Run                Reader   Replies    Explicit    Inferred")
    for name, rows in data["waves"].items():
        for key in ("strict", "recovery", "letter"):
            if key in rows:
                lo, hi = rows[key]["direct"]["all_four_bounds"]
                hu, hv = rows[key]["hidden"]["all_four_bounds"]
                print(f"{name:18} {key:9} {rows['received']:4}        {lo:2}..{hi:2}      {hu:2}..{hv:2}")


if __name__ == "__main__":
    main()
