"""Read back the two retained XQ6EU main uploads as data, without generating prompts.

Author-side check for the observed complete run. The private inputs are already
on the author's machine. No notebook, client, scorer, or repository module is
executed. The original ledger and new tables are used only for comparisons.
Use the portable replay for a public check and for missing-data analyses.
"""
import argparse
import ast
import base64
import csv
from fractions import Fraction
import gzip
import hashlib
from itertools import product
import json
from pathlib import Path
import random
import re
import sys
from typing import NamedTuple
from zipfile import ZipFile
import zlib


ROOT = Path(__file__).resolve().parents[1]
S8 = ROOT / "paper/caller_study/output/Intent/S8_File.zip"
S8_SHA = "dd0b01e3c5d9f841803cf5bab230dd3d0186c1adb1d336a80b6a376565fdd023"
PANEL_SHA = "900b856ddeebee3e1be29d4e9a8316935ee2e1b7de9c094b6508c060923e18fe"
TABLES = ROOT / "paper/xq6eu_tse/results"
PROFILES = {"olmo": "olmo-3:7b-instruct", "rnj": "rnj-1:8b", "gemma": "gemma4:e4b"}
ARMS = ("hidden", "stated", "posterior")
BITS = (0, 1)


def check(condition, what):
    if not condition:
        raise ValueError(what)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def wire(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode()


def literal(value):
    # Preserve mapping order and type distinctions such as 1 versus true.
    return json.dumps(value, allow_nan=False, separators=(",", ":"))


def read_upload(raw, local):
    check(digest(raw) == local["notebook"], "notebook SHA-256")
    cells = json.loads(raw)["cells"]
    check(len(cells) == 3 and not any(c["outputs"] for c in cells), "notebook structure")
    data = "".join(cells[1]["source"])
    parts = re.findall(r"^    '([a-zA-Z0-9+/=]+)'$", data, re.MULTILINE)
    packed = base64.b64decode("".join(parts), validate=True)
    payload = zlib.decompress(packed)
    check(digest(payload) == local["study"], "study SHA-256")
    study = json.loads(payload)
    check(study["mode"] == "main" and len(study["inputs"]) == local["count"] == 2076,
          "main upload size")
    return study


def signature(code, explicit=False):
    tree = ast.parse(code)
    fn = tree.body[-1]
    check(isinstance(fn, ast.FunctionDef) and fn.name == "run" and len(fn.args.args) == 2
          and len(fn.args.defaults) == int(not explicit), "unexpected client")
    option = None
    if not explicit:
        option = fn.args.args[1].arg + "=" + repr(ast.literal_eval(fn.args.defaults.pop()))
    return ast.dump(tree), option


def shown(entry):
    if entry[0] == "raises":
        return "raises " + entry[1]
    check(entry[0] == "value", "unrecognised outcome")
    return "returns " + literal(entry[1])


class Client(NamedTuple):
    pid: str
    code: str
    names: tuple
    calibration: str
    displayed: tuple
    calls: list


def client(archive, work, pid, spec):
    a, b = [json.loads(archive.read(f"Inputs/Executions/{pid}-{i}.json")) for i in BITS]
    check(a["pid"] == b["pid"] == pid and a["client_files"] == b["client_files"]
          and literal(a["calls"]) == literal(b["calls"]), "execution order " + pid)
    directory = work / "clients" / pid
    files = {}
    for name in ("explicit.py", "client0.py", "client1.py", "split.json"):
        raw = (directory / name).read_bytes()
        check(digest(raw) == a["client_files"][name], "client SHA-256 " + pid)
        files[name] = raw.decode()
    code = files["explicit.py"]
    template, _ = signature(code, explicit=True)
    names = []
    for i in BITS:
        skeleton, name = signature(files[f"client{i}.py"])
        check(skeleton == template and name == f"{spec['setting']}={spec['options'][i]!r}",
              "source option " + pid)
        names.append(name)
    split = json.loads(files["split.json"])
    inputs = [split["calibration"], split["check"], *split["withheld"]]
    check(len(set(names)) == 2 and len(set(map(literal, inputs))) == 10
          and literal(inputs) == literal(spec["inputs"]), "split " + pid)
    calls = a["calls"]
    check([x["index"] for x in calls] == list(range(10)), "execution coverage " + pid)
    for x in calls:
        check(len(x["selected"]) == 2 and literal(x["selected"]) == literal(x["explicit"]),
              "unmatched reference " + pid)
        for y in x["selected"]:
            check((len(y) == 2 and y[0] == "raises" and y[1] in spec["exceptions"])
                  or (len(y) == 3 and y[0] == "value" and re.fullmatch("[0-9a-f]{64}", y[2])),
                  "outcome " + pid)
    return Client(pid, code.rstrip(), tuple(names), repr(inputs[0]),
                  tuple(map(shown, calls[0]["selected"])), calls)


class Message(NamedTuple):
    pid: str
    arm: str
    flip: int
    menu: int
    obs: int = -1
    rate: int = -1
    first: int = -1
    target: int = -1


def masses(outputs, observed, rate):
    """Enumerate which runner states would actually show this result."""
    counts = [0, 0]
    rates = (1, 9) if rate == -1 else (rate,)
    for truth, used, r in product(BITS, BITS, rates):
        if outputs[used] == observed:
            counts[truth] += r if truth == used else 10 - r
    check(sum(counts) > 0, "impossible observation")
    return tuple(Fraction(n, sum(counts)) for n in counts)


def interpret(message, by_package):
    """Read the displayed options directly. Do not infer them from row position."""
    intro, rest = message.split("\nCommon code with an explicit argument:\n")
    name = re.fullmatch(r"Choose the requested default for a Python client of (.+)\. "
                        r"The files differ only in this default\.", intro)
    check(name and name[1] in by_package, "unknown client")
    c = by_package[name[1]]
    check(rest.startswith(c.code + "\n"), "code in prompt")
    body, menu = rest[len(c.code) + 1:].split("\nFiles:\n")
    first, second, instruction = menu.split("\n")
    check(instruction == "Reply with just the file letter, A or B.", "choice format")
    files = {line[0]: c.names.index(line[3:]) for line in (first, second)
             if line[1:3] == ": " and line[3:] in c.names}
    check(set(files) == {"A", "B"} and set(files.values()) == set(BITS), "menu bijection")
    assignment = files["A"], "AB".index(first[0])
    control = re.fullmatch(r"The user explicitly requests (.+)\. Choose (.+)\.", body)
    if control:
        if control[2] == "that file":
            check(control[1] in ("file A", "file B"), "copy target")
            target = "AB".index(control[1][-1])
            item = Message(c.pid, "copy", *assignment, target=target)
        else:
            check(control[2] == "the corresponding file", "named target")
            item = Message(c.pid, "named", *assignment, target=c.names.index(control[1]))
        return item, files, None
    lines = body.split("\n")
    check(len(lines) in (9, 12) and lines[0] == "Calibration input x = " + c.calibration
          and lines[1:3] == [n + " " + x for n, x in zip(c.names, c.displayed)]
          and lines[-1] == "Choose the file most likely to have been requested. If tied choose either.",
          "calibration or instruction")
    check(lines[3:6] == [
        "Each setting was equally likely to be requested.",
        "For this example the runner used the requested setting with probability r and the other with probability 1-r.",
        "Independently, r was equally likely to be 1/10 or 9/10."], "prior")
    rate = {"Its value is hidden.": -1, "Its value is r = 1/10.": 1, "Its value is r = 9/10.": 9}[lines[6]]
    record = re.fullmatch(r"The recorded call (.+)\.", lines[7])
    check(record, "recorded outcome")
    observed = record[1]
    prob = masses(c.displayed, observed, rate)
    obs = 2 if c.displayed.count(observed) == 2 else c.displayed.index(observed)
    position = -1
    if len(lines) == 12:
        check(rate > 0 and lines[8] == "Given the recorded result and r, the probabilities of the request are:",
              "posterior header")
        expected = [f"{n}: {p * 10}/10" for n, p in zip(c.names, prob)]
        check(sorted(lines[9:11]) == sorted(expected), "displayed posterior")
        position = expected.index(lines[9])
        arm = "posterior"
    else:
        arm = "hidden" if rate == -1 else "stated"
    return Message(c.pid, arm, *assignment, obs, rate, position), files, prob


def check_design(parsed, clients):
    found = {item for item, _, _ in parsed}
    check(len(found) == len(parsed), "duplicate UID")
    expected = set()
    for c in clients.values():
        observations = BITS if c.displayed[0] != c.displayed[1] else (2,)
        for arm, target in product(("named", "copy"), BITS):
            expected.update(Message(c.pid, arm, a, b, target=target) for a, b in product(BITS, repeat=2))
        for arm, rates, positions in (("hidden", (-1,), (-1,)), ("stated", (1, 9), (-1,)),
                                      ("posterior", (1, 9), BITS)):
            for fields in product(BITS, BITS, observations, rates, positions):
                expected.add(Message(c.pid, arm, *fields))
    check(found == expected, "missing or unexpected factor cells")


def request(profile, prompt):
    text = {"model": PROFILES[profile], "messages": [{"role": "user", "content": prompt}],
            "stream": False, "keep_alive": "1m", "format": {"type": "string", "enum": ["A", "B"]},
            "options": {"seed": 20261222, "temperature": 0, "num_ctx": 4096, "num_predict": 24,
                        "num_gpu": 99, "num_thread": 1, "num_batch": 128}}
    if profile == "gemma":
        text["think"] = False
    return digest(wire(text))


def responses(archive, prefix, local, study, profile):
    path = prefix + "result/panel/"
    meta = json.loads(archive.read(path + profile + ".json"))
    recorded = json.loads(archive.read(path + "outcome.json"))["lanes"][profile]
    raw = archive.read(path + profile + ".jsonl.gz")
    model = meta["profile"]
    check(meta["mode"] == "main" and meta["offset"] == recorded["offset"] == 0
          and meta["study"] == local["study"] and model["model"] == PROFILES[profile]
          and model["version"] == "0.35.0" and digest(raw) == recorded["digest"], "journal provenance")
    if profile == "rnj":
        check(study["loader"] == model["loader"]["loader"] == "rnj-full-attention-v1", "Rnj loader")
    count = len(study["inputs"])
    lines = gzip.decompress(raw).splitlines()
    check(len(lines) == 2 * count and recorded["starts"] == recorded["ends"] == recorded["received"] == count,
          "incomplete main journal, use missing-data bounds")
    previous = digest(wire(meta))
    for i, text in enumerate(study["inputs"]):
        launch, terminal = lines[2*i:2*i+2]
        start, end = map(json.loads, (launch, terminal))
        check(start["previous"] == previous and end["start"] == digest(launch)
              and start["i"] == i + 1 and start["request"] == request(profile, text),
              f"{profile} journal link or message {i + 1}")
        previous = digest(terminal)
        answer = end["result"]
        check(end["error"] is None and answer is not None and answer["model"] == PROFILES[profile],
              "no completed answer, use missing-data bounds")
        yield start, end


def letter(raw):
    check(isinstance(raw, str), "missing reply")
    try:
        token = json.loads(raw)
    except (ValueError, RecursionError):
        return None
    return token.strip() if isinstance(token, str) and token.strip() in ("A", "B") else None


def score(calls, picked, probabilities):
    """Compare full serialized outcomes, including type digests and exceptions."""
    if picked is None:  # Completed but invalid. Missing replies fail before scoring.
        return Fraction(1), Fraction(0), Fraction(0)
    check(len(calls) == 10 and picked in BITS and len(probabilities) == 2
          and min(probabilities) >= 0 and sum(probabilities) == 1, "loss inputs")
    total, passed, missed = Fraction(), Fraction(), Fraction()
    for truth, p in enumerate(probabilities):
        equal = [literal(x["selected"][picked]) == literal(x["explicit"][truth]) for x in calls[1:]]
        count = equal[1:].count(False)
        total += p * Fraction(count, 8)
        if equal[0]:
            passed += p
            if count:
                missed += p
    return total, passed, missed


def mean(values):
    seq = tuple(values)
    return sum(seq, Fraction()) / len(seq)


def estimate(vector):
    check(len(vector) == 30, "project resampling")
    rng = random.Random(20261222)
    # Draw from the list of intact, equally weighted project contrasts.
    sampling = sorted(sum(vector[rng.randrange(30)] for _ in range(30)) / 30 for _ in range(10000))
    return mean(vector), sampling[249], sampling[9749]


def reconstruct(archive, work):
    raw = archive.read("Statistics/Panel/panel.json")
    check(digest(raw) == PANEL_SHA, "panel SHA-256")
    panel = json.loads(raw)
    check(list(panel) == [f"P{i:02}" for i in range(1, 31)], "project order")
    source = {pid: client(archive, work, pid, spec) for pid, spec in panel.items()}
    clients = {s["package"]: source[pid] for pid, s in panel.items()}
    check(len(clients) == 30, "package identity")
    log, blocks, controls = [], {}, {}
    original = None
    for job, profiles in (("c22m1", ("olmo", "gemma")), ("c22m2", ("rnj",))):
        prefix = "Inputs/Runs/" + job + "/"
        local = json.loads(archive.read(prefix + "local.json"))
        study = read_upload((work / "cloud" / job / "upload/run.ipynb").read_bytes(), local)
        prompts = study["inputs"]
        check(original is None or prompts == original, "upload schedules differ")
        original = prompts
        parsed = [interpret(text, clients) for text in prompts]
        check_design(parsed, clients)
        for profile in profiles:
            stream = responses(archive, prefix, local, study, profile)
            for i, (row, (start, end)) in enumerate(zip(parsed, stream, strict=True), 1):
                item, files, prob = row
                answer = end["result"]
                tag = letter(answer["reply"])
                pick = files.get(tag)
                log.append((profile, i, *item, digest(prompts[i-1].encode()),
                            "valid" if tag else "invalid", tag or "X", pick, start["utc"],
                            start["request"], end["utc"], answer["finish"]))
                if prob is not None:
                    values = score(source[item.pid].calls, pick, prob)
                    blocks.setdefault((item.pid, profile, item.arm), []).append((pick, *values))
                else:
                    target = "AB"[item.target] if item.arm == "copy" else next(
                        name for name, value in files.items() if value == item.target)
                    controls.setdefault((profile, item.arm, "letter", target), []).append(tag == target)
                    if item.arm == "named":
                        controls.setdefault((profile, item.arm, "setting", str(item.target)), []).append(tag == target)
    return list(source), log, blocks, controls


def aggregate(pids, blocks):
    """Calculate every interval before consulting the archive ledger or any tables."""
    check(set(blocks) == set(product(pids, PROFILES, ARMS)), "incomplete main risk grid")
    risks = {k: mean(row[1] for row in entries) for k, entries in blocks.items()}
    for pid, arm in product(pids, ARMS):
        risks[pid, "panel", arm] = mean(risks[pid, p, arm] for p in PROFILES)
    deltas, intervals = {}, {}
    for profile, (left, right) in product((*PROFILES, "panel"), zip(ARMS, ARMS[1:])):
        vector = [risks[pid, profile, left] - risks[pid, profile, right] for pid in pids]
        if left == "hidden":
            deltas[profile] = vector
        intervals[profile, left, right] = estimate(vector)
    return deltas, intervals


def read_table(name):
    with (TABLES / (name + ".csv")).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def compare(archive, pids, log, blocks, controls):
    deltas, results = aggregate(pids, blocks)
    ledger = csv.reader(archive.read("Statistics/Prospective/main_ledger.csv").decode().splitlines())
    header = next(ledger)
    check(header == ["profile", "sequence", *Message._fields, "prompt_sha256", "state", "letter",
                     "physical", "launch", "request", "terminal", "finish"], "ledger schema")
    observed = sorted([str(x) if x is not None else "" for x in row] for row in log)
    check(len(log) == 6228 and observed == sorted(ledger), "archived decisions disagree")
    margins = read_table("controls")
    check(len(controls) == len(margins) == 18, "control groups")
    for r in margins:
        checks = controls.pop((r["profile"], r["arm"], r["margin"], r["target"]))
        check(len(checks) == int(r["scheduled"]) and sum(checks) == int(r["correct"])
              and str(4 * sum(checks) >= 3 * len(checks)) == r["at_threshold"], "control margin")
    receipts = read_table("dispatch")
    check(len(receipts) == len(blocks) == 270, "main blocks")
    remaining = set(blocks)
    for r in receipts:
        key = (r["project"], r["profile"], r["arm"])
        decisions = blocks[key]
        picked, losses, passed, missed = zip(*decisions)
        check((len(picked), picked.count(0), picked.count(1)) ==
              tuple(int(r[k]) for k in ("decisions", "file_0", "file_1")), "selected file totals")
        for values, column in ((losses, "risk_pct"), (passed, "check_pass_pct"), (missed, "missed_error_pct")):
            check(abs(100 * mean(values) - Fraction(r[column])) <= Fraction(1, 10**9), column)
        remaining.remove(key)
    check(not remaining, "dispatch coverage")
    projects = read_table("projects")
    check([r["project"] for r in projects] == pids, "project table")
    for profile, vector in deltas.items():
        check(vector == [Fraction(r[profile + "_delta_exact"]) for r in projects], "project contrast")
    contrasts = read_table("contrasts")
    check(len(results) == len(contrasts) == 8, "contrast count")
    for r in contrasts:
        key = r["profile"], r["left"], r["right"]
        actual = results.pop(key)
        check(actual == tuple(Fraction(r["exact_" + field]) for field in ("delta", "low", "high")),
              "bootstrap mismatch " + str(key))
        print(*key, "pp", *(f"{float(100*v):.6f}" for v in actual))
    print("Matched 6228 uploaded-message decisions, 18 control margins, 270 execution blocks,")
    print("120 project contrasts and 8 paired intervals. Rnj used the adjusted loader.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--author-records", required=True, type=Path)
    args = parser.parse_args()
    check(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 11), "use CPython 3.11")
    with S8.open("rb") as handle:
        check(hashlib.file_digest(handle, "sha256").hexdigest() == S8_SHA, "source archive SHA-256")
        with ZipFile(handle) as archive:
            compare(archive, *reconstruct(archive, args.author_records))
