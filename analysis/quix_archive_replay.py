"""Reproduce stored QuixBugs program identifiers across Python versions."""
import argparse
import ast
from hashlib import sha256
import json

from analysis import quix_expanded_domain as expanded
from analysis import quix_upstream_tests as published


def syntax_text(value):
    """Encode the archived expression grammar, omitting optional empty AST fields."""
    if isinstance(value, list):
        return "[" + ", ".join(map(syntax_text, value)) + "]"
    if isinstance(value, ast.AST):
        fields = [f"{name}={syntax_text(item)}" for name, item in ast.iter_fields(value)
                  if item is not None and item != []]
        return f"{type(value).__name__}(" + ", ".join(fields) + ")"
    return repr(value)


def archived_ids(result, rows_key):
    # CPython 3.12 prints an empty keywords field on positional calls. The
    # original archive used 3.14, which omits it. Execution grades stay intact.
    ids = {}
    for key, program in result["programs"].items():
        tree = ast.parse(program["expression"].strip(), mode="eval")
        encoded = program["task"] + "|" + syntax_text(tree)
        ids[key] = sha256(encoded.encode()).hexdigest()
    if len(set(ids.values())) != len(ids):
        raise ValueError("Distinct computed programs share an archive identifier")
    rows = [{**row, "program_id": ids[row["program_id"]] if row["program_id"] is not None else None}
            for row in result[rows_key]]
    return {**result, rows_key: rows, "programs": {ids[k]: v for k, v in result["programs"].items()}}


def verify(which):
    if which == "published":
        directory = published.DIRECTORY
        result = archived_ids(published.compute(), "choices")
        summary = published.report(result)
    elif which == "expanded":
        directory = expanded.OUT
        result = archived_ids(expanded.compute(), "rows")
        summary = expanded.report(result, json.loads((directory / "plan.json").read_bytes()))
    else:
        raise ValueError(f"Unknown QuixBugs analysis: {which}")
    encoded = (json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode()
    if encoded != (directory / "results.json").read_bytes():
        raise ValueError(f"Archived {which} programs, assessments or results differ")
    if summary != (directory / "comparison.md").read_text():
        raise ValueError(f"Archived {which} report differs")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("analysis", choices=("published", "expanded"))
    which = parser.parse_args().analysis
    verify(which)
    print(f"Verified {which} QuixBugs results and archived program identifiers.")
