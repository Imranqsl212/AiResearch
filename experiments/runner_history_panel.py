"""Freeze a multi-model, two-effort replication with independent runner draws."""
import argparse
import hashlib
import json
import random
from collections import Counter
from datetime import datetime, timezone
from itertools import product
from pathlib import Path

from experiments import runner_history as primary
from experiments.runner_history_tasks import TASKS, grade, outputs

ROOT = primary.ROOT
STUDY = ROOT / "analysis/runner_history_panel_20261208"
CATALOG = STUDY / "catalog.json"
SEED = "runner-history-panel-20261208-v1"
EFFORTS = ("low", "high", "default")
REPLICATES = (1, 2)
SOURCES = (
    "experiments/runner_history_panel.py",
    "experiments/runner_history_panel_dispatch.py",
    "experiments/runner_history.py",
    "experiments/runner_history_collect.py",
    "experiments/checker_timing_pilot.py",
    "experiments/runner_history_tasks.py",
    "analysis/runner_history_panel_report.py",
    "analysis/runner_history_panel_20261208/protocol.md",
    "analysis/runner_history_panel_20261208/catalog.json",
    "tests/test_runner_history_panel.py",
)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def rng(*parts):
    raw = "|".join([SEED, *map(str, parts)]).encode()
    return random.Random(digest(raw))


def load_catalog():
    data = json.loads(CATALOG.read_bytes())
    aliases = data["models"]
    codex_aliases = [item for item in aliases if item["provider"] == "codex"]
    claude_aliases = [item for item in aliases if item["provider"] == "claude"]
    if len(codex_aliases) != 11 or len(claude_aliases) != 3:
        raise ValueError("The frozen panel must include all picker models and three authorized Claude aliases")
    if len({(item["provider"], item["slug"]) for item in aliases}) != len(aliases):
        raise ValueError("Duplicate provider/model alias")
    if any(not {"low", "high"} <= set(item["efforts"]) for item in codex_aliases):
        raise ValueError("Each Codex model must advertise low and high effort")
    if {item["slug"]: set(item["efforts"]) for item in claude_aliases} != {
            "opus": {"low", "high"}, "sonnet": {"low", "high"}, "haiku": {"default"}}:
        raise ValueError("Claude aliases must use only their documented effort settings")
    return aliases


def panel_history(task, replicate, runner, rate):
    cards = list("AAAAABBBBB")
    rng(task, replicate, runner, "requests").shuffle(cards)
    ranks = list(range(10))
    rng(task, replicate, runner, "ranks").shuffle(ranks)
    outcomes = [rank < rate // 10 for rank in ranks]
    executed = [side if correct else primary.opposite(side)
                for side, correct in zip(cards, outcomes, strict=True)]
    return cards, executed, outcomes


def build():
    aliases = load_catalog()
    trials = []
    for task in sorted(TASKS.values(), key=lambda item: item.key):
        for replicate in REPLICATES:
            # The two replicates cover complementary correct and defective starts.
            target_start = (("A", "A"), ("B", "B")) if replicate == 1 else (("A", "B"), ("B", "A"))
            sampled_card = rng(task.key, replicate, "new-installation").randrange(10)
            for condition, reliability in product(("relevant", "unrelated"), (10, 50, 90)):
                runners = ("Mica", "Jade")
                actual, other = runners if task.key in ("decimal", "statistics") else runners[::-1]
                rates = {
                    actual: reliability if condition == "relevant" else 50,
                    other: reliability if condition == "unrelated" else 50,
                }
                _, _, matches = panel_history(task.key, replicate, actual, rates[actual])
                producer_by_target = {
                    target: target if matches[sampled_card] else primary.opposite(target)
                    for target in "AB"
                }
                for target, start in target_start:
                    producer = producer_by_target[target]
                    prompt = primary.prompt_for(task, start, producer, runners, actual, rates)
                    for model in aliases:
                        for effort in model["efforts"]:
                            trial_id = digest(
                                f"{model['provider']}|{task.key}|{replicate}|{condition}|{reliability}|"
                                f"{target}|{start}|{model['slug']}|{effort}".encode()
                            )[:18]
                            trials.append({
                                "id": trial_id, "provider": model["provider"],
                                "model": model["slug"], "effort": effort,
                                "task": task.key, "replicate": replicate, "condition": condition,
                                "reliability": reliability, "start": start, "producer": producer,
                                "target": target, "actual_runner": actual,
                                "actual_runner_reliability": rates[actual],
                                "current_card": sampled_card + 1, "prompt": prompt,
                                "prompt_sha256": digest(prompt.encode()),
                            })
    rng("dispatch").shuffle(trials)
    configs = {(item["provider"], item["model"], item["effort"]) for item in trials}
    if len(trials) != 2592 or len(configs) != 27 or len({row["id"] for row in trials}) != len(trials):
        raise ValueError("Unexpected model panel allocation")
    expected = Counter()
    for row in trials:
        expected[(row["provider"], row["model"], row["effort"], row["condition"], row["reliability"],
                  row["start"] == row["target"])] += 1
    if set(expected.values()) != {8}:
        raise ValueError("Each model-effort cell must include eight repair and eight preservation opportunities")
    prompts = {}
    for row in trials:
        key = (row["task"], row["replicate"], row["condition"], row["reliability"],
               row["target"], row["start"])
        prompts.setdefault(key, row["prompt"])
        if prompts[key] != row["prompt"]:
            raise ValueError("Model and effort comparisons must use identical task prompts")
    return {
        "design": "runner-history-multimodel-v1",
        "seed": SEED,
        "efforts": list(EFFORTS),
        "replicates_per_task": len(REPLICATES),
        "models": aliases,
        "trials": trials,
    }


def freeze(check):
    plan = (json.dumps(build(), ensure_ascii=False, indent=2) + "\n").encode()
    hashes = {name: digest((ROOT / name).read_bytes()) for name in SOURCES}
    receipt = {
        "plan_sha256": digest(plan),
        "source_sha256": hashes,
        "decisions": len(json.loads(plan)["trials"]),
    }
    plan_path, freeze_path = STUDY / "plan.json", STUDY / "freeze.json"
    if check or plan_path.exists() or freeze_path.exists():
        frozen = json.loads(freeze_path.read_bytes())
        if plan_path.read_bytes() != plan or any(frozen[key] != value for key, value in receipt.items()):
            raise ValueError("Frozen model panel or sources changed")
    else:
        plan_path.write_bytes(plan)
        freeze_path.write_text(json.dumps({**receipt, "locked_at_utc": datetime.now(timezone.utc).isoformat()},
                                          indent=2) + "\n")
    print("Model panel frozen:", receipt["plan_sha256"], receipt["decisions"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    freeze(parser.parse_args().check)
