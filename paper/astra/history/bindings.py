"""Check the historical checker split and the December panel receipt chain offline."""
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CHECKER = "experiments/checker_timing_pilot.py"
SNAPSHOT = "analysis/source_snapshots/checker_timing_pilot_20261124.py"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def require(condition, label):
    if not condition:
        raise ValueError(f"Invalid binding: {label}")


def verify(root=ROOT):
    historical, current = digest(root / SNAPSHOT), digest(root / CHECKER)
    require(historical != current, CHECKER)
    november = []
    for path in sorted((root / "analysis").glob("*_202611*/plan.json")):
        bound = json.loads(path.read_bytes()).get("source_sha256")
        if isinstance(bound, dict) and CHECKER in bound:
            require(bound[CHECKER] == historical, path.name)
            november.append(path.parent.name)
    require(len(november) == 13, "November manifests at ca29be66")
    print(historical, "snapshot for", len(november), "November plans", *november)
    panel = root / "analysis/runner_history_panel_20261208"
    second = panel.with_name(panel.name + "_v2")
    for folder in (panel, second):
        frozen = json.loads((folder / "freeze.json").read_bytes())
        require(frozen["source_sha256"][CHECKER] == current, folder.name)
        require(frozen["plan_sha256"] == digest(folder / "plan.json"), folder.name)
        print(current, "live checker for", folder.name)
    runtime = json.loads((second / "execution_amendment.json").read_bytes())
    report = json.loads((second / "analysis_amendment.json").read_bytes())
    require(report["parent_execution_amendment_sha256"] == digest(second / "execution_amendment.json"),
            "analysis amendment parent")
    for receipt in (runtime, report):
        require(receipt["parent_freeze_sha256"] == digest(second / "freeze.json"), "freeze parent")
        require(receipt["plan_sha256"] == frozen["plan_sha256"], "V2 plan")
    for group in (runtime["source_sha256"], report["files_sha256"]):
        for name, expected in group.items():
            require(digest(root / name) == expected, name)
    changed = set()
    for row in runtime["changed_sources"]:
        name = row["path"]
        require(name not in changed, name)
        changed.add(name)
        require(digest(root / name) == row["after_sha256"], name)
        before = frozen["source_sha256"].get(name)
        if name == "analysis/runner_history_panel_20261208_v2/execution_amendment.md":
            # The post-collection addendum was appended to the original note.
            prefix, marker, _ = (root / name).read_bytes().partition(b"\n## Post-collection reporting")
            require(marker, "original execution note")
            before = sha256(prefix).hexdigest()
        require(row["before_sha256"] == before, name)
    for name, value in frozen["source_sha256"].items():
        if name not in changed:
            require(runtime["source_sha256"].get(name) == value, name)
    print("V2 plan, freeze, two amendment receipts,", len(changed),
          "change records and", len(report["files_sha256"]), "reporting files verified")


if __name__ == "__main__":
    verify()
