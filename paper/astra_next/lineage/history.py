"""Reconstruct a compact receipt from the prior case registry and adapter literals."""
import argparse
import ast
import csv
from hashlib import sha256
import json
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fingerprint(value):
    """Preserve object insertion order, which can be relevant to the task."""
    return sha256(json.dumps(value, ensure_ascii=False, separators=(",", ":"),
                             allow_nan=False).encode()).hexdigest()


def earlier(root):
    registry = root / "corpus" / "registry.csv"
    pilot = root / "lab" / "corpus.py"
    rows = list(csv.DictReader(registry.read_text(encoding="utf-8").splitlines()))
    require(len(rows) == 50, "prior registry size")
    projects, tasks = {}, {}
    for i, row in enumerate(rows, 1):
        project = row["project"]
        record = {k: row[k] for k in ("upstream", "license_label", "license_source", "scope", "language")}
        require(projects.setdefault(project, record) == record, "inconsistent project metadata")
        tasks[f"C{i:02d}"] = {k: row[k] for k in ("id", "project", "stage", "mechanism", "api_doc")}
    definitions, = [n.value for n in ast.parse(pilot.read_bytes()).body if isinstance(n, ast.Assign)
                    and any(isinstance(t, ast.Name) and t.id == "CASES" for t in n.targets)]
    require(isinstance(definitions, ast.Tuple) and len(definitions.elts) == 6, "pilot size")
    for i, node in enumerate(definitions.elts, 1):
        require(isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "Case"
                and not node.keywords, "expected literal case arguments")
        project, name, labels, pattern, settings, fixtures = map(ast.literal_eval, node.args)
        task = tasks[f"C{i:02d}"]
        require(task["id"] == name and task["project"] == project and pattern.count("@") == 1,
                "pilot mapping")
        bodies = [sha256((pattern.replace("@", s) + "\n").encode()).hexdigest() for s in settings]
        task["pilot"] = dict(contracts=fingerprint(labels), bodies=bodies, examples=fingerprint(fixtures))
    return dict(registry=sha256(registry.read_bytes()).hexdigest(), pilot=sha256(pilot.read_bytes()).hexdigest(),
                projects=projects, tasks=tasks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Earlier paper/astra source directory")
    args = parser.parse_args()
    print(json.dumps(earlier(args.root), indent=2, ensure_ascii=False, sort_keys=True))
