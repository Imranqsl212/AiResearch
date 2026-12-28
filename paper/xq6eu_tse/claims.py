"""Bind every marked estimate to a source field and location in the two TeX files.

A literal key is a path in a derived JSON object or a CSV primary key and
field. A suffix sets fixed decimals, grouped integer, or a digest prefix.
No LaTeX, untrusted code, or external tools are executed by this script.
"""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache
import io
from pathlib import Path
import re
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from records import HERE, PIDS, decode, file_hash, render, require, tabulate

KEYS = dict(
    h1_decomposition="axis level", theoretical_headroom="project profile",
    counterfactual_results="policy", sensitivity_results="scope", operation_stress="scope",
    presentation_transitions="profile project arm axis", layout_consistency="profile project arm axis",
    check_visibility="profile project arm axis", false_pass_flows="profile arm axis",
    sequence_summary="series profile early",sequence_boundaries="series profile project",
    contrasts="profile left", projects="project", roster="project",
    risks="profile arm", controls="profile arm margin target",
    sensitivity="scope", bounds="scope", coverage="mode profile",
    pairs="profile arm axis", repeat_order="profile mode", reversals="profile shared",
    factorial="scope profile arm", redraw="arm quantity", formats="mode profile arm",
    triage="profile arm rule", suites="arm k", reader_effects="profile project",
    review_budget="profile capacity rule", response_maps="scope profile arm group",
    site_pairs="unshared nonempty", fixtures="series", layout_totals="profile arm shared",
    upstream_profiles="group profile", upstream_projects="project", cases="project",
    assertion_modes="mode", assertion_projects="project",
    cap_profiles="series group profile", cap_projects="project", cap_ranges="metric",
    cap_modes="series mode", cap_targets="project left", cap_probes="scope", cap_policy="arm",
    leave_one_out="project", reader_cases="project input_index",
    sample_b="frame scope", sample_c="frame subset", sample_operations="frame subset api",
    sample_d="frame subset analysis",
    denominators="profile arm metric", endpoints="profile method",
    order="profile metric", exact_bootstrap="unit",
    consumer_summary="source",consumer_totals="project source",consumer_orders="project source",
    consumer_risks="source arm endpoint",coordinate_totals="source method",
    mix_zero="arm scope",selection_overlap="stage",
    loader_crossings="states threshold", token_lengths="mode profile",
    file_effect="scope segment tie weighting",file_clusters="scope unit rule comparison",
    design_scenarios="n amplitude_pp mean_pp method", harness_bounds="scope",
    sort_cells="scope profile project policy", sort_risks="scope profile policy",
    sort_switches="scope profile project", sort_intervals="left right",
    sort_mixtures="scope profile", convention_limits="profile level condition",
    observer_bounds="left right profile reader condition floor",
    observer_anchors="left right profile subset contract",
    body_funnel="frame scope stage", body_totals="frame scope",
)
JSON = {"summary","mechanism","casebook","context","history","applications","runtime","upstream","assertions","exposure",
        "loader","loader_endpoint","length_summary","repeat_sensitivity","file_checks","dispatch","cap",
        "registration","reexecution","collection","public_replay","application_replay","consumers","selection","mix"}
EVIDENCE = {"registration","reexecution","collection","public_replay","application_replay"}
ALIASES = {
    "S5": "S5 released packages", "R":"S9 frame R", "E":"S9 frame E", "T":"S9 frame T",
    "first":"S9 first_E", "later":"S9 later_E"
}
INDEX = re.compile(r"\\xval\{([A-Za-z0-9_./:-]+)\}")
MAIN = ("recount", "S8/Inputs/Runs/*/result/panel/*.jsonl.gz + Inputs/Executions/* + Statistics/Panel/panel.json")


