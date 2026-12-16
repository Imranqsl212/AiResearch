"""Optional macOS check of the new calls through the existing single-use evaluator."""

import json
import platform

from .audit import SUPPLEMENT, audit
from .edits import edits
from .fixtures import canonical, digest, fixtures, require
from ..sandbox import execute
from ..transfer.checks import wrapped
from ..transfer.grade import narrow


def main():
    summary = audit()
    cases, records, _, _, _ = fixtures()
    extra = json.loads(SUPPLEMENT.read_bytes())
    observed = []

    def run(uid, source, row, expected):
        program = wrapped(uid, source)
        require(narrow(source) and len(program.encode()) <= 8192, "not admitted")
        call = [row["args"], row["kwargs"]]
        result = execute(program, call)
        require(canonical(result) == canonical(expected), f"{uid}/{row['origin']} disagrees")
        observed.append([uid, digest(program), call, result])

    for uid, rows in extra.items():
        for target, source in enumerate(cases[uid]["files"]):
            for row in rows:
                run(uid, source, row, {"status": "ok", "output": row["outputs"][target]})
    references = len(observed)
    for fault in summary["rows"]:
        if not fault["passes"]["joint_any"]:
            continue
        uid, target = fault["uid"], fault["target"]
        source = edits(cases[uid], records[uid], target)[fault["name"]]
        row, = [r for r in extra[uid] if r["origin"] == fault["witnesses"][0]]
        first = fault["first_witness"]
        expected = ({"status": "exception", "error": first["error"]} if "error" in first
                    else {"status": "ok", "output": first["output"]})
        run(uid, source, row, expected)
    print(json.dumps({"python": platform.python_version(), "reference_calls": references,
                      "failing_calls": len(observed) - references,
                      "result_sha256": digest(canonical(observed))}, indent=2))


if __name__ == "__main__":
    main()
