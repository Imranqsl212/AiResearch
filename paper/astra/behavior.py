"""Replay all four API wrappers in the historical plan, never program text from a response."""
import copy
from pathlib import Path
from .audit import BASE, read, sha, require

D=BASE/"runner_history_panel_20261208_v2"
FILE="experiments/runner_history_tasks.py"


def grade(task, program):
    observed=[]
    for fixture in task.test_cases:
        observed.append(program(copy.deepcopy(fixture.x)))
    require(len(observed)==6,"hidden domain")
    return {target:[type(y)==type(getattr(c,target)) and y==getattr(c,target)
                    for c,y in zip(task.test_cases,observed,strict=True)] for target in ("a","b")}


def verify():
    require(sha(Path(FILE).read_bytes())==read(D/"freeze.json")["source_sha256"][FILE],"frozen fixtures")
    from experiments.runner_history_tasks import TASKS,_candidate
    require(len(TASKS)==4,"task count")
    passed={}
    for key,t in TASKS.items():
        for s in "AB":
            grades=grade(t,_candidate(key,s))
            for label,values in grades.items():
                passed[key,s,label.upper()]=all(values)
                require(all(values)==(s==label.upper()),"contract separation")
    roster=read(D/"plan.json")["trials"]
    for t in roster:
        for s in "AB":
            source=getattr(TASKS[t["task"]],"code_"+s.lower()).strip()
            require(f"Implementation {s}\n{source}\n\n" in t["prompt"],"implementation mismatch")
    require(len(passed)==16 and len(roster)==3072,"coverage")
    print("Verified 96 hidden comparisons, 6,144 displayed programs and equivalence to label grading.")


if __name__=="__main__":
    verify()