def derivation(key):
    """Root evidence and the path from input to output, beyond the final cell."""
    if key=="response_maps":
        return "response_maps", "RESPONSE_MAPS.md + "+MAIN[1]+" (post hoc fixed response rules)"
    if key.startswith("sort_"):
        return "display_order", "OBSERVER_PLAN.md + "+MAIN[1]+" (retrospective posterior order)"
    if key=="review_budget":
        return "review_budget", "REVIEW_BUDGET_PLAN.md + "+MAIN[1]+" (post hoc equal referral volume)"
    if key.startswith("observer_"):
        return "observers", ("OBSERVER_PLAN.md + "+MAIN[1]+" + S8/Statistics/Readback/*"
                             " + evidence/consumers.jsonl (reader sensitivity)")
    if key=="convention_limits":
        return "conventions", "CONVENTION_PLAN.md + sort_links.csv + "+MAIN[1]+" (retrospective)"
    if key in {"body_funnel","body_totals"}:
        return "body_contracts", ("BODY_PLAN.md + S8/Statistics/PublicBodies/* + "
                                  "S9/inputs/{roster.csv,facts/*.json.gz} + S9/results/* (historical)")
    if key in {"mechanism","h1_decomposition","theoretical_headroom","counterfactual_results",
               "sensitivity_results","operation_stress"}:
        return "mechanism", MAIN[1] + " + projects.csv, sensitivity.csv, bounds.csv and leave_one_out.csv (exploratory)"
    if key in {"presentation_transitions","layout_consistency","check_visibility","false_pass_flows"}:
        return "transitions", MAIN[1] + " (exploratory)"
    if key=="cap_policy":
        return "cap", "evidence/{cap.jsonl,assertions.jsonl,upstream.jsonl,sdist.json,dispatch.jsonl} + " + MAIN[1]
    if key=="cap" or key.startswith("cap_"):
        return "cap", "evidence/{cap.jsonl,assertions.jsonl,upstream.jsonl,sdist.json} + " + MAIN[1]
    if key in {"sequence_summary","sequence_boundaries"}:
        return "sequence", "SEQUENCE_PLAN.md + " + MAIN[1] + " (main, repeat and code-omitted order)"
    if key=="dispatch":
        return "dispatch", "evidence/dispatch.jsonl + DECISION_REPLAY_PLAN.md + " + MAIN[1]
    if key=="harness_bounds":
        return "protocol_audit", "HARNESS_PLAN.md + S8/Inputs/Executions/attempts.json + " + MAIN[1]
    if key in ("token_lengths","length_summary"):
        return "token_lengths", "evidence/{token_counts,gguf,ollama_source,marker}.json + "+MAIN[1]
    if key=="repeat_sensitivity":
        return "repeat_effects", MAIN[1]+" (main and repeat)"
    if key=="loader_endpoint":
        return "loader_endpoint", "LOADER_ENDPOINT_PLAN.md + "+MAIN[1]+" + results/loader_moves.csv (post hoc, fixed total)"
    if key.startswith("loader"):
        return "loader", "LOADER_PLAN.md + "+MAIN[1]
    if key.startswith("file_"):
        return "file_effects", "S9/inputs/{roster.csv,facts/*.json.gz} + S9/results/{A*,matched*,shared*}"
    if key=="design_scenarios":
        return "design_scenarios", "DESIGN_SCENARIOS_PLAN.md + hypothetical constants only"
    if key.startswith("consumer"):
        return "consumers", "evidence/{consumers.jsonl,consumers_repeat.jsonl,upstream.jsonl} + " + MAIN[1]
    if key.startswith("coordinate"):
        return "coordinate_audit", "evidence/{coordinates.json,consumers.jsonl,upstream.jsonl} + S8/Statistics/Panel/panel.json"
    if key.startswith("mix"):
        return "input_mix", MAIN[1]
    if key.startswith("selection"):
        return "selection", "S9/inputs/{pages/*.json,facts/*.json.gz,roster.csv} + S5/Statistics/external/inventory.csv"
    if key.startswith("sample_"):
        return "sample_audit", "S9/inputs/facts/*.json.gz + inputs/choices/*.csv + results/inventory.csv"
    if key in {"casebook", "cases"}:
        return "casebook", MAIN[1] + " + Statistics/Readback/P03.json"
    if key == "exposure":
        return "exposure", MAIN[1] + " (visible material only for the message replay)"
    if key in {"denominators","endpoints","order","exact_bootstrap"}:
        return "forward", MAIN[1] + " + Statistics/Readback/* + roster.csv for linked resampling"
    if key in {"context","reader_effects","reader_cases"}:
        return "context_audit", MAIN[1] + " + Statistics/Readback/* + Statistics/TOML/* + prior frame lists"
    if key in {"applications","site_pairs"}:
        return "applications", "S8/Statistics/{Kombu,Legacy/Witness,PublicBodies}/* + S9/results/{sites,inventory,A_fixtures,B_fixtures}.csv"
    if key.startswith("assertion"):
        return "assertions", "evidence/{assertions.jsonl,upstream.jsonl,sdist.json} + " + MAIN[1]
    if key in {"upstream","upstream_projects","upstream_profiles"}:
        return "upstream", "evidence/{sdist.json,upstream.jsonl} + " + MAIN[1]
    if key in {"history","fixtures"}:
        return "history", "Prior headline and check-7b ledgers + S5/Statistics/external/* + S6 + S8/Statistics/Legacy/* + S9/results/*"
    if key in {"factorial","redraw"}:
        return "factorial", MAIN[1]
    if key == "suites":
        return "check_design", "factorial_cells.csv + roster.csv + risks.csv from " + MAIN[1]
    if key in ("registration","collection"):
        return "provenance", "S8, OSF primary responses, registration identifiers and original local receipts"
    if key == "reexecution":
        return "reexecute", "pinned wheels and both original client orders in S8/Inputs/Executions/*"
    if key in ("public_replay","application_replay"):
        return "application_replay", "pinned inputs + S8/Statistics/{HTTPX,Kombu,Readback,TOML,PublicBodies}/*"
    return MAIN


def path_for(table):
    require(table in JSON or table in KEYS, "unknown evidence table " + table)
    return HERE/("evidence" if table in EVIDENCE else "results")/(table + (".json" if table in JSON else ".csv"))


