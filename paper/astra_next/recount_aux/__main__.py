"""Run the response-blind preflight or explicitly request sealed choice summaries."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import zlib

from . import authority, cards, clarify, forecast, priors
from .common import PROJECTS, resources
from .receipts import PINS, digest, encode, read_plan, read_sealed, require


def _run_one(wave, sealed):
    study, profile = wave.split("_")
    header, rows, fixtures = read_plan(wave)
    cases = {c["id"]: c for c in fixtures["upstream/cases.json"]}
    require(set(cases) == set(PROJECTS), "case roster")
    if study in ("clarify", "forecast"):
        module = clarify if study == "clarify" else forecast
        panel, design = cards.audit(study, rows, cases, fixtures["clarify/clients.json"])
        design["benchmark"] = module.benchmark(rows)
    else:
        module = authority if study == "authority" else priors
        design = module.audit(rows, cases, profile)
    roster = []
    for row in rows:
        assignment = {k: v for k, v in row["meta"].items() if k != "profile"}
        roster.append((row["prompt_sha256"], assignment, row["options"], row["schema"]))
    require(len({x[0] for x in roster}) == len(rows), "repeated prompt")
    fingerprint = digest(encode(sorted(roster)))
    result = dict(freeze_file_sha256=PINS[wave], plan_sha256=header["plan_sha256"],
                  model=header["model"], manifest=header["manifest"],
                  assignments=len(rows), choices=len(rows)-design.get("tickets", 0),
                  sources=len(header["sources"]), roster_sha256=fingerprint, design=design)
    if sealed:
        seal, choices = read_sealed(header, rows)
        require(len(choices) == result["choices"], "receipt denominator")
        result.update(seal=seal, resources=resources(choices),
                      invalid=sum(c.value is None for c in choices))
        if study in ("clarify", "forecast"):
            result["scores"] = module.summarize(choices, panel)
        else:
            result["scores"] = module.summarize(choices)
    return result


def run(waves, sealed=False):
    require(waves and len(waves) == len(set(waves)) and set(waves) <= set(PINS),
            "expected distinct frozen wave names")
    results, rosters, histories = {}, {}, set()
    for wave in waves:
        try:
            result = _run_one(wave, sealed)
            key = wave.split("_")[0]
            fingerprint = result["roster_sha256"]
            require(rosters.setdefault(key, fingerprint) == fingerprint, "profile roster mismatch")
            if "histories_sha256" in result["design"]:
                histories.add(result["design"]["histories_sha256"])
                require(len(histories) == 1, "clarification and forecast histories differ")
            results[wave] = result
        except (ValueError, OSError, EOFError, KeyError, TypeError, IndexError,
                OverflowError, RecursionError, zlib.error) as exc:
            raise ValueError(f"{wave} failed verification ({exc})") from exc
    return dict(mode="sealed" if sealed else "preflight", waves=results,
                assignments=sum(x["assignments"] for x in results.values()),
                choices=sum(x["choices"] for x in results.values()))


def _number(value):
    if isinstance(value, Fraction):
        return value.numerator if value.denominator == 1 else float(value)
    raise TypeError(type(value).__name__)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--preflight", action="store_true", help="plans and fixtures only")
    modes.add_argument("--sealed", action="store_true", help="require complete sealed receipts")
    parser.add_argument("waves", nargs="*", metavar="WAVE", help="default all eight frozen waves")
    parser.add_argument("--output", type=Path, help="write a new JSON file instead of stdout")
    args = parser.parse_args(argv)
    try:
        result = run(args.waves or list(PINS), args.sealed)
        report = json.dumps(result, sort_keys=True, allow_nan=False, indent=2, default=_number)
        if args.output:
            with args.output.open("x", encoding="utf-8") as handle:
                print(report, file=handle)
        else:
            print(report)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
