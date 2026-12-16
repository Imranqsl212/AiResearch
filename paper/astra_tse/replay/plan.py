"""Address the historical caller records without reading observed signal values as inputs."""
from argparse import ArgumentParser
import ast
from copy import deepcopy
from itertools import product
import json
from pathlib import Path

from paper.astra_next.record import check, create, digest, dump, obj_hash

HERE = Path(__file__).resolve().parent
DESIGN = HERE/"design.json"
STUDY = HERE.parents[1]/"astra_next"
CASES = STUDY/"release_expansion"/"cases.json"
CALLS = STUDY/"runtime_pairs"/"calls.json"
SIDES = ("old", "new")
PANEL = ("attrs", "bottle", "click", "falcon", "marshmallow", "msgpack", "peewee", "pymysql",
         "pyyaml", "simplejson", "tqdm", "werkzeug")
ORIGINAL = {
    "runtime_pairs/calls.json":"ec8af579be6c94e4b1efe363c82402292c4cde58f9a4f55d570a9b941f65bda8",
    "runtime_pairs/child.py":"16fe6784217fb5d16592e714537baadddefefef8e926137a9484e67ca1eb6665",
    "runtime_pairs/run.py":"4e2ab72c1971018c2b4186fa0f5c576580d1fcefe073c9f101b07233548c2b78",
    "trees/child.py":"da28b6891bad72e164e797f0c154144496ceb19dd896a0596269905511e283d6",
    "release_expansion/cases.json":"23d3964b1bbc2fe5e392baffe7bb5efb60f568a92c33b212c46a087e5d3e8b2e",
    "source_patch/receipts.json":"ff53859a1706530c4484725edb235907c66441d1e64f7893e95d7ae4ccef01f3",
    "source_patch/replay.py":"44326bab8c234faf944b6ef46066b3d8cd95d327d116e4984338f83e5713b4d3",
    "source_patch/edit.py":"2ef52593c72b09d5420cda39d77ecb60a4e62f37785fb2f3342c4029a40dbb07",
    "record.py":"ba5e0918649899e3969edfb4572336794ed0e5805337e113afc19c4137798146"}
SOURCES = ("protocol.md","one_call.py","worker.py","plan.py","collect.py")


def verify_driver():
    """Require identical per-call ASTs, apart from the two one-element iterables."""
    loops = []
    for path in (STUDY/"runtime_pairs"/"child.py", HERE/"one_call.py"):
        tree = ast.parse(path.read_bytes())
        main, = (n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
        seq, = (n for n in main.body if isinstance(n, ast.For))
        inside, = seq.body
        check(isinstance(inside, ast.For), "call loop")
        loops.append((seq, inside))
    old, new = loops
    check(ast.literal_eval(old[0].iter) == (0,1) and ast.literal_eval(old[1].iter) == [None,0,1],
          "original order")
    for i,name in enumerate(("probe","choice")):
        check(ast.unparse(new[i].iter) == f"(data['{name}'],)", "single case iteration")
        new[i].iter = deepcopy(old[i].iter)
    check(ast.dump(old[0]) == ast.dump(new[0]), "changed call or trace logic")


def schedule():
    check({k:digest((STUDY/k).read_bytes()) for k in ORIGINAL} == ORIGINAL, "study inputs changed")
    verify_driver()
    source = json.loads(CALLS.read_bytes())
    check(source["driver"] == ORIGINAL["runtime_pairs/child.py"] and
          source["policy"] == ORIGINAL["trees/child.py"], "driver or isolation changed")
    records = source["records"]
    cases = {r["project"]:r for r in json.loads(CASES.read_bytes())[:60]}
    check(sorted(records) == list(PANEL), "caller frame")
    rows = []
    for project, side, edit in product(PANEL, SIDES, (False,True)):
        label = side+("_patch" if edit else "")
        sample = records[project][label]
        check(len(sample["calls"]) == 6, "group coverage")
        for k, (probe, choice) in enumerate(product((0,1),(None,0,1))):
            old = sample["calls"][k]
            check((old["probe"],old["choice"]) == (probe,choice), "historical order")
            rows.append(dict(position=len(rows)+1, case=cases[project]["id"], project=project,
                             side=side, edit=edit, variant=label, probe=probe, choice=choice, slot=k,
                             tree=sample["tree"], target=sample["target"]))
    check(len(rows) == 288, "historical panel")
    config = dict(record="one process per call", python=source["python"], calls=len(rows),
                  schedule_sha256=obj_hash(rows), sources=ORIGINAL,
                  replication={k:digest((HERE/k).read_bytes()) for k in SOURCES})
    return config, rows


def expected():
    info, rows = schedule()
    check(DESIGN.read_text(encoding="utf-8") == dump(info)+"\n", "replication inputs changed")
    return info, rows


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--freeze",action="store_true",help="create the design file once")
    args = p.parse_args()
    if args.freeze:
        create(DESIGN, dump(schedule()[0])+"\n")
    info, rows = expected()
    print("Verified", len(rows), "addresses and the per-call logic.", obj_hash(info))


if __name__ == "__main__":
    main()
