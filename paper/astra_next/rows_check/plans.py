"""Plan-only reconstruction. No seals, response archives or scoring modules."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import comb
from pathlib import Path

from .history import ARMS, NAMES, Context
from .records import Roster, decode, pack, read, require, sha, utc

ROOT = Path(__file__).resolve().parents[1]
START = "2026-12-16T14:50:00+00:00"
STOP = "2026-12-16T17:05:00+00:00"
STUDY = "complete-c35-executions-v1"
CELLS = [comb(10, count) for count in range(11)]


def prior_paths(root):
    for family in "cal screen panel authority clarify crossed cycle forecast js_transfer modules priors transfer".split():
        profiles = "gq" if family == "cal" else "gqt" if family in ("screen", "panel", "cycle") else "gt"
        for p in profiles:
            yield root / "runs" / f"{family}_{p}"
    for family in ("bridge", "identity", "migrations", "pivots", "reissue", "wording"):
        for p in "gt":
            wave = {"migrations": "migrate", "pivots": "pivot"}.get(family, family)
            yield root / family / "rosters" / f"{wave}_{p}"


def index_priors(root):
    hits = defaultdict(list)
    references, headers = {}, {}
    total = budget = 0
    last = None
    for path in prior_paths(root):
        roster = Roster.load(path)
        stamp = utc(roster.header["frozen_utc"])
        last = stamp if last is None else max(last, stamp)
        headers[path.name] = roster.freeze_sha
        if path.name in {f"{s}_{p}" for s in ("panel", "cycle", "reissue") for p in "gt"}:
            references[path.name] = roster
        total += len(roster.rows)
        budget += roster.header["maximum_output_tokens"]
        for row in roster.rows:
            hits[row["prompt_sha256"]].append((path.name, row["request_sha256"]))
    require((len(headers), total, budget) == (39, 39678, 4523392), "prior plan set")
    prior = {"assigned": total, "freeze_sha256": headers, "maximum_output_tokens": budget,
             "distinct_prompt_sha256": len(hits)}
    return prior, references, hits, last


def key(*parts):
    return sha(pack([STUDY, 20261215, *parts]))


def serial_order():
    order = []
    # Use the median order statistic as a cutoff. Exactly eight rounds start with g.
    scores = [key("first", b) for b in range(16)]
    barrier = sorted(scores)[8]
    for b, score in enumerate(scores):
        for p in ("gt" if score < barrier else "tg"):
            order.append([f"rows_{p}", b * 128, min(b * 128 + 128, 2047)])
    return order


def mask_order(context):
    """Rank the displayed masks directly. No underlying panel permutation is needed."""
    p = context.tie.profile
    batches = [[] for _ in range(16)]
    for j, arm in enumerate(ARMS):
        choices = []
        for x in range(1024):
            if j == 1 and x == context.tie.masks[1]:
                continue
            bits = format(x, "010b")
            choices.append((key(p, arm, bits), bits))
        for i, (_, bits) in enumerate(sorted(choices)):
            b = i // 64
            masks = list(context.tie.masks)
            masks[j] = int(bits, 2)
            batches[b].append((key(p, "mix", b, [arm, bits]), tuple(masks)))
    return [pair for batch in batches for _, pair in sorted(batch)]


def check_header(roster, panel, preflight_hash, previous_stamp):
    h = roster.header
    require(all(h[k] == panel.header[k] for k in ("model", "manifest", "ollama", "seed"))
            and previous_stamp <= utc(h["frozen_utc"]) < utc(START)
            and h["sources"]["full_rows/preflight.json"] == preflight_hash
            and h["design"] == {"name": STUDY, "order": sha(pack(serial_order())),
                                "start_before": START, "stop_utc": STOP}, "registration mismatch")


def reconstruct(ctx, roster=None):
    """Check each observed message, derive all metadata and validate the entire plan digest."""
    histories, raw = [], bytearray()
    masks = mask_order(ctx)
    require(len(masks) == len(set(masks)) == 2047, "bad distinct mask count")
    if roster is not None:
        require(len(roster.rows) == len(masks), "wrong plan size")
    for i, pair in enumerate(masks):
        message = ctx.tie.render(pair)
        if roster is not None:
            actual = roster.rows[i]
            require(actual["prompt"] == message, f"wrong user message or order at {i+1}")
            message = actual["prompt"]
        h, row = ctx.inspect(message, i)
        require((h.active, h.unrelated) == pair, "mask round trip")
        line = pack(row)
        if roster is not None:
            require(line == pack(actual), f"metadata or trial drift at {i+1}")
        raw.extend(line + b"\n")
        histories.append(h)
    require(sum(h.anchor for h in histories) == 1, "nonunique intersection")
    for arm in ARMS:
        coordinates = [getattr(h, arm) for h in histories if h.arm == arm or h.anchor]
        require(sorted(coordinates) == list(range(1024)), f"incomplete {arm} histories")
    return histories, sha(raw)


def profile_report(ctx, histories, digest, reissue, hits):
    p = ctx.tie.profile
    old = {r["trial_id"]: r for r in ctx.originals.values()}
    for r in reissue.rows:
        original = old[r["meta"]["source"]]
        require(original["request_sha256"] == r["request_sha256"] and
                original["meta"]["row"] == f"quad60-{r['meta']['row']:03}", "bad reissue source")
    prompt_counts, request_counts = Counter(), Counter()
    seen, original_ids, primary = set(), set(), []
    triggers = {k: Counter() for k in ("simple", "shared", "different")}
    for h in histories:
        previous = hits.get(h.prompt, ())
        if previous:
            seen.add(h.prompt)
        if h.original is not None:
            require(h.wire == ctx.originals[h.active]["request_sha256"], "panel request changed")
            original_ids.add(h.original)
        for source, wire in previous:
            prompt_counts[source] += 1
            if wire == h.wire:
                request_counts[source] += 1
        if h.primary:
            require(not previous, "primary prompt appears in earlier plan")
            primary.append(h)
            q = str(h.active.bit_count())
            f = h.guesses
            triggers["simple"][q] += f["constant"] != f["simple"]
            triggers["shared"][q] += f["constant"] != f["shared"]
            triggers["different"][q] += f["shared"] != f["simple"]
    by_q = Counter(str(h.active.bit_count()) for h in primary)
    require(by_q == {"4": 180, "6": 180} and len(original_ids) == 60 and len(seen) == 67,
            "wrong novel or repeated support")
    require(request_counts == {f"panel_{p}": 72, f"cycle_{p}": 6,
                               f"reissue_{p}": 76 if p == "g" else 54}, "previous occurrence totals")
    return {"distinct": len({h.prompt for h in histories}), "original": len(original_ids),
            "no_prior_prompt": len(histories) - len(seen), "other_prior": len(seen) - len(original_ids),
            "fixed_masks": {k: f"{v:010b}" for k, v in zip(ARMS, ctx.tie.masks, strict=True)},
            "plan_sha256": digest, "prior_prompt_occurrences": prompt_counts,
            "prior_wire_occurrences": request_counts,
            "primary": {"by_q": by_q, "previous_prompt_hits": 0, "triggers": triggers,
                        "sorted_prompt_hashes_sha256": sha(pack(sorted(h.prompt for h in primary)))}}


@dataclass
class Study:
    references: dict
    new: dict
    histories: dict
    report: dict


def verify(root=ROOT, *, preview=False):
    source = root / "full_rows"
    preflight = read(source / "preflight.json")
    previous, references, hits, latest = index_priors(root)
    rosters, histories, profiles = {}, {}, {}
    for p in "gt":
        panel = references["panel_" + p]
        ctx = Context.from_panel(p, panel)
        if not preview:
            rosters[p] = Roster.load(source / "rosters" / ("rows_" + p))
            check_header(rosters[p], panel, sha(preflight), latest)
        histories[p], digest = reconstruct(ctx, rosters.get(p))
        profiles[p] = profile_report(ctx, histories[p], digest, references["reissue_" + p], hits)
    n = len({h.prompt for group in histories.values() for h in group})
    require(n == 4094, "unexpected overlap between profiles")
    cap = 32 * n
    report = {"profiles": profiles, "previous": previous, "attempts": n, "conditional": True,
              "assigned_rosters": len(previous["freeze_sha256"]) + len(profiles),
              "maximum_output_tokens": cap, "combined": previous["assigned"] + n,
              "combined_cap": previous["maximum_output_tokens"] + cap,
              "arm_sizes_by_q": CELLS, "schedule": serial_order()}
    require(pack(report) == pack(decode(preflight)), "independent preflight disagrees")
    return Study(references, rosters, histories, report)


def describe(study):
    profiles = {}
    for p, hs in study.histories.items():
        context = Context.from_panel(p, study.references["panel_" + p])
        d = context.tie
        producer = d.labels.index("B")
        (position, anchor), = [(i, h) for i, h in enumerate(hs, 1) if h.anchor]
        profiles[p] = {
            **study.report["profiles"][p],
            "context": {"model": context.model, "labels": d.labels, "producer": producer,
                        "producer_letter": d.labels[producer], "installed": d.labels[0],
                        "active_runner": NAMES[producer], "active_request": d.requested[0]},
            "intersection": {"assigned_to": anchor.arm, "position": position,
                             "prompt_sha256": anchor.prompt},
            "primary_predictions": {name: Counter(h.guesses[name] for h in hs if h.primary)
                                    for name in ("simple", "constant", "shared")}}
    return {"mode": "plans" if study.new else "preview", "preflight_matches": True,
            "prior_plans": len(study.report["previous"]["freeze_sha256"]),
            "first_profile_by_round": [wave[-1] for wave, _, _ in study.report["schedule"][::2]],
            "profiles": profiles}
