"""Restrict the exercise to the reviewed ten-task reference fixtures."""

from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PINS = {
    "upstream/cases.json": "e94c8f0b3f05d8f50116d3b4eddf18ec5eb01dbcf6b1d32920fd11600383e5d4",
    "upstream/provenance.json": "43a79e1793ca711c36cff6ab22955e2d58710785b3caed320405047bc9e84492",
    "upstream/verification.json": "6da0cc452303297a9344273e21f6b8324b7c90e49de6cc62c5b80a79401a5b5b",
    "upstream/splice.py": "cad1a26c77dffd3f076ba1f9077c6cc5c19363bc9a65de1b4e5ff60281fab25d",
    "independent/properties.py": "fc805de132426f5b0aaec727c6a165a7845257dcee6435c3c7475ff875c6899f",
    "independent/holdout.json": "c800baf5d6a69ff8421c017db54fae86ab57f978394a6b5f73c70f2cb18c8675",
    "trees/references.json": "706576ac86d9a24203dec4ffe636af388ba73db69611ee4105c64c63ae582dc9",
    "trees/tree_index.json": "94bb68d593cfc702a6cad72e807645823027a44ba517e0310afb1fc18bb811d3",
    "trees/acquire.py": "ef929bb81c87292c8a1787f0993881dbc3fe1989f96dd3e4101eec17a642d509",
    "trees/suite.py": "254972030ccd7f7d53678295ff4009dfa8678906ab6498699e87e51168998c4f",
    "trees/child.py": "da28b6891bad72e164e797f0c154144496ceb19dd896a0596269905511e283d6",
    "trees/check.py": "3df05a507e9534cadc353a33d53b1d4ee2a8effb2908d641331534544ab2edd9",
    "suite_strength/edits.py": "37899ca12fab316bf3544b71b60de90f76019a4b2a09e9613525235848261cba",
    "suite_strength/witnesses.json": "43f3d53e0aefcd6c34a066fdc8beb9b0a746322507566005e2ae3f96ec192fac",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def canonical(obj):
    return json.dumps(obj, allow_nan=False, sort_keys=True, separators=(",", ":"))


def digest(raw):
    return sha256(raw if isinstance(raw, bytes) else raw.encode()).hexdigest()


def fixtures():
    values = {}
    for path, expected in PINS.items():
        raw = (ROOT / path).read_bytes()
        require(digest(raw) == expected, f"file changed {path}")
        if path.endswith(".json"):
            values[path] = json.loads(raw)
    cases = {case["id"]: case for case in values["upstream/cases.json"]}
    records = values["upstream/provenance.json"]
    holdout = values["independent/holdout.json"]
    witnesses = values["suite_strength/witnesses.json"]
    require(len(cases) == 10 and cases.keys() == records.keys() == holdout.keys() == witnesses.keys(),
            "inventory changed")
    return cases, records, holdout, witnesses, values["trees/references.json"]
