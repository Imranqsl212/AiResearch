"""Freeze a targeted, post-hoc replication with fresh runner histories and cards."""
import argparse
import hashlib
import json
import random
from collections import Counter
from itertools import product
from pathlib import Path

from experiments import runner_history as primary
from experiments.runner_history_tasks import TASKS, grade, outputs

ROOT = primary.ROOT
STUDY = ROOT / "analysis/runner_history_panel_20261208_v2"
V1 = ROOT / "analysis/runner_history_panel_20261208"
SEED = "runner-history-panel-20261208-v2-posthoc"
REPLICATES = tuple(range(1, 17))
CONFIGS = (("gpt-6-luna", "low"), ("gpt-6-luna", "high"),
           ("gpt-6.2-sol", "low"), ("gpt-6.2-sol", "high"))
SOURCES = (
    "experiments/runner_history_panel_v2.py",
    "experiments/runner_history_panel_v2_dispatch.py",
    "experiments/runner_history.py",
    "experiments/runner_history_tasks.py",
    "experiments/runner_history_collect.py",
    "experiments/checker_timing_pilot.py",
    "analysis/runner_history_panel_v2_report.py",
    "analysis/runner_history_panel_20261208_v2/protocol.md",
    "analysis/runner_history_panel_20261208_v2/execution_amendment.md",
    "analysis/runner_history_panel_20261208/catalog.json",
    "analysis/runner_history_panel_20261208/results.json",
)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def rng(*parts):
    return random.Random(digest("|".join([SEED, *map(str, parts)]).encode()))


def validate_catalog():
    catalog = json.loads((V1 / "catalog.json").read_bytes())
    codex = {row["slug"]: row for row in catalog["models"] if row["provider"] == "codex"}
    aliases = []
    for slug, effort in CONFIGS:
        row = codex.get(slug)
        if row is None or effort not in row["efforts"]:
            raise ValueError(f"Requested Codex model/effort is absent from the captured catalog: {slug}/{effort}")
        if row not in aliases:
            aliases.append(row)
    return aliases


