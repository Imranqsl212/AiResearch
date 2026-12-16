"""Fail on a disagreement between saved primary scores and independent recounts."""

import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
import zlib

from . import modules
from .tables import MODES, recount_tables, select, study_tables
from .trace import connect, digest, fingerprint, index, read, require, same


ROOT = Path(__file__).resolve().parents[1]


class Inputs:
    """Hash the logical input bytes, independent of gzip compression."""

    def __init__(self, root):
        self.root = root
        self.hashes = {}

    def load(self, name, raw=False):
        data = (self.root / name).read_bytes()
        if name.endswith(".gz"):
            data = gzip.decompress(data)
        self.hashes[name] = digest(data)
        if raw:
            return data
        if ".jsonl." in name:
            require(data.endswith(b"\n"), name + " truncated ledger")
            return [read(line) for line in data.splitlines()]
        return read(data)

    def bind(self, wave, info, rows, module=False):
        directory = "runs/" + wave + "/"
        name = directory + "freeze.json"
        header = self.load(name)
        seal = self.load(directory + "seal.json")
        count = 106 if module else 2160
        require(header["wave"] == wave and header["count"] == len(rows) == count, wave + " roster")
        same(dict(freeze=fingerprint(header), events=seal["events"], count=count), seal, wave + "/seal")
        plan = directory + "plan.jsonl.gz"
        tasks = self.load(plan)
        require(header["plan_sha256"] == self.hashes[plan], wave + " plan digest")
        lookup = index(tasks, wave + "/plan")
        require(lookup.keys() == index(rows, wave + "/ledger").keys(), wave + " ledger roster")
        for row in rows:
            key = row["trial_id"]
            m = lookup[key]["meta"]
            require(fingerprint([wave, m])[:24] == key, wave + "/" + key + " checksum")
            same(m, {k: row[k] for k in m}, wave + "/" + key + "/assignment")
        fields = dict(model=header["model"], manifest=header["manifest"], assignments=count, seal=seal)
        if module:
            fields.update(freeze_file_sha256=self.hashes[name], plan_sha256=self.hashes[plan])
        else:
            fields["plan"] = self.hashes[plan]
        same(fields, {k: info[k] for k in fields}, wave + "/identity")


def compare_transfer(wave, original, grades, ledger, report, origin):
    rows = connect(grades, ledger, wave)
    owners = {u: data["repository"].split("/")[0].lower() for u, data in origin.items()}
    require(len(rows) == 2160 and {r["uid"] for r in rows} == set(owners), wave + " roster")
    counts = recount_tables(rows)
    same(counts, {k: report[k] for k in counts}, wave + "/independent")
    integration = Counter(r["integration"]["status"] for r in grades if "integration" in r)
    summary = study_tables(ledger, owners, integration)
    same(summary, {k: original[k] for k in summary}, wave + "/original")
    require(set(original["usage"]) == set(MODES), wave + "/usage")
    for m in MODES:
        usage = original["usage"][m]
        part = select(ledger, mode=m)
        same(720, len(part), wave + "/" + m + "/assignments")
        same(len(part), usage["rows"], wave + "/" + m + "/usage/rows")
        same(sum(x["finish"] == "length" for x in part), usage["lengths"],
             wave + "/" + m + "/usage/lengths")


def transfer(inputs, origin):
    primary = inputs.load("transfer/results.json")
    grades = inputs.load("transfer/grades.json.gz")
    report = inputs.load("recount_transfer/counts.json")
    ledger = inputs.load("recount_transfer/ledger.jsonl.gz")
    same(20, primary["blocks"], "transfer/blocks")
    for source in (primary["by_profile"], grades["profiles"], report["profiles"]):
        require(set(source) == {"t", "g"}, "transfer profiles")
    same(report["executions"], grades["executions"], "transfer/grades/executions")
    same(report["executions"], primary["executions"], "transfer/summary/executions")
    index(ledger, "transfer")
    same(4320, len(ledger), "transfer/assignments")
    for profile in "tg":
        wave = "transfer_" + profile
        rows = select(ledger, profile=profile)
        info = report["profiles"][profile]
        inputs.bind(wave, info, rows)
        compare_transfer(wave, primary["by_profile"][profile], grades["profiles"][profile],
                         rows, info, origin)
    return ledger, report["executions_sha256"]


def whole_modules(inputs, origin, excerpts, parent_digest):
    primary = inputs.load("module_scope/summary.json")
    grades = inputs.load("module_scope/grades.json.gz")
    report = inputs.load("recount_edges/modules.json")
    ledger = inputs.load("recount_edges/modules.jsonl.gz")
    source = inputs.load("module_scope/source.json")
    require(report["mode"] == "modules" and report["grading"] == "joint", "full module recount required")
    for dataset in (primary["profiles"], grades, report["profiles"]):
        require(set(dataset) == {"t", "g"}, "module profiles")
    same(parent_digest, report["excerpt_executions_sha256"], "modules/excerpt_executions")
    for field in ("last", "executions"):
        same(primary[field], report[field], "modules/" + field)
    index(ledger, "modules")
    same(212, report["assignments"], "modules/report/assignments")
    same(212, len(ledger), "modules/ledger/assignments")
    for profile in "tg":
        wave = "modules_" + profile
        part = select(ledger, wave=wave)
        info = report["waves"][wave]
        inputs.bind(wave, info, part, module=True)
        modules.compare(wave, primary["profiles"][profile], grades[profile], part,
                        info, report["profiles"][profile], select(excerpts, profile=profile),
                        source, origin)
    same(digest(inputs.load("module_scope/executions.json.gz", raw=True)),
         report["executions_sha256"], "modules/executions_sha256")


def verify(study, root=ROOT):
    require(study in ("transfer", "modules"), "unknown study")
    inputs = Inputs(root)
    origin = inputs.load("upstream/provenance.json")
    ledger, execution_digest = transfer(inputs, origin)
    same(digest(inputs.load("transfer/executions.json.gz", raw=True)), execution_digest,
         "transfer/executions_sha256")
    result = dict(transfer=dict(assignments=len(ledger), edits=1440, choices=2880, profiles=2,
                                projects=10, recount_cells=2*11*3*23))
    if study == "modules":
        whole_modules(inputs, origin, ledger, execution_digest)
        result.update(modules=dict(assignments=212, edits=168, locations=44, profiles=2,
                                   matched_excerpt_edits=168))
    return dict(checked=result, discrepancies=0, sha256_uncompressed=inputs.hashes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=("transfer", "modules"))
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--output", type=Path, help="Save a new matching report")
    group.add_argument("--check", type=Path, help="Check an existing matching report")
    args = parser.parse_args()
    try:
        result = verify(args.study)
        if args.check:
            same(read(args.check.read_bytes()), result, "saved comparison")
        raw = json.dumps(result, indent=2, sort_keys=True, allow_nan=False)
        if args.output:
            with args.output.open("x", encoding="utf-8") as f:
                print(raw, file=f)
        else:
            print(raw)
    except (ValueError, TypeError, KeyError, IndexError, OSError, EOFError, zlib.error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
