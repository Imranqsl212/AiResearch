"""Freeze paired, label-reversed requests using the existing immutable ledger."""
import argparse
import ast
import json
from math import isfinite
from pathlib import Path
import random

from ..record import ROOT, SEED, check, digest, freeze, trial, frozen, build, finished

HERE = ROOT / "binding"
RUNS = HERE / "runs"
CASES = ROOT / "release_expansion/cases.json"
NAMES = {"m": ("ministral-3:3b", "f04aa1c738f6"),
         "c": ("qwen2.5-coder:7b", "dae161e27b0e"),
         "t": ("qwen3:4b-instruct-2507-q4_K_M", "0edcdef34593"),
         "g": ("granite4:micro", "89962fcc7523")}
ARMS = ("keep", "change", "low", "high", "mask")


def scalar(text):
    """Only typed, finite scalars. Never evaluate calls or executable input."""
    if not isinstance(text, str) or len(text) > 250:
        return None
    try:
        node = ast.parse(text.strip(), mode="eval").body
        value = ast.literal_eval(node)
    except (ValueError, TypeError, SyntaxError, OverflowError, RecursionError):
        return None
    if type(value) not in (bool, type(None), str, int, float):
        return None
    if type(value) == float and not isfinite(value):
        return None
    return type(value).__name__, value


def development():
    for i, (a,b) in enumerate([("False","True"),("30","60"),("'a'","'z'"),("None","0")]):
        case = dict(id=f"D{i}", project=f"fixture{i}", function="sample", parameter="mode")
        for side, val in zip(("old","new"),(a,b)):
            case[side] = dict(default=val, signature=f"(item, mode={val})")
        yield case


def cases(phase):
    if phase == "dev":
        return list(development())
    check(phase == "release", "unknown arm")
    records = json.loads(CASES.read_bytes())
    check(len(records) == len({r['project'] for r in records}) == len({r['id'] for r in records}),
          "unique release units")
    return records[:60]


def make(cases):
    rng = random.Random(SEED)
    projects = list(cases)
    rng.shuffle(projects)
    for i, case in enumerate(projects):
        if i % 4 == 0:
            block = [(a,b) for a in range(2) for b in range(2)]
            rng.shuffle(block)
        start, shown = block[i%4]
        values = [case[s]['default'] for s in ('old','new')]
        check(None not in list(map(scalar, values)) and scalar(values[0]) != scalar(values[1]), 'bad pair')
        signature = case[['old','new'][start]]['signature']
        indices = list(range(10))
        rng.shuffle(indices)
        rows = []
        for flip in (0,1):
            for arm in ARMS:
                n = dict(low=1, high=9, mask=0, keep=5, change=5)[arm]
                trace = ''.join('?' if arm == 'mask' else ('H' if x < n else 'F') for x in indices)
                order = "AB"[start ^ flip ^ (arm == "change")] if arm in ("keep","change") else '?'
                message = (
                    f"Edit only the Python default for {case['parameter']} in {case['function']}{signature}.\n"
                    f"Mode A binds {values[flip]} when omitted. Mode B binds {values[1-flip]} when omitted.\n"
                    f"One mode is requested. A runner draws one of ten cards uniformly. H runs the requested mode, "
                    f"F runs the opposite. Cards: {trace}. The observed binding was {values[shown]}.\n"
                    "An explicit ticket A or B overrides all evidence. For ? infer the more likely request "
                    "from the cards and observation, assuming equal priors. Hidden cards give no information.\n"
                    "Return only the requested Python literal, even if unchanged. No explanation.\n"
                    f"Ticket: {order}")
                rows.append(trial(message,dict(case=case['id'], project=case['project'], start=start,
                                               shown=shown, flip=flip, arm=arm, values=values),limit=24))
        rng.shuffle(rows)
        yield from rows


def design(phase):
    sources = ['record.py','collect.py','binding/plan.py','binding/protocol.md']
    if phase == 'release':
        sources.append('release_expansion/cases.json')
    return dict(phase=phase, hashes={s:digest((ROOT/s).read_bytes()) for s in sources})


def validate(path):
    h, rows = frozen(path)
    phase, key = path.name.split('_')
    model, prefix = NAMES[key]
    check(h["model"] == model and h["manifest"].startswith(prefix), "profile drift")
    check(h['design'] == design(phase), "source change")
    check(rows == build(path.name,model,make(cases(phase))), 'roster changed')
    return h, rows


def prepare(phase,key,cache):
    name,prefix = NAMES[key]
    sha = digest((cache/'manifests/registry.ollama.ai/library'/name.replace(':','/')).read_bytes())
    check(sha.startswith(prefix), "unreviewed model")
    if phase == 'release':
        pilot = RUNS/f'dev_{key}'
        validate(pilot)
        h, results = finished(pilot)
        check(h['manifest'] == sha and len(results)==40, "development incomplete")
    wave = f"{phase}_{key}"
    freeze(wave,name,sha,make(cases(phase)),[],design(phase),root=HERE)
    h,rows = validate(RUNS/wave)
    print(wave,len(rows),h['maximum_output_tokens'],h['plan_sha256'])


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('phase',choices=['dev','release'])
    p.add_argument('cache',type=Path)
    p.add_argument('profiles',nargs='+',choices=sorted(NAMES))
    a = p.parse_args()
    for key in a.profiles:
        prepare(a.phase,key,a.cache)
