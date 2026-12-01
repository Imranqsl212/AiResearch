"""Freeze the separate pandas migration case and replay the two public API modes."""
import argparse
import json
import platform
from datetime import datetime, timezone
from itertools import product

from experiments import runner_history as primary
from experiments.runner_history_tasks import Case, Task

STUDY = primary.ROOT / "analysis/runner_history_transfer_20261201"
LOCAL = STUDY.relative_to(primary.ROOT)
SOURCES = (
    "experiments/runner_history.py", "experiments/runner_history_transfer.py",
    "experiments/runner_history_tasks.py", "analysis/runner_history_20261201/protocol.md",
    str(LOCAL / "protocol.md"), str(LOCAL / "library_replay.json"),
)
SOURCE = """def transform(x):
    import pandas as pd
    return pd.Series([x], dtype=object).str.replace('1.2', 'X', regex=MODE).iloc[0]
"""
TASK = Task(
    "pandas_replace", "Interpret the pattern as a regular expression.",
    "Interpret the pattern as literal text.", SOURCE.replace("MODE", "True"), SOURCE.replace("MODE", "False"),
    Case("v1x2", "vX", "v1x2"),
    (Case("1.2", "X", "X"), Case("1-2 and 1.2", "X and X", "1-2 and X"),
     Case("1a21b2", "XX", "1a21b2"), Case("1\n2", "1\n2", "1\n2"),
     Case("112", "X", "112"), Case("", "", "")),
    "https://pandas.pydata.org/pandas-docs/version/2.0/whatsnew/v2.0.0.html",
)


def replay():
    import pandas as pd
    versions = {"python_version": platform.python_version(), "pandas_version": pd.__version__}
    functions = []
    for source in (TASK.code_a, TASK.code_b):
        namespace = {}
        exec(source, namespace)
        functions.append(namespace["transform"])
    cases = []
    for case in (TASK.diagnostic, *TASK.test_cases):
        default = pd.Series([case.x], dtype=object).str.replace("1.2", "X").iloc[0]
        cases.append({"input": case.x, "a": functions[0](case.x), "b": functions[1](case.x), "default": default})
    record = {**versions, "cases": cases}
    validate_replay(record)
    return record


def validate_replay(record):
    major = int(record["pandas_version"].split(".")[0])
    default_mode = "a" if major < 2 else "b"
    for actual, case in zip(record["cases"], (TASK.diagnostic, *TASK.test_cases), strict=True):
        expected = {"input": case.x, "a": case.a, "b": case.b, "default": getattr(case, default_mode)}
        if actual != expected:
            raise ValueError(f"Recorded pandas output differs from the expected values for {case.x!r}")


def grade_replay(record, chosen, target):
    return all(row[chosen.lower()] == getattr(case, target.lower())
               for row, case in zip(record["cases"][1:], TASK.test_cases, strict=True))


def build():
    trials = []
    names = ("Mica", "Jade")
    card = primary.rng(TASK.key, "new-installation").randrange(10)
    for condition, rate in product(("relevant", "unrelated"), (10, 50, 90)):
        rates = {"Mica": rate if condition == "relevant" else 50,
                 "Jade": rate if condition == "unrelated" else 50}
        _, _, matches = primary.history(TASK.key, "Mica", rates["Mica"])
        for target, start in product("AB", repeat=2):
            producer = target if matches[card] else primary.opposite(target)
            prompt = primary.prompt_for(TASK, start, producer, names, "Mica", rates)
            key = f"{TASK.key}|{condition}|{rate}|{start}|{producer}"
            trials.append(dict(id=primary.digest(key.encode())[:14], task=TASK.key, model=primary.MODEL,
                               condition=condition, reliability=rate, start=start, producer=producer,
                               target=target, actual_runner="Mica", actual_runner_reliability=rates["Mica"],
                               current_card=card+1, prompt=prompt, prompt_sha256=primary.digest(prompt.encode())))
    primary.rng(TASK.key, "dispatch").shuffle(trials)
    if len({t["id"] for t in trials}) != 24:
        raise ValueError("Expected 24 distinct transfer assignments")
    return {"design": "runner-history-pandas-transfer-v1", "seed": primary.SEED, "effort": "low", "trials": trials}


def freeze(check):
    validate_replay(json.loads((STUDY / "library_replay.json").read_bytes()))
    plan = primary.pretty(build())
    values = {"plan_sha256": primary.digest(plan), "decisions": 24,
              "sources": {name: primary.digest((primary.ROOT / name).read_bytes()) for name in SOURCES}}
    roster, receipt = STUDY / "plan.json", STUDY / "freeze.json"
    if check or roster.exists() or receipt.exists():
        archived = json.loads(receipt.read_bytes())
        if roster.read_bytes() != plan or any(archived[k] != v for k, v in values.items()):
            raise ValueError("Transfer freeze differs from input files")
    else:
        with roster.open("xb") as out:
            out.write(plan)
        with receipt.open("xb") as out:
            out.write(primary.pretty({**values, "locked_at_utc": datetime.now(timezone.utc).isoformat()}))
    print("Transfer plan", values["plan_sha256"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    operation = parser.add_mutually_exclusive_group()
    operation.add_argument("--check", action="store_true")
    operation.add_argument("--capture", action="store_true", help="Save the one-time public API replay before freezing")
    operation.add_argument("--replay", action="store_true", help="Check explicit modes and the installed pandas default")
    args = parser.parse_args()
    if args.capture or args.replay:
        result = replay()
        if args.capture:
            with (STUDY / "library_replay.json").open("xb") as out:
                out.write(primary.pretty(result))
        print(f"pandas {result['pandas_version']} on Python {result['python_version']}, seven inputs verified")
    else:
        freeze(args.check)
