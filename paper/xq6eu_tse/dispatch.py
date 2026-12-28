"""Read the direct replay as data. No imports of its worker or the scoring code.

Join by recorded launch sequence, hash the prompt-to-program binding, and check
each typed observation before reconstructing risks from the new keyword calls.
The direct receipts never enter the analysis of the original experiment.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import re
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from design import ARMS, ATTEMPTS, PROFILES, clients
from records import (DEADLINE, HERE, PANEL, PIDS, SRC, Source, decode, file_hash, instant,
                     pretty, render, require, sha, tabulate, wire)
from streams import read_all

DATA = HERE / "evidence/dispatch.jsonl"
ORIGINS = {"P01": ["platform.py", 844, "uname"],
           "P15": ["isolated.py", 53, "stable"],
           "P23": ["<frozen codecs>", 918, "open"]}
FIELDS = ("risk_pct", "check_pass_pct", "missed_error_pct")
METRICS = ("reference", "override", "check", "withheld")


def index_decisions(bank):
    grouped = defaultdict(list)
    positions = set()
    for profile in PROFILES:
        for task, d in bank["main", profile].items():
            require(d.task == task and (profile, d.index) not in positions, "aliased position")
            positions.add((profile, d.index))
            if task.arm in ARMS:
                require(d.state == "valid" and d.raw is not None, "no file for this reply")
                letter = decode(d.raw)
                require(letter in ("A", "B"), "bad letter")
                chosen = task.flip if letter == "A" else 1-task.flip
                require(chosen == d.choice, "wrong assignment")
                grouped[task.pid, profile].append(d)
    require(len(positions) == 6228, "original positions")
    for key in grouped:
        grouped[key].sort(key=lambda d: d.index)
    return grouped


def jobs(by_key):
    for pid in ORIGINS:
        yield pid, "core", []
    for pid in PIDS:
        for profile in PROFILES:
            rows = by_key[pid, profile]
            size = 6 if pid == "P15" else len(rows)
            for start in range(0, len(rows), size):
                yield pid, profile, rows[start:start+size]


def check_resources(before):
    # Only four fields are carried forward into the public receipt. The
    # collector checks swap and reclaimable pages before each launch too.
    require(set(before) == {"free_mib", "mem_pct", "pressure", "cpu"}
            and all(type(x) is int for x in before.values()), "launch fields")
    minimum = {1: 28, 2: 38}.get(before["pressure"])
    require(minimum is not None and before["free_mib"] >= 6641
            and minimum <= before["mem_pct"] <= 100 and 0 <= before["cpu"] <= 65,
            "launch conditions")


def check_identity(item, c, profile, batch, support, pins, seals):
    links = [[d.task.uid(), d.prompt, d.request, d.raw, d.index, d.choice] for d in batch]
    expected = dict(pid=c.pid, profile=profile, first=batch[0].index if batch else None,
                    n=len(links), sources=c.source_hashes, **seals,
                    wheels={k: pins[k] for k in (c.name, *support)},
                    link=sha(wire([c.pid, profile, c.source_hashes, links])))
    for k, v in expected.items():
        require(wire(item[k]) == wire(v), "replay identity " + k)
    check_resources(item["before"])
    require(not item.get("issue"), "incomplete process")


def original_locator(error):
    frames = re.findall(r'File "([^"]+)", line ([0-9]+), in (\S+)', error)
    name, number, function = frames[-1]
    exception = error.rstrip().splitlines()[-1].split(":", 1)[0]
    return [Path(name).name, int(number), function], exception


def check_core(item, pid, local=None):
    require(item["exit"] == 1 and "report" not in item and "reached_output" not in item and
            item["exception"] == ATTEMPTS[pid] and item["location"] == ORIGINS[pid],
            "different initial failure " + pid)
    if local:
        require(original_locator(local[pid]) == (item["location"], item["exception"]),
                "original trace differs " + pid)


def checks(report, c):
    require(report["pid"] == c.pid and report["isolation"] == "read-only-v1"
            and report["interpreter"].startswith("3.11.") and 0 < report["cpu_ms"] <= 6000
            and 0 < report["peak_kib"] < 120*1024, "worker")
    node = ast.parse(c.spec["imports"]).body[0]
    module = (node.module if isinstance(node, ast.ImportFrom) else node.names[0].name).split(".")[0]
    require(report["target"] in (module + ".py", module + "/__init__.py"), "wheel module path")
    catalog = report["observed"]
    require(0 < len(catalog) == len({wire(x) for x in catalog}), "empty or duplicate outcome code")
    for status, value, typename, mutated in catalog:
        require(isinstance(typename, str) and "." in typename and
                all(s.isidentifier() for s in typename.split(".")) and type(mutated) is bool, "outcome type")
        if status == "raises":
            require(value in c.spec["exceptions"] and value == typename.split(".")[-1], "exception")
        else:
            require(status == "value" and re.fullmatch(r"[a-f0-9]{64}", value), "return tag")
    return catalog


def expand(catalog, indices, size, seen, counter, kind):
    require(len(indices) == size, "input coverage")
    tokens = []
    for i, pos in enumerate(indices):
        require(type(pos) is int and 0 <= pos < len(catalog), "unknown outcome index")
        seen.add(pos)
        role = ("check" if i == 0 else "withheld") if kind == "chosen" else kind
        s, value, typename, mutated = catalog[pos]
        counter[role] += 1
        counter[role + "_raises"] += int(s == "raises")
        counter[role + "_mutates"] += int(mutated)
        tokens.append((s, value, typename))
    return tokens


def registered(pair):
    return tuple(pair[:2])


def archived_tokens(src, c):
    calls = src.obj("Inputs/Executions/"+c.pid+"-0.json")["calls"]
    return [[(row["explicit"][k][0], row["explicit"][k][-1]) for row in calls] for k in (0, 1)]


def weights(t):
    require(t.arm in ARMS and t.obs in (0, 1, 2) and
            (t.rate == -1 if t.arm == "hidden" else t.rate in (1, 9)), "evidence")
    if t.obs == 2 or t.arm == "hidden":
        return (5, 5)
    return (t.rate, 10-t.rate) if t.obs == 0 else (10-t.rate, t.rate)


def impact(t, chosen, references):
    """Risk numerator in eightieths, test and joint false pass in tenths."""
    require(len(chosen) == 9 and len(references) == 2 and all(len(r) == 10 for r in references),
            "call sequence length")
    risk = passed = false_pass = 0
    detail = []
    for mass, ref in zip(weights(t), references, strict=True):
        ok = chosen[0] == ref[1]
        mismatches = [int(a != b) for a, b in zip(chosen[1:], ref[2:], strict=True)]
        risk += mass * sum(mismatches)
        passed += mass * ok
        false_pass += mass * (ok and any(mismatches))
        detail.append(dict(tenths=mass, passed=ok, hidden=mismatches))
    return (Fraction(risk, 80), Fraction(passed, 10), Fraction(false_pass, 10)), detail


def matched_rates(t, chosen, references, score):
    """Apply both stated request distributions to the very same hidden calls."""
    out = []
    for rho in (1, 9):
        law = t._replace(arm="stated", rate=rho)
        values, _ = impact(law, chosen, references)
        out.append(dict(rate_tenths=rho, request_tenths=weights(law),
                        risk=str(values[0]), passed=str(values[1]), false_pass=str(values[2])))
    for i, name in enumerate(("risk", "passed", "false_pass")):
        require(sum(Fraction(r[name]) for r in out) == 2*score[i], "hidden weighting")
    return out


def inspect_batch(report, c, profile, batch, original, entries, counts, wanted=None):
    catalog = checks(report, c)
    seen = set()
    dec = report["decisions"]
    require(len(report["reference"]) == len(report["override"]) == 2 and
            len(dec) == len(batch), "batch shape")
    ref = [expand(catalog, v, 10, seen, counts, "reference") for v in report["reference"]]
    for i, indices in enumerate(report["override"]):
        # Supplying the setting of the other file must suppress this file's default.
        opposite = expand(catalog, indices, 10, seen, counts, "override")
        require(opposite == ref[1-i], "keyword override differs")
        require([registered(x) for x in ref[i]] == original[i], "new explicit result differs")
    example = None
    for (position, chosen_file, indices), d in zip(dec, batch, strict=True):
        require(type(chosen_file) is int and type(position) is int and
                (position, chosen_file) == (d.index, d.choice), "decision binding")
        values = expand(catalog, indices, 9, seen, counts, "chosen")
        require(values == ref[chosen_file][1:], "actual selected file and explicit call differ")
        observed = [registered(v) for v in values]
        require(observed == original[chosen_file][1:], "different default call")
        measured = [[registered(x) for x in pair] for pair in ref]
        result, detail = impact(d.task, observed, measured)
        latent = matched_rates(d.task, observed, measured, result) if d.task.arm == "hidden" else None
        prior, _ = impact(d.task, original[d.choice][1:], original)
        require(result == prior, "replay changes a score")
        entries[c.pid, profile, d.task.arm].append((d, result, sum(x[0] == "raises" for x in values)))
        if wanted == (profile, position):
            example = dict(profile=profile, sequence=position, uid=d.task.uid(), prompt=d.prompt,
                           request=d.request, reply=decode(d.raw), file=chosen_file,
                           client_sha256=c.source_hashes[f"client{chosen_file}.py"],
                           check_then_withheld=values, request_details=detail, hidden_at_both_rates=latent,
                           risk=str(result[0]), passed=str(result[1]), false_pass=str(result[2]))
    require(seen == set(range(len(catalog))), "unused outcome")
    return example


def summarize(src, entries, prefix=False):
    results = []
    original = {}
    for row in src.csv("Statistics/Prospective/blocks.csv"):
        if row["profile"] in PROFILES and row["arm"] in ARMS:
            key = row["project"], row["profile"], row["arm"]
            require(key not in original, "duplicate block")
            original[key] = row
    require(len(original) == 270 and (entries.keys() <= original.keys() if prefix
                                     else entries.keys() == original.keys()), "project grid")
    for key, data in sorted(entries.items()):
        expected = original[key]
        n = len(data)
        if prefix and n < int(expected["scheduled"]):
            continue  # Do not score an incomplete arm, even if every observed reply was valid.
        require(n == int(expected["valid"]) == int(expected["scheduled"]), "block size")
        metrics = [sum(scores[k] for _, scores, _ in data)/n for k in range(3)]
        pct = [round(float(100*v), 10) for v in metrics]
        require(all(abs(x-float(expected[k])) <= 1e-10 for x, k in zip(pct, FIELDS, strict=True)),
                "archived block and fresh calls disagree")
        results.append(dict(project=key[0], profile=key[1], arm=key[2], decisions=n,
                            file_0=sum(d.choice == 0 for d, _, _ in data),
                            file_1=sum(d.choice == 1 for d, _, _ in data),
                            default_calls=n*9, raises=sum(k for _, _, k in data),
                            **dict(zip(FIELDS, pct, strict=True))))
    return results


def verify(src, path=DATA, local=None, wanted=None, *, prefix=False):
    panel = clients(src)
    by_key = index_decisions(read_all(src, panel)[0])
    pins = {r["package"]: r["sha256"] for r in src.obj(SRC+"packages.json")}
    supports = {r["project"]: r["support"].split() for r in src.csv("Statistics/Panel/reuse.csv")}
    seals = dict(panel=src.digests[PANEL], driver=src.digests[SRC+"isolated.py"],
                 plan=file_hash(HERE/"DECISION_REPLAY_PLAN.md"), collector=file_hash(HERE/"dispatch_run.py"))
    entries, counts = defaultdict(list), Counter()
    raw = path.read_bytes()
    require(raw.endswith(b"\n"), "incomplete receipt line")
    receipts = list(map(decode, raw.splitlines()))
    require(raw == b"".join(wire(r)+b"\n" for r in receipts), "noncanonical receipt")
    planned = list(jobs(by_key))
    require(len(planned) == 120 and len(ORIGINS) <= len(receipts) <= len(planned), "receipt count")
    complete = len(receipts) == len(planned)
    require(complete or prefix, "incomplete replay")
    clock = instant(DEADLINE)
    trace = None
    for line, (r, (pid, profile, batch)) in enumerate(zip(receipts, planned[:len(receipts)], strict=True), 1):
        require(clock <= instant(r["started"]) <= instant(r["ended"]), "overlapping or early process")
        clock = instant(r["ended"])
        check_identity(r, panel[pid], profile, batch, supports[pid], pins, seals)
        if profile == "core":
            check_core(r, pid, local)
            continue
        require(r["exit"] == 0 and "report" in r, "worker failed")
        result = inspect_batch(r["report"], panel[pid], profile, batch, archived_tokens(src, panel[pid]),
                               entries, counts, wanted)
        if result is not None:
            require(trace is None, "duplicate trace")
            trace = dict(result, receipt_line=line, batch_sha256=sha(wire(r)),
                         binding_sha256=r["link"], when=r["started"])
    require(wanted is None or trace is not None, "trace requires main noncontrol profile and sequence")
    decisions = sum(len(group) for _, _, group in planned[:len(receipts)])
    runs = len(receipts)-len(ORIGINS)
    require([counts[k] for k in METRICS] == [20*runs, 20*runs, decisions, 8*decisions]
            and sum(map(len, entries.values())) == decisions, "call denominators")
    blocks = summarize(src, entries, prefix)
    summary = dict(core_attempts=len(ORIGINS), batches=len(receipts)-len(ORIGINS), calls=dict(counts),
                   complete=complete, decisions=decisions, remaining=4788-decisions, blocks=len(blocks),
                   default_calls=counts["check"]+counts["withheld"],
                   total_calls=sum(counts[k] for k in METRICS),
                   receipt_sha256=sha(raw),
                   distinct_wheels=len({k for rec in receipts for k in rec["wheels"]}),
                   first=receipts[0]["started"], last=receipts[-1]["ended"],
                   peak_kib=max((rec["report"]["peak_kib"] for rec in receipts if "report" in rec), default=None),
                   minimum_free_mib=min(rec["before"]["free_mib"] for rec in receipts))
    if complete:
        require(summary["distinct_wheels"] == 36 and decisions == 4788 and len(blocks) == 270,
                "dependency and decision coverage")
    return blocks, summary, trace


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--trace", nargs=2, metavar=("PROFILE", "SEQUENCE"))
    cli.add_argument("--check", type=Path, default=DATA, help="compare another complete receipt offline")
    cli.add_argument("--progress", action="store_true",
                     help="read a strictly ordered prefix, print coverage, never publish partial results")
    cli.add_argument("--author-records", type=Path, help="check the original three tracebacks as well")
    args = cli.parse_args()
    require(not (args.progress and args.write), "a progress read must not write a result")
    extra = None
    if args.author_records:
        original = args.author_records / "executions/failures.jsonl"
        rows = list(map(decode, original.read_bytes().splitlines()))
        extra = {r["project"]: r["error"] for r in rows}
        require(len(rows) == 3 and set(extra) == set(ORIGINS), "local attempts")
    which = (args.trace[0], int(args.trace[1])) if args.trace else None
    with Source() as data:
        blocks, summary, example = verify(data, args.check, extra, which, prefix=args.progress)
    if args.progress:
        print(pretty(summary if example is None else dict(progress=summary, trace=example)).decode().rstrip())
        sys.exit(0)
    require(not args.write or args.check == DATA, "do not substitute an alternate run")
    render(HERE/"results/dispatch.csv", tabulate(blocks), args.write)
    if args.check == DATA:
        render(HERE/"results/dispatch.json", pretty(summary), args.write)
    print(pretty(summary if example is None else example).decode().rstrip())
