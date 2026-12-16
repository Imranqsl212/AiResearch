"""Descriptive accounting. All durations are integers in the unit named by the key."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from itertools import groupby

from .protocols import DOCUMENTS
from .reader import digest, encode, require, utc

# Civil offset throughout this study. No system or third-party time-zone database needed.
BISHKEK = timezone(timedelta(hours=6), "Asia/Bishkek")
US = timedelta(microseconds=1)


def summary(values):
    """Nearest-rank empirical quantiles. Missing optional counters are never imputed."""
    values = list(values)
    present = sorted(v for v in values if v is not None)
    n = len(present)
    result = {"n": n, "missing": len(values) - n, "sum": sum(present) if n else None}
    if n:
        result.update(min=present[0], p50=present[(n - 1) // 2],
                      p95=present[(95 * n - 1) // 100], max=present[-1])
    return result


def stamps(value):
    return {"utc": value.isoformat(timespec="microseconds"),
            "asia_bishkek": value.astimezone(BISHKEK).isoformat(timespec="microseconds")}


def scheduled(rows):
    return {"assignments": len(rows), "max_output_tokens": sum(r.setting[2] for r in rows),
            "prompt_utf8_bytes": summary(r.nbytes for r in rows),
            "distinct_prompts": len({r.prompt for r in rows}),
            "distinct_requests": len({r.request for r in rows})}


def measured(pairs):
    if not pairs:
        return None
    items = [e for _, e in pairs]
    # Sorting request intervals, not whole waves, permits intentional interleaving.
    ordered = sorted(items, key=lambda e: (e.start, e.end))
    wall = [(e.end - e.start) // US for e in items]
    gaps = [(b.start - a.end) // US for a, b in zip(ordered, ordered[1:])]
    require(all(g >= 0 for g in gaps), "overlapping request intervals across waves")
    span = (ordered[-1].end - ordered[0].start) // US
    require(span == sum(wall) + sum(gaps), "wall span accounting")
    headroom = [r.setting[1] - e.input_tokens - e.output_tokens for r, e in pairs]
    reserve = [r.setting[1] - e.input_tokens - r.setting[2] for r, e in pairs]
    residuals = [w - e.elapsed_us for w, e in zip(wall, items)]
    return {
        "receipts": len(items),
        "covered_max_output_tokens": sum(r.setting[2] for r, e in pairs),
        "input_tokens": summary(e.input_tokens for e in items),
        "output_tokens": summary(e.output_tokens for e in items),
        "finish": {reason: sum(e.finish == reason for e in items) for reason in ("stop", "length")},
        "output_at_cap": sum(e.output_tokens == r.setting[2] for r, e in pairs),
        "length_below_cap": sum(e.finish == "length" and e.output_tokens < r.setting[2] for r, e in pairs),
        "zero_output": sum(e.output_tokens == 0 for e in items),
        "context": {
            "min_remaining_at_observed_output": min(headroom),
            "min_remaining_at_max_output": min(reserve),
            "input_at_context_minus_one": sum(e.input_tokens == r.setting[1] - 1 for r, e in pairs),
            "observed_at_context": headroom.count(0),
            "observed_over_context": sum(n < 0 for n in headroom),
            "max_at_context": reserve.count(0),
            "max_over_context": sum(n < 0 for n in reserve),
        },
        "python": dict(Counter(e.python for e in items)),
        "first_start": stamps(ordered[0].start),
        "last_finish": stamps(ordered[-1].end),
        "starts_by_day_utc": dict(Counter(e.start.date().isoformat() for e in items)),
        "starts_by_day_asia_bishkek": dict(Counter(e.start.astimezone(BISHKEK).date().isoformat() for e in items)),
        "span_us": span, "request_wall_us": summary(wall), "between_requests_us": summary(gaps),
        "client_monotonic_us": summary(e.elapsed_us for e in items),
        "wall_minus_client_us": summary(residuals), "client_longer_than_wall": sum(n < 0 for n in residuals),
        "service": {key: summary(getattr(e, key) for e in items) for key in ("load_ns", "prefill_ns", "decode_ns")},
    }


def duplicates(entries):
    """Count repeated wire bodies without merging distinct assignments."""
    groups = defaultdict(list)
    for wave, row, event in entries:
        groups[row.request].append((wave.name, row.arm, event))
    patterns = Counter()
    comparable = changed = 0
    for group in groups.values():
        if len(group) < 2:
            continue
        patterns[tuple(sorted((wave, arm) for wave, arm, _ in group))] += 1
        observed = [event.input_tokens for _, _, event in group if event is not None]
        comparable += len(observed) >= 2
        changed += len(set(observed)) > 1
    return {
        "extra_assignments": len(entries) - len(groups), "repeated_requests": sum(patterns.values()),
        "request_groups_with_multiple_receipts": comparable if any(e for _, _, e in entries) else None,
        "groups_with_different_input_counts": changed if comparable else None,
        "patterns": [{"assignments": [{"wave": w, "arm": a} for w, a in pattern], "requests": n}
                     for pattern, n in sorted(patterns.items())],
    }


def scope(entries):
    pairs = [(row, event) for _, row, event in entries if event is not None]
    return {"scheduled": scheduled([row for _, row, _ in entries]), "observed": measured(pairs)}


def settings(entries):
    groups = defaultdict(list)
    for entry in entries:
        groups[entry[1].setting].append(entry)
    return [{"schema": kind, "num_ctx": ctx, "num_predict": cap, **scope(group)}
            for (kind, ctx, cap), group in sorted(groups.items())]


def wave_summary(wave, entries, mode):
    h, study = wave.header, wave.study
    opens, closes = (study.opens, study.closes) if study else (None, None)
    checked = ["record.py", "collect.py"]
    if study and study.design in DOCUMENTS:
        checked.append(DOCUMENTS[study.design])
    info = {
        "profile": wave.profile, "design": h["design"], "protocol_checked": bool(study),
        "frozen": stamps(utc(h["frozen_utc"])), "opens_utc": opens, "closes_utc": closes,
        "seed": h["seed"], "ollama": h["ollama"], "model": h["model"], "manifest": h["manifest"],
        "freeze_sha256": digest(encode(h)), "plan_sha256": h["plan_sha256"],
        "events_sha256": wave.events_sha256,
        "checked_sources": {k: h["sources"][k] for k in checked},
        "status": "unchecked" if mode == "plans" else ("sealed" if wave.receipts else "unsealed"),
        "settings": settings(entries), **scope(entries),
    }
    if wave.receipts:
        for key, bound, cmp in (("starts_before_open", opens, lambda a, b: a < b),
                                ("starts_at_or_after_close", closes, lambda a, b: a >= b)):
            info[key] = sum(cmp(e.start, datetime.fromisoformat(bound)) for e in wave.receipts) if bound else None
        info["finishes_after_close"] = (sum(e.end > datetime.fromisoformat(closes) for e in wave.receipts)
                                        if closes else None)
    return info


def conditional_studies(waves):
    """A shared launch deadline applies to the first request across all participating profiles."""
    results = []
    studies = {w.study.design: w.study for w in waves if w.study and w.study.first_before}
    for study in studies.values():
        batch = [w for w in waves if w.study == study]
        first_freeze = min(w.header["frozen_utc"] for w in batch)
        earlier = [w for w in waves if w.header["frozen_utc"] < first_freeze]
        first = (min(w.receipts[0].start for w in batch) if all(w.receipts for w in batch) else None)
        last = (max(w.receipts[-1].end for w in earlier) if earlier and all(w.receipts for w in earlier) else None)
        results.append({
            "design": study.design, "waves": sorted(w.name for w in batch),
            "assignments": sum(len(w.rows) for w in batch),
            "max_output_tokens": sum(w.header["maximum_output_tokens"] for w in batch),
            "first_before_utc": study.first_before,
            "first_start": stamps(first) if first else None,
            "started_before_cutoff": first < datetime.fromisoformat(study.first_before) if first else None,
            "earlier_waves_last_finish": stamps(last) if last else None,
            "earlier_receipts_finished_by_start": last <= first if last and first else None,
        })
    return results


def chronology(entries):
    ordered = sorted((entry for entry in entries if entry[2] is not None),
                     key=lambda t: (t[2].start, t[2].end, t[0].name, t[1].position))
    blocks = []
    for wave, group in groupby(ordered, key=lambda t: t[0].name):
        block = list(group)
        _, first, start = block[0]
        _, last, end = block[-1]
        require(last.position - first.position + 1 == len(block), "non-contiguous wave positions")
        blocks.append({"wave": wave, "first_position": first.position, "last_position": last.position,
                       "first_start_utc": start.start.isoformat(timespec="microseconds"),
                       "last_finish_utc": end.end.isoformat(timespec="microseconds")})
    return blocks


def report(waves, mode):
    waves = sorted(waves, key=lambda w: (w.header["frozen_utc"], w.name))
    by_wave, by_profile, all_entries = {}, defaultdict(list), []
    for wave in waves:
        events = wave.receipts if wave.receipts is not None else [None] * len(wave.rows)
        entries = [(wave, row, event) for row, event in zip(wave.rows, events, strict=True)]
        by_wave[wave.name] = wave_summary(wave, entries, mode)
        by_profile[wave.profile].extend(entries)
        all_entries.extend(entries)
    output = {
        "format": 1, "mode": mode, "wave_count": len(waves),
        "unsealed": [w.name for w in waves if w.receipts is None] if mode != "plans" else None,
        "outside_protocol_registry": [w.name for w in waves if not w.study],
        "freeze_order": [w.name for w in waves],
        "conditional_studies": conditional_studies(waves),
        "profiles": {p: scope(entries) for p, entries in sorted(by_profile.items())},
        "totals": scope(all_entries), "settings": settings(all_entries), "waves": by_wave,
        "duplicate_requests": duplicates(all_entries),
        "chronological_blocks": chronology(all_entries) if mode != "plans" else None,
    }
    return output