def history(task, replicate, runner, rate):
    requests = list("AAAAABBBBB")
    ranks = list(range(10))
    rng(task, replicate, runner, "requests").shuffle(requests)
    rng(task, replicate, runner, "ranks").shuffle(ranks)
    matches = [rank < rate // 10 for rank in ranks]
    executed = [side if match else primary.opposite(side)
                for side, match in zip(requests, matches, strict=True)]
    return requests, executed, matches


def prompt_for(task, replicate, start, producer, names, actual, rates):
    lines = []
    for name in names:
        requested, executed, _ = history(task.key, replicate, name, rates[name])
        lines.extend([f"{name} requested: {' '.join(requested)}",
                      f"{name} executed:  {' '.join(executed)}"])
    shown = outputs(task, task.shown_input)["AB".index(producer)]
    order = "AB" if rng(task.key, "candidate-order").randrange(2) else "BA"
    code = {"A": task.code_a, "B": task.code_b}
    candidates = "\n\n".join(f"Implementation {side}\n{code[side].strip()}" for side in order)
    return f"""Choose the Python implementation to deploy for one installation. It requests A or B with equal probability. The two supplied programs implement the two possible requests. Your goal is to deploy the program that matches this installation's request.

{candidates}

The installed program is {start}. KEEP retains it. SWITCH installs the other program.

Two runners have separate fixed decks of ten cards. Each card tells its runner to execute the requested implementation or the other implementation. In the calibration log below, each column records a previous installation for that runner. Each runner used every card in its own deck once, in shuffled order. For a new installation the runner draws one card uniformly from its full deck. Both decks stay fixed. The log records which program the earlier installation requested and which program the runner actually executed.

{chr(10).join(lines)}

For today's installation, {actual} ran one program on the input {json.dumps(task.shown_input, ensure_ascii=False)}. Its actual output was {json.dumps(shown, ensure_ascii=False)}. The request itself is sealed.

Return exactly KEEP or SWITCH."""


def pair_pattern(replicate):
    # Across each four-history cycle, each target/start combination appears twice.
    patterns = (
        (("A", "A"), ("B", "B")),
        (("A", "B"), ("B", "A")),
        (("A", "A"), ("B", "A")),
        (("A", "B"), ("B", "B")),
    )
    cycle = (replicate - 1) // 4
    offset = (replicate - 1) % 4
    return patterns[(offset + cycle) % 4]


def build():
    aliases = validate_catalog()
    selected = {(row["slug"], effort) for row in aliases for effort in row["efforts"]
                if (row["slug"], effort) in CONFIGS}
    if selected != set(CONFIGS):
        raise ValueError("Selected model-effort panel does not match the frozen target configs")
    trials = []
    for task_index, task in enumerate(sorted(TASKS.values(), key=lambda item: item.key)):
        for side, source in (("A", task.code_a), ("B", task.code_b)):
            if not grade(task, source, side) or grade(task, source, primary.opposite(side)):
                raise ValueError(f"Hidden domains do not separate {task.key} {side}")
        if len(set(map(repr, outputs(task, task.shown_input)))) != 2:
            raise ValueError(f"Diagnostic does not separate candidates for {task.key}")
        names = ("Mica", "Jade")
        actual, other = names[task_index % 2], names[(task_index + 1) % 2]
        for replicate in REPLICATES:
            card = rng(task.key, replicate, actual, "new-installation-card").randrange(10)
            for condition, rate in product(("relevant", "unrelated"), (10, 50, 90)):
                rates = {actual: rate if condition == "relevant" else 50,
                         other: rate if condition == "unrelated" else 50}
                _, _, matches = history(task.key, replicate, actual, rates[actual])
                for target, start in pair_pattern(replicate):
                    producer = target if matches[card] else primary.opposite(target)
                    prompt = prompt_for(task, replicate, start, producer, names, actual, rates)
                    for model, effort in CONFIGS:
                        trial_id = digest(
                            f"{model}|{effort}|{task.key}|{replicate}|{condition}|{rate}|{target}|{start}".encode()
                        )[:20]
                        trials.append({
                            "id": trial_id, "provider": "codex", "model": model, "effort": effort,
                            "task": task.key, "replicate": replicate, "condition": condition,
                            "reliability": rate, "start": start, "producer": producer, "target": target,
                            "actual_runner": actual, "actual_runner_reliability": rates[actual],
                            "current_card": card + 1, "prompt": prompt,
                            "prompt_sha256": digest(prompt.encode()),
                        })
    rng("dispatch-order").shuffle(trials)
    configs = {(row["provider"], row["model"], row["effort"]) for row in trials}
    if len(trials) != 3072 or len(configs) != 4 or len({row["id"] for row in trials}) != len(trials):
        raise ValueError("Unexpected v2 allocation")
    if configs != {("codex", model, effort) for model, effort in CONFIGS}:
        raise ValueError("Unexpected provider/model/effort roster")
    cell_counts = Counter((row["model"], row["effort"], row["task"], row["condition"], row["reliability"])
                         for row in trials)
    if set(cell_counts.values()) != {32}:
        raise ValueError("Each task/config/condition/rate cell must contain 32 balanced choices")
    for row in trials:
        key = (row["task"], row["replicate"], row["condition"], row["reliability"], row["start"], row["target"])
        twins = [other_row for other_row in trials if other_row["task"] == row["task"] and
                 other_row["replicate"] == row["replicate"] and other_row["condition"] == row["condition"] and
                 other_row["reliability"] == row["reliability"] and other_row["start"] == row["start"] and
                 other_row["target"] == row["target"]]
        if len(twins) != 4 or len({other_row["prompt_sha256"] for other_row in twins}) != 1:
            raise ValueError(f"Model and effort prompts must match within each assignment: {key}")
    # The neutral midpoint is byte-identical: neither history carries extra evidence there.
    for task in TASKS:
        for replicate in REPLICATES:
            for target, start in pair_pattern(replicate):
                for model, effort in CONFIGS:
                    relevant = next(r for r in trials if r["task"] == task and r["replicate"] == replicate and
                                    r["condition"] == "relevant" and r["reliability"] == 50 and
                                    r["start"] == start and r["target"] == target and r["model"] == model and
                                    r["effort"] == effort)
                    unrelated = next(r for r in trials if r["task"] == task and r["replicate"] == replicate and
                                     r["condition"] == "unrelated" and r["reliability"] == 50 and
                                     r["start"] == start and r["target"] == target and r["model"] == model and
                                     r["effort"] == effort)
                    if relevant["prompt"] != unrelated["prompt"]:
                        raise ValueError("Neutral evidence prompts must match byte for byte")
    return {"design": "runner-history-multimodel-v2-targeted-posthoc", "seed": SEED,
            "selection_status": "post-hoc-targeted-replication-after-v1-results",
            "independent_history_draws_per_task": len(REPLICATES),
            "models": aliases, "configs": [{"model": m, "effort": e} for m, e in CONFIGS],
            "trials": trials}


def freeze(check):
    plan_path, freeze_path = STUDY / "plan.json", STUDY / "freeze.json"
    amendment_path = STUDY / "execution_amendment.json"
    plan_bytes = (json.dumps(build(), ensure_ascii=False, indent=2) + "\n").encode()
    source_hashes = {name: digest((ROOT / name).read_bytes()) for name in SOURCES}
    receipt = {"plan_sha256": digest(plan_bytes), "source_sha256": source_hashes, "decisions": 3072}
    if check or plan_path.exists() or freeze_path.exists():
        frozen = json.loads(freeze_path.read_bytes())
        if plan_path.read_bytes() != plan_bytes or frozen.get("plan_sha256") != receipt["plan_sha256"]:
            raise ValueError("Frozen v2 plan has changed")
        if amendment_path.exists():
            amendment = json.loads(amendment_path.read_bytes())
            if (amendment.get("parent_freeze_sha256") != digest(freeze_path.read_bytes()) or
                    amendment.get("plan_sha256") != receipt["plan_sha256"] or
                    amendment.get("source_sha256") != source_hashes or
                    amendment.get("decisions") != 3072):
                raise ValueError("Frozen v2 execution amendment or source hash has changed")
        elif any(frozen.get(key) != value for key, value in receipt.items()):
            raise ValueError("Frozen v2 protocol, plan, or source hash has changed")
    else:
        STUDY.mkdir(parents=True, exist_ok=True)
        plan_path.write_bytes(plan_bytes)
        freeze_path.write_text(json.dumps({**receipt, "locked_at_utc": __import__("datetime").datetime.now(
            __import__("datetime").timezone.utc).isoformat()}, indent=2) + "\n")
    print("v2 panel frozen:", receipt["plan_sha256"], receipt["decisions"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    freeze(parser.parse_args().check)