@lru_cache(None)
def read(table):
    path = path_for(table)
    raw = path.read_bytes()
    if table in JSON:
        return decode(raw), file_hash(path)
    rows = {}
    columns = KEYS[table].split()
    for n, r in enumerate(csv.DictReader(io.StringIO(raw.decode(), newline="")), 2):
        key = tuple(r[c] for c in columns)
        require(key not in rows, f"{table} duplicate primary key {key}")
        rows[key] = (n, r)
    return rows, file_hash(path)


def lookup(key):
    base, _, spec = key.partition(":")
    table, *items = base.split("/")
    data, digest = read(table)
    if table in JSON:
        value = data
        for name in items:
            value = value[int(name)] if isinstance(value, list) else value[name]
        locator = "/" + "/".join(items)
    else:
        *ids, column = items
        if table == "fixtures":
            ids = [ALIASES[ids[0]]]
        if table == "review_budget":
            ids[1] = {"eighth":"1/8","quarter":"1/4","half":"1/2"}.get(ids[1],ids[1])
        line, r = data[tuple(ids)]
        value = r[column]
        locator = f"row {line} / {column}"
    require(value is not None and type(value) in (int,float,str) and str(value) != "",
            "missing or nonscalar evidence " + key)
    return table, path_for(table), locator, digest, value, spec


def typeset(value, spec):
    raw = str(value)
    if spec.isdigit():
        require(0 <= int(spec) <= 12, "precision")
        number = Decimal(raw).quantize(Decimal(1).scaleb(-int(spec)), rounding=ROUND_HALF_UP)
        raw = format(number or abs(number), "f")
    elif spec == "g":
        require(re.fullmatch(r"-?\d+",raw), "grouped count must be an integer")
        raw = format(int(raw), ",")
    elif spec == "h":
        require(bool(re.fullmatch("[0-9a-f]{64}", raw)), "digest")
        raw = raw[:12]
    elif spec == "utc":
        require(bool(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|\+00:00)", raw)),
                "UTC time")
        raw = raw[11:19]
    else:
        require(spec == "", "format " + spec)
    require(re.fullmatch(r"[A-Za-z0-9 .,/:_+()'-]+", raw) is not None, "unsafe TeX value " + raw)
    if re.fullmatch(r"-[0-9.,]+", raw):
        return r"\ensuremath{-" + raw[1:] + "}"
    # Separate the two quotes of an empty Python string to prevent a TeX ligature.
    return raw.replace("_", r"\_").replace("''", "'{}'")


def project_table():
    """Leave the literal selectors visible in a generated TeX table body."""
    for p in PIDS:
        keys = ["roster/"+p+"/"+c for c in ("package","version","setting","option0","option1",
                                                 "shared","check_both","different")]
        keys += ["projects/"+p+"/"+q+"_delta_pp:2" for q in ("olmo","rnj","gemma","panel")]
        cols = [p] + [r"\xval{"+k+"}" for k in keys]
        for n in (4, 5):
            cols[n] = r"\code{" + cols[n] + "}"
        yield " & ".join(cols) + r" \\"


def body(name):
    if name == "results/project_rows.tex":
        return "\n".join(project_table()) + "\n"
    return (HERE/name).read_text(encoding="utf8")


def build(sources):
    evidence, seen = [], {}
    for name in sources:
        section = "Front matter" if name in ("manuscript.tex","appendix.tex") else "Fixed roster"
        for n, line in enumerate(body(name).splitlines(), 1):
            title = re.search(r"\\(?:sub)?section\*?\{([^{}]+)\}", line)
            if title:
                section = title[1]
            keys = list(INDEX.finditer(line))
            require(line.count(r"\xval{") == len(keys), f"malformed selector at {name}:{n}")
            for item in keys:
                key = item[1]
                try:
                    table, path, locator, digest, value, spec = lookup(key)
                    formatted = typeset(value, spec)
                except (KeyError, IndexError, ValueError) as e:
                    raise ValueError(f"{name}:{n} {key}: {e}") from e
                require(seen.setdefault(key, formatted) == formatted, "conflicting results " + key)
                script, original = derivation(table)
                evidence.append(dict(key=key, document=name, section=section, line=n, column=item.start()+1,
                                     source=path.relative_to(HERE).as_posix(), location=locator, value=value,
                                     tex=formatted, source_sha256=digest, recompute=script+".py", raw_inputs=original))
    require(seen, "no values")
    defs = [r"% Generated from audited fields by claims.py. Do not edit by hand."]
    defs += [r"\expandafter\def\csname stat:"+k+r"\endcsname{"+value+"}" for k,value in sorted(seen.items())]
    return evidence, ("\n".join(defs)+"\n").encode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    documents = ["manuscript.tex", "appendix.tex", "results/project_rows.tex"]
    rows, definitions = build(documents)
    render(HERE/documents[-1], body(documents[-1]).encode(), args.write)
    render(HERE/"results/values.tex", definitions, args.write)
    render(HERE/"results/claims.csv", tabulate(rows), args.write)
    print("Checked", len(rows), "claim locations and", len(set(r["key"] for r in rows)), "unique selectors")


if __name__ == "__main__":
    main()
