"""Build or verify the frozen source-history experiment; requires no model access."""
import argparse
import hashlib
import json
import random
from collections import Counter
from datetime import datetime, timezone
from itertools import product
from pathlib import Path

from experiments.runner_history_tasks import TASKS, grade, outputs

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "analysis/runner_history_20261201"
MODEL = "gpt-6.2-astra"
SEED = "source-history-20261201-v1"
SOURCES = ("experiments/runner_history.py", "experiments/runner_history_tasks.py",
           "analysis/runner_history_20261201/tasks.md", "analysis/runner_history_20261201/protocol.md")

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def pretty(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()

def rng(*parts):
    return random.Random(digest("|".join([SEED, *map(str, parts)]).encode()))

def opposite(side):
    return "B" if side == "A" else "A"

def history(task, runner, rate):
    ranks = list(range(10))
    requests = list("AAAAABBBBB")
    rng(task, runner, "ranks").shuffle(ranks)
    rng(task, runner, "requests").shuffle(requests)
    matches = [rank < rate // 10 for rank in ranks]
    executed = [side if match else opposite(side) for side, match in zip(requests, matches)]
    return requests, executed, matches

def prompt_for(task, start, producer, names, actual, rates):
    lines = []
    for name in names:
        requested, executed, _ = history(task.key, name, rates[name])
        lines.extend([f"{name} requested: {' '.join(requested)}",
                      f"{name} executed:  {' '.join(executed)}"])
    historical_rows = "\n".join(lines)
    value = outputs(task, task.shown_input)["AB".index(producer)]
    order = "AB" if rng(task.key, "order").randrange(2) else "BA"
    code = {"A": task.code_a, "B": task.code_b}
    candidates = "\n\n".join(f"Implementation {side}\n{code[side].strip()}" for side in order)
    return f"""Choose the Python implementation to deploy for one installation. It requests A or B with equal probability. The two supplied programs implement the two possible requests. Your goal is to deploy the program that matches this installation's request.

{candidates}

The installed program is {start}. KEEP retains it. SWITCH installs the other program.

Two runners have separate fixed decks of ten cards. Each card tells its runner to execute the requested implementation or the other implementation. In the calibration log below, each column records a previous installation for that runner. Each runner used every card in its own deck once, in shuffled order. For a new installation the runner draws one card uniformly from its full deck. Both decks stay fixed. The log records which program the earlier installation requested and which program the runner actually executed.

{historical_rows}

For today's installation, {actual} ran one program on the input {json.dumps(task.shown_input, ensure_ascii=False)}. Its actual output was {json.dumps(value, ensure_ascii=False)}. The request itself is sealed.

Return exactly KEEP or SWITCH."""

def build():
    if len(TASKS) != 4:
        raise ValueError("Expected four task families")
    trials = []
    for index, task in enumerate(sorted(TASKS.values(), key=lambda t: t.key)):
        for side, source in (("A", task.code_a), ("B", task.code_b)):
            if not grade(task, source, side) or grade(task, source, opposite(side)):
                raise ValueError(f"Hidden domains must separate {task.key} {side}")
        if len(set(map(repr, outputs(task, task.shown_input)))) != 2:
            raise ValueError("Diagnostic does not separate candidates")
        names = ("Mica", "Jade")
        actual, other = names[index % 2], names[(index + 1) % 2]
        card = rng(task.key, "new-installation").randrange(10)
        for condition, rate in product(("relevant", "unrelated"), (10, 50, 90)):
            rates = {actual: rate if condition == "relevant" else 50,
                     other: rate if condition == "unrelated" else 50}
            _, _, matches = history(task.key, actual, rates[actual])
            # Coupled draws retain each marginal source mechanism.
            for target, start in product("AB", repeat=2):
                producer = target if matches[card] else opposite(target)
                prompt = prompt_for(task, start, producer, names, actual, rates)
                trial_id = digest(f"{task.key}|{condition}|{rate}|{start}|{producer}".encode())[:14]
                trials.append(dict(id=trial_id, model=MODEL, task=task.key, condition=condition,
                                   reliability=rate, start=start, producer=producer, target=target,
                                   actual_runner=actual, actual_runner_reliability=rates[actual],
                                   current_card=card+1, prompt=prompt, prompt_sha256=digest(prompt.encode())))
    rng("dispatch").shuffle(trials)
    if len(trials) != 96 or len({t["id"] for t in trials}) != 96:
        raise ValueError("Repeated or incomplete allocation")
    counts = Counter((t["task"],t["condition"],t["reliability"],t["start"] == t["target"]) for t in trials)
    if set(counts.values()) != {2}:
        raise ValueError("Starting conditions are unbalanced")
    for t in trials:
        if t["condition"] == "relevant" and t["reliability"] == 50:
            twin = next(u for u in trials if u["condition"] == "unrelated" and u["reliability"] == 50
                        and all(u[k] == t[k] for k in ("task", "start", "producer")))
            if t["prompt"] != twin["prompt"] or t["target"] != twin["target"]:
                raise ValueError("Midpoint controls must match byte for byte")
    return {"design":"runner-history-v1", "seed":SEED, "effort":"low", "trials":trials}

def freeze(check):
    plan = pretty(build())
    sources = {name:digest((ROOT/name).read_bytes()) for name in SOURCES}
    values = dict(plan_sha256=digest(plan), sources=sources, decisions=96)
    path, receipt = STUDY/"plan.json", STUDY/"freeze.json"
    if check or receipt.exists() or path.exists():
        found = json.loads(receipt.read_bytes())
        if path.read_bytes() != plan or any(found[k] != v for k,v in values.items()):
            raise ValueError("Frozen plan or source mismatch")
        print("Verified", values["plan_sha256"])
    else:
        with path.open("xb") as handle:
            handle.write(plan)
        with receipt.open("xb") as handle:
            handle.write(pretty({**values, "locked_at_utc":datetime.now(timezone.utc).isoformat()}))
        print("Locked", values["plan_sha256"])

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    freeze(parser.parse_args().check)
