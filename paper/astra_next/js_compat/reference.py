"""Check only the 28 fixed, authored reference files. Never opens a response log."""
import argparse
import json
from pathlib import Path

from .. import js_grading
from ..js_evidence import audit
from ..js_grading.verify import same
from ..js_transfer.plan import corpus
from ..record import ROOT, check, digest, dump

HERE = Path(__file__).resolve().parent


def probes():
    documents = audit.report()
    for name, expected in documents.items():
        check(same(json.loads((audit.HERE / name).read_bytes()), expected), "changed " + name)
    data = documents["extensions.json"]["probes"]
    check(list(data) == list(corpus()), "unexpected compatibility census")
    for uid, row in data.items():
        a, b = row["reference"]
        check(not same(a, b), "nonseparating new example " + uid)
    return data


def build_binary(build_dir):
    metadata = json.loads((build_dir / "build.json").read_bytes())
    binary = digest((build_dir / "driver").read_bytes())
    check(metadata["node"] == js_grading.NODE and metadata["v8"] == js_grading.V8 and
          metadata["runner"] == js_grading.runner_digest() and metadata["binary"] == binary and
          metadata["bundles"] == json.loads((ROOT / "js_grading/bundles.json").read_bytes()),
          "wrong compatibility build")
    return binary


def reference(data, build_dir=None):
    """Construct the exact expected record or remeasure it on the trusted evaluator."""
    if build_dir is not None:
        build_binary(build_dir)
    labels = {}
    for uid, case in corpus().items():
        item = data[uid]
        values = []
        for mode, source in enumerate(case["files"]):
            y = item["reference"][mode]
            if build_dir is not None:
                result = js_grading.execute(source, uid, item["input"], build_dir=build_dir)
                check(same(result, dict(status="ok", output=y)),
                      f"authored reference disagrees on {uid} mode {mode}")
                y = result["output"]
            values.append(y)
        check(len(values) == 2, "expected both authored files")
        labels[uid] = values
    return dict(runner=js_grading.runner_digest(), node=js_grading.NODE, v8=js_grading.V8,
                cases_sha256=digest((ROOT / "cases/js/cases.json").read_bytes()),
                probes_sha256=digest((audit.HERE / "probes.json").read_bytes()),
                comparisons=sum(map(len, labels.values())), outputs=labels)


def verified(build_dir=None):
    data = probes()
    check((HERE / "reference.json").read_bytes() == (dump(reference(data, build_dir)) + "\n").encode(),
          "changed ninth-input reference receipt")
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-in", type=Path, help="Measure only authored files in this js_grading build")
    args = parser.parse_args()
    if args.verify_in is None:
        print(len(verified()) * 2, "authored ninth-input values verified offline")
    else:
        print(dump(reference(probes(), args.verify_in)))
