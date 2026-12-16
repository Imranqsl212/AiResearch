"""Audit frozen screens and module plans, or explicitly replay one family of sealed receipts."""
import argparse
import gzip
import json
from pathlib import Path
import zlib

from . import modules, routing, screens
from .receipts import PINS, ROOT, encode, fingerprint, load_plan, require, sealed


def run(mode):
    families = {"preflight": ("cal", "screen", "modules"),
                "screens": ("cal", "screen"), "modules": ("modules",)}[mode]
    report = dict(mode=mode, waves={}, assignments=0)
    plans, replies, rosters, ledger = {}, {}, {}, []
    for wave, pin in PINS.items():
        study = wave.split("_")[0]
        if study not in families:
            continue
        h, rows = plans[wave] = load_plan(wave)
        roster = fingerprint(sorted((r["prompt_sha256"], r["meta"], r["schema"], r["options"]) for r in rows))
        require(rosters.setdefault(study, roster) == roster, f"{study} profile mismatch")
        info = report["waves"][wave] = dict(model=h["model"], manifest=h["manifest"], assignments=len(rows),
            freeze_file_sha256=pin, plan_sha256=h["plan_sha256"], roster_sha256=roster)
        report["assignments"] += len(rows)
        if study == "modules":
            weights = modules.Inputs(h).audit(rows)
            info.update(edits=len(weights), locations=len(rows)-len(weights))
        else:
            info.update(references=len(screens.programs(study, rows)), tests_per_file=len(screens.INPUTS[study]))
    if mode == "preflight":
        return report, ledger

    missing = [w for w in plans if not (ROOT / "runs" / w / "seal.json").is_file()]
    require(not missing, f"sealed waves {len(plans)-len(missing)}/{len(plans)}, "
            f"withholding summaries until sealed: {', '.join(missing)}")
    for wave, (h, rows) in plans.items():
        seal, ends = sealed(ROOT / "runs" / wave, h, rows)
        replies[wave] = ends
        report["waves"][wave].update(seal=seal, length=sum(e["finish"] == "length" for e in ends),
            max_input_tokens=max(e["input_tokens"] for e in ends),
            max_output_tokens=max(e["output_tokens"] for e in ends))
    replay = screens.replay if mode == "screens" else routing.replay
    replay(plans, replies, report, ledger)
    require(len(ledger) == len({r["trial_id"] for r in ledger}) == report["assignments"], "ledger coverage")
    return report, ledger


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    for name in ("preflight", "screens", "modules"):
        modes.add_argument("--" + name, action="store_const", const=name, dest="mode")
    parser.add_argument("--output", type=Path, help="new JSON report file, defaults to stdout")
    parser.add_argument("--ledger", type=Path, help="new gzip JSONL file, one row per sealed trial")
    args = parser.parse_args(argv)
    if args.ledger and args.mode == "preflight":
        parser.error("a ledger requires sealed trials")
    paths = [p.resolve() for p in (args.output, args.ledger) if p]
    if len(paths) != len(set(paths)) or any(p.exists() for p in paths):
        parser.error("choose distinct new paths")
    try:
        report, ledger = run(args.mode)
        output = json.dumps(report, indent=2, sort_keys=True, allow_nan=False)
        if args.ledger:
            with args.ledger.open("xb") as f:
                f.write(gzip.compress(b"".join(encode(row) + b"\n" for row in ledger), mtime=0))
        if args.output:
            with args.output.open("x", encoding="utf-8") as f:
                print(output, file=f)
        else:
            print(output)
    except (ValueError, OSError, EOFError, KeyError, TypeError, IndexError,
            OverflowError, RecursionError, zlib.error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
