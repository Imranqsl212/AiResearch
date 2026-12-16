"""Rebuild the edition's machine-readable tables from archived records only."""
import argparse
import csv
from io import StringIO
from itertools import product
import json

from . import archive, callers, decoders, diagnostics, frame as screening, matched, pairs, sampling
from .archive import EDITION, SIDS, check

TARGET = EDITION / "results"


def csv_bytes(rows):
    """Rectangular, stable field order. Empty cells indicate unavailable observations."""
    keys = list(dict.fromkeys(k for row in rows for k in row))
    dest = StringIO(newline="")
    writer = csv.DictWriter(dest, keys, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: int(x) if isinstance(x, bool) else json.dumps(x) if isinstance(x, list)
                         else x for k, x in row.items()})
    return dest.getvalue().encode("utf-8")


def json_bytes(table):
    return (json.dumps(table, allow_nan=False, ensure_ascii=False, sort_keys=True, indent=2)
            + "\n").encode("utf-8")


def series_codes(key):
    name = key.removesuffix("_read")
    return dict(series=key, model=archive.PROFILES[name[-1]],
                interface="letter" if name.startswith("pick") else "literal",
                scoring="secondary" if key.endswith("_read") else "primary")


def identify(frame, key, block):
    project = frame[block.case]
    return dict(**series_codes(key), case=block.case, project=project["project"],
                namespace=project["owner"], installed=SIDS[block.start], shown=SIDS[block.shown])


def decisions(frame, waves, reports):
    """One row per project, scoring rule and task. No fabricated missing rows."""
    rows = []
    for series, tables in reports.items():
        blocks = waves[series.removesuffix("_read")]
        for case, info in tables["rows"].items():
            block = blocks[case]
            record = identify(frame, series, block)
            for task, cells in info.items():
                row = dict(record, task=task, **cells)
                if task == "evidence":
                    row.update(diagnostics.weighted(block, series.endswith("_read")))
                rows.append(row)
    return rows


def pair_rows(frame, waves):
    """One pair per context and task. Each mask has its own id and is recorded once."""
    rows = []
    for wave, blocks in waves.items():
        for case, block in sorted(blocks.items()):
            for flip, task in product((0, 1), pairs.ARMS):
                r = identify(frame, wave, block)
                r.update(mode_A=SIDS[flip], task=task)
                metrics = pairs.pair(block, flip, task)
                r.update(pattern=next(k for k in pairs.STATES if metrics[k]),
                         exact=metrics["exact"], correct=metrics["hits"], valid=metrics["valid"])
                arms = list(pairs.ARMS[task])
                if task == "evidence":
                    arms.append("mask")
                for slot, arm in zip(("left", "right", "masked"), arms):
                    reply = block.answers[flip, arm]
                    chosen = SIDS[reply.value] if reply.value != archive.INVALID else "invalid"
                    r[slot + "_id"] = reply.trial
                    r[slot + "_arm"] = arm
                    r[slot + "_position"] = reply.position
                    r[slot + "_binding"] = chosen
                    r[slot + "_target"] = SIDS[block.target(arm)] if arm != "mask" else "tie"
                    r[slot + "_input_tokens"] = reply.tokens
                rows.append(r)
    return rows


def assignments(frame, waves):
    blocks = waves["pickrelease_t"]
    rows = []
    for key, c in frame.items():
        b = blocks[key]
        rows.append(dict(case=key, project=c["project"], namespace=c["owner"],
                         function=c["function"], parameter=c["parameter"],
                         old_version=c["old"]["version"], new_version=c["new"]["version"],
                         base=SIDS[b.start], shown=SIDS[b.shown],
                         block=1+(min(a.position for a in b.answers.values())-1)//10,
                         neutral=b.cards["keep"], high=b.cards["high"], low=b.cards["low"],
                         same_layout=c["same_shape"], same_tree=c["matched_tree"],
                         reads_both=c["read_both"], earlier=c["overlap"],
                         single=c["unique_owner"], restricted=c["combined"]))
    return rows


def compute():
    frame, inventory, waves = archive.load()
    reports = diagnostics.all_reports(waves)
    grids, matches = matched.analyze(waves, reports)
    audit = diagnostics.profiles(waves, reports)
    readers = decoders.evaluate(waves, reports)
    traces = callers.analyze(waves)
    restrictions = diagnostics.subsets(frame, waves, reports)
    bounds = diagnostics.missingness(reports)
    transition = diagnostics.transitions(reports)
    baselines = diagnostics.shortcuts(waves["pickrelease_t"])
    limits = sampling.estimate(frame, waves, reports)
    tables = {key: {k: v for k, v in data.items() if k != "rows"}
              for key, data in reports.items()}
    estimates = dict(frame=screening.audit(frame), inventory=inventory, profiles=tables,
                     diagnostics=audit, errors=diagnostics.rejections(waves), partial=bounds,
                     coder_secondary=pairs.panel(waves[archive.PARTIAL], True)["all"],
                     seed=sampling.SEED, draws=sampling.DRAWS,
                     interfaces=transition, cards=baselines, decoder=readers,
                     callers={k: traces[k] for k in ("controls", "coverage", "outcomes", "assigned",
                                                     "local_totals")},
                     joined={k: v["totals"] for k, v in traces["selected"].items()})
    observed = pair_rows(frame, waves)
    project_rows = decisions(frame, waves, reports)
    check(len(observed) == 267*4 and len(project_rows) == 2*(6*60+27), "row completeness")
    check(sum("masked_id" in row for row in observed) == 534, "mask reuse")
    return {
        "summary.json": json_bytes(estimates),
        "matched.json": json_bytes(grids),
        "matched.csv": csv_bytes(matches),
        "resampling.json": json_bytes(limits),
        "subsets.json": json_bytes(restrictions),
        "installations.csv": csv_bytes(assignments(frame, waves)),
        "projects.csv": csv_bytes(project_rows),
        "pairs.csv": csv_bytes(observed),
        "callers.csv": csv_bytes(traces["directions"]),
        "local.csv": csv_bytes(traces["local"]),
        "package_directions.csv": csv_bytes(traces["package_directions"]),
        "selected.csv": csv_bytes([r for v in traces["selected"].values() for r in v["rows"]]),
        "suites.csv": csv_bytes([r for v in traces["selected"].values() for r in v["suites"]]),
    }


def run(write=False, target=TARGET):
    files = compute()
    if write:
        target.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        path = target / name
        if write:
            tmp = path.with_suffix(path.suffix + ".tmp")
            tmp.write_bytes(data)
            tmp.replace(path)
        check(path.read_bytes() == data, "reproduction mismatch in " + name)
    print("Reproduced", len(files), "tables from 2,670 release replies and 288 saved calls.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="replace the edition's derived tables")
    run(parser.parse_args().write)
