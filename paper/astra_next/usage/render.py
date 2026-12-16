"""Plain Markdown views of the machine-readable audit."""
from .protocols import PROFILES


def elapsed(us):
    return f"{us / 1_000_000:,.3f}"


def markdown(audit):
    mode, waves = audit["mode"], audit["waves"]
    plan, seen = audit["totals"]["scheduled"], audit["totals"]["observed"]
    repeats = audit["duplicate_requests"]
    within = sum(w["scheduled"]["assignments"] - w["scheduled"]["distinct_requests"] for w in waves.values())
    titles = {"plans": "Frozen call budgets", "partial": "Incomplete receipt audit",
              "complete": "Sealed call and timing audit"}
    lines = [
        "# " + titles[mode], "",
        f"{len(waves)} frozen waves schedule **{plan['assignments']:,} assignments** with at most "
        f"**{plan['max_output_tokens']:,} generated tokens**. The plans contain {plan['distinct_prompts']:,} "
        f"distinct user prompts and {plan['distinct_requests']:,} distinct wire requests. "
        f"{within:,} repeat occurrences fall within waves and {repeats['extra_assignments'] - within:,} "
        "cross wave boundaries. All remain in the budget.", "",
    ]
    for gate in audit["conditional_studies"]:
        lines += [f"These totals include {gate['assignments']:,} conditional assignments in "
                  f"{', '.join(gate['waves'])}, capped at {gate['max_output_tokens']:,} generated tokens. "
                  f"The first call across these profiles must precede {gate['first_before_utc']}.", ""]
        if gate["started_before_cutoff"] is False or gate["earlier_receipts_finished_by_start"] is False:
            lines += ["**Review the launch window.** The recorded timing conflicts with the conditional plan.", ""]
    if mode == "plans":
        lines += ["This view checks the plans alone. It makes no claim about dispatch or completion.", ""]
    elif mode == "partial":
        missing = ", ".join(audit["unsealed"]) or "none"
        lines += [f"**Partial mode.** Waves without seals are {missing}. Their actual usage is unknown. "
                  "All measured quantities below cover sealed waves only.", ""]
    if audit["outside_protocol_registry"]:
        lines += ["Only generic checks apply to " + ", ".join(audit["outside_protocol_registry"]) + ".", ""]
    if seen:
        ctx = seen["context"]
        lat = seen["client_monotonic_us"]
        at = ctx["observed_at_context"] + ctx["observed_over_context"]
        risk = ctx["max_at_context"] + ctx["max_over_context"]
        phases = []
        for key, phase in seen["service"].items():
            if phase["n"]:
                phases.append(f"{key[:-3]} {phase['sum'] / 1_000_000_000:,.3f} s over {phase['n']:,} calls")
        lines += [
            f"**{seen['receipts']:,} sealed calls** report {seen['input_tokens']['sum']:,} prompt tokens "
            f"and {seen['output_tokens']['sum']:,} decoded tokens against a covered cap of "
            f"{seen['covered_max_output_tokens']:,}. The service marked {seen['finish']['length']:,} "
            f"as `length` and {seen['finish']['stop']:,} as `stop`. "
            f"{seen['output_at_cap']:,} reached the decoding cap.", "",
            f"Across sealed calls the UTC span runs from {seen['first_start']['utc']} to "
            f"{seen['last_finish']['utc']}. In Asia/Bishkek this is {seen['first_start']['asia_bishkek']} "
            f"to {seen['last_finish']['asia_bishkek']}.", "",
            f"The {elapsed(seen['span_us'])} s span comprises {elapsed(seen['request_wall_us']['sum'])} s "
            f"inside recorded request intervals and {elapsed(seen['between_requests_us']['sum'] or 0)} s "
            f"between them. No recorded request intervals overlap. Monotonic client time totals "
            f"{elapsed(lat['sum'])} s with p50 {elapsed(lat['p50'])} s and p95 {elapsed(lat['p95'])} s.", "",
            f"Reported input plus output reaches or exceeds the context in {at:,} calls. Substituting the "
            f"full output allowance gives {risk:,}. These checks cannot prove or rule out input truncation.", "",
        ]
        if phases:
            lines += ["The service reports " + ", ".join(phases) + ". These counters can omit calls.", ""]
        if repeats["request_groups_with_multiple_receipts"]:
            lines += [f"Reported input counts differ in {repeats['groups_with_different_input_counts']:,} of "
                      f"{repeats['request_groups_with_multiple_receipts']:,} exact requests with multiple receipts. "
                      "The counters alone do not identify cache hits.", ""]
        for key, label in (("starts_before_open", "before opening"),
                           ("starts_at_or_after_close", "at or after closing")):
            flagged = [f"{name} ({w[key]})" for name, w in waves.items() if w.get(key)]
            if flagged:
                lines += [f"**Check starts {label}** in " + ", ".join(flagged) + ".", ""]
    lines += ["## Waves in freeze order", ""]
    header = "| Wave | Frozen UTC | Planned | Output cap | Unique requests |"
    divider = "|---|---|---:|---:|---:|"
    if mode != "plans":
        header += " Sealed calls | Input | Decoded | Length | Client s |"
        divider += "---:|---:|---:|---:|---:|"
    lines += [header, divider]
    for name in audit["freeze_order"]:
        w = waves[name]
        p, e = w["scheduled"], w["observed"]
        text = (f"| `{name}` | {w['frozen']['utc'][:19].replace('T', ' ')} | {p['assignments']:,} | "
                f"{p['max_output_tokens']:,} | {p['distinct_requests']:,} |")
        if mode != "plans":
            text += (f" {e['receipts']:,} | {e['input_tokens']['sum']:,} | {e['output_tokens']['sum']:,} | "
                     f"{e['finish']['length']:,} | {elapsed(e['client_monotonic_us']['sum'])} |"
                     if e else " unknown | — | — | — | — |")
        lines.append(text)
    lines += ["", "## Profile and version checks", ""]
    for profile, data in sorted(audit["profiles"].items()):
        model, manifest = PROFILES[profile]
        p = data["scheduled"]
        lines.append(f"- `{profile}` uses `{model}` with manifest `{manifest[:12]}…`, "
                     f"{p['assignments']:,} assignments and a {p['max_output_tokens']:,}-token ceiling.")
    versions = ", ".join(sorted({w["ollama"] for w in waves.values()}))
    lines += ["", f"The plans pin Ollama {versions}. Tags and local manifest digests cannot attest to the "
              "actual backend or reproducibility of each decode. Full identifiers appear in the JSON."]
    if seen:
        lines += ["", "Recorded Python versions were " + ", ".join(sorted(seen["python"])) + ". "
                  "Service timings and token counters may reflect prefix caching. The client clock also "
                  "covers request and reply handling. The [method](README.md) explains the differences."]
    return "\n".join(lines) + "\n"
