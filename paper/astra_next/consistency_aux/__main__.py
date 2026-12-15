"""Compare original aggregates against the saved independent recount and aligned subgroups."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path

from ..authority.score import score_wave
from ..recount_aux import cards
from ..recount_aux.common import resources
from ..recount_aux.receipts import PINS, parse, read_plan, read_sealed, require
from . import authority, clarify, forecast, priors
from .check import Audit, keys

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ("t", "g")
COUNTS = {"clarify": 1000, "forecast": 400, "authority": 304, "priors": 480}
FILES = {"clarify": "clarify/results.json.gz", "forecast": "forecast/results.json",
         "priors": "priors/results.json", "recount": "recount_aux/results.json"}


def reconcile(wave, main, independent, rows, choices, panel=None):
    study, tag = wave.split("_")
    audit = Audit(wave)
    check = audit.compare
    n = COUNTS[study]
    check("roster.assignments", independent["assignments"], n+(40 if study == "clarify" else 0))
    check("roster.choices", independent["choices"], n)
    check("roster.observed", len(choices), n)
    check("roster.invalid", independent["invalid"], sum(c.value is None for c in choices))
    costs = independent["resources"]
    audit.resources("roster.usage", costs, resources(choices))
    scores = independent["scores"]
    if study == "authority":
        check("roster.profile", main["profile"], tag)
        check("roster.wave", main["wave"], wave)
        check("roster.plan_sha256", main["plan_sha256"], independent["plan_sha256"])
        authority.cross(audit, main, scores, choices)
    elif study == "priors":
        check("roster.profile", main["profile"], tag)
        audit.resources("roster.costs", main["usage"], costs)
        priors.cross(audit, main, scores, choices)
    elif study == "forecast":
        forecast.cross(audit, main, scores, choices, panel)
    else:
        usage = main["usage"]["decision"]
        check("roster.decisions", usage["assignments"], n)
        check("roster.tickets", main["usage"]["ticket"]["assignments"], 40)
        audit.resources("roster.costs", usage, costs, 5.01e-4)
        trials = [r["trial_id"] for r in rows if r["meta"]["stage"] == "decision"]
        clarify.cross(audit, main, scores, choices, panel, trials)
    return audit.report()


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def run():
    require(all((ROOT / "runs" / name / "seal.json").is_file() for name in PINS),
            "all eight waves must be sealed before reading any choices")
    sources = {k: (ROOT / name).read_bytes() for k, name in FILES.items()}
    data = {k: parse(gzip.decompress(raw) if k == "clarify" else raw) for k, raw in sources.items()}
    data["clarify"] = data["clarify"]["models"]
    independent = data["recount"]
    keys(independent["waves"], PINS, "auxiliary roster")
    require(independent["mode"] == "sealed" and independent["choices"] == 4368 and
            independent["assignments"] == 4448, "expected eight complete sealed waves")
    data["authority"] = {t: score_wave(ROOT / "runs" / ("authority_" + t)) for t in PROFILES}
    sources["authority"] = encoded(data["authority"])
    for study in COUNTS:
        keys(data[study], PROFILES, study)
    waves = {}
    for name, saved in independent["waves"].items():
        header, rows, fixtures = read_plan(name)
        seal, choices = read_sealed(header, rows)
        require(saved["seal"] == seal and saved["freeze_file_sha256"] == PINS[name] and
                saved["plan_sha256"] == header["plan_sha256"] and saved["model"] == header["model"]
                and saved["manifest"] == header["manifest"], f"{name} archive mismatch")
        study, profile = name.split("_")
        panel = None
        if study in ("clarify", "forecast"):
            cases = {r["id"]: r for r in fixtures["upstream/cases.json"]}
            panel = cards.clients(cases, fixtures["clarify/clients.json"])
        waves[name] = reconcile(name, data[study][profile], saved, rows, choices, panel)
    report = dict(choices=4368, assignments=4448, waves=waves, discrepancies=0,
                  scalar_checks=sum(w["scalar_checks"] for w in waves.values()),
                  input_sha256={k: sha256(v).hexdigest() for k, v in sources.items()})
    return sources["authority"], report


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true", help="create both new files after agreement")
    args = p.parse_args(argv)
    try:
        original, report = run()
        outputs = {ROOT / "authority/results.json": original,
                   ROOT / "consistency_aux/results.json": encoded(report)}
        if args.write:
            require(not any(path.exists() for path in outputs), "refusing to replace an existing result")
            for path, content in outputs.items():
                with path.open("xb") as handle:
                    handle.write(content)
        for path, content in outputs.items():
            require(content == path.read_bytes(), f"{path.name} saved report differs")
        print(f"Auxiliary agreement on {report['choices']:,} choices across eight waves. "
              f"{report['scalar_checks']:,} scalar checks, zero discrepancies.")
    except (ValueError, KeyError, OSError, IndexError, ArithmeticError, TypeError, EOFError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
