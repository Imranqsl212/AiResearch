"""Post-readout analysis of repeats and an unrun private reissue design."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from math import sqrt
from pathlib import Path

from ..panel_score import observations
from ..record import ROOT, RUNS, check
from .construct import verify
from .fit import ANCHORS, DECK, FULL, N, REPEATED, exact_fit, fixed, fitter, positions
from .verify import check_game, draws

HERE = Path(__file__).resolve().parent
VIEW = {("both", "raw"): "code", ("map", "raw"): "map", ("both", "flags"): "flags"}
STEMS = {r["id"]: i for i, r in enumerate(DECK)}
LOCKED = [1 + N*(i in REPEATED) for i in range(N)]


def collect(rows):
    """Check actual prompt duplications and group distinct histories by context."""
    check(len(rows) == 3680 and all(r["valid"] for r in rows), "incomplete profile")
    prompts, contexts, counts = defaultdict(list), defaultdict(dict), Counter()
    for r in rows:
        prompts[r["prompt"]].append(r)
        view = VIEW.get((r["kind"], r["arm"]))
        if view is None:
            continue
        name = f"{r['task']}/{r['start']}{r['producer']}"
        block = contexts[view, name]
        i = STEMS[r["row"]]
        check(i not in block and type(r["follows"]) is bool, "duplicated or missing label")
        block[i] = r
    check(len(prompts) == 3456 and len(contexts) == 48, "profile shape")
    for group in prompts.values():
        if len(group) == 1:
            continue
        check(len(group) == 2, "unexpected repeat multiplicity")
        a, b = sorted(group, key=lambda r: r["arm"].startswith("repeat-"))
        check(a["answer"] == b["answer"], "repeat answers differ")
        if a["arm"] == b["arm"] == "tie":
            counts["tie"] += 1
        else:
            check(b["arm"] == "repeat-"+a["arm"] and b["row"] == a["row"], "repeat arm")
            counts[VIEW[a["kind"], a["arm"]]] += 1
    check(counts == {"code": 64, "map": 64, "flags": 64, "tie": 32}, "repeat counts")
    labels = {}
    for key, block in contexts.items():
        check(set(block) == set(range(N)), "history omission")
        repeated = tuple(i for i in range(N) if len(prompts[block[i]["prompt"]]) == 2)
        check(repeated == REPEATED, "repeated subset changed")
        labels[key] = sum(1 << i for i, r in block.items() if r["follows"])
    return labels, dict(counts)


def distances(labels):
    flat = labels == 0 or labels.bit_count() == N
    if flat:
        return [0, 0, 0, 0], []
    oracle = fitter(labels)
    free = oracle([1]*N)[0]
    pinned, changed = oracle(LOCKED)
    check(not changed & ANCHORS and pinned == changed.bit_count(), "locked repeat disagreement")
    check(exact_fit(labels ^ changed), "invalid locked witness")
    return [fixed(labels), fixed(labels, ANCHORS), free, pinned], [i+1 for i in positions(changed)]


def precision(n):
    """Independent pairs, with extra common flip assumptions only for flip benchmarks."""
    discordance = 1 - .05**(1/n)
    return dict(pairs=n, discordance_upper=round(discordance, 9),
                flip_upper=round((1-sqrt(1-2*discordance))/2, 9),
                zero_at_one_pct=round(float(Fraction(4901, 5000)**n), 9))


def raw_bounds():
    """Unconditional chance of disagreement between two fresh iid issuances."""
    paired, total = len(REPEATED)*16, N*16
    upper = 1 - .05**(1/paired)
    return dict(selected=paired, total=total, unselected=total-paired,
                certain_repeat_agreement_numerator=(total-paired)//2,
                overall_upper_given_zero=round(((total-paired)/2+paired*upper)/total, 9))


def analyze(k, reference, saved):
    labels, counts = collect(observations(k))
    blocks = {}
    matrices = {v: [] for v in VIEW.values()}
    values = {}
    games = {}
    for (view, name), label in sorted(labels.items()):
        delta, witness = distances(label)
        matrices[view].append(delta)
        primary = reference["decks"][view]["blocks"]
        row, = [r for r in primary if f"{r['task']}/{r['start']}{r['producer']}" == name]
        check((delta[0], delta[2]) == (row["fixed_errors"][4], row["adaptive_errors"][4]),
              "free distance mismatch")
        if view != "code":
            continue
        rate = Fraction(0)
        if delta[2]:
            if saved is None:
                from .search import optimize
                game = optimize(label)
            else:
                check(name in saved, "missing minimax certificate")
                game = saved[name]
            rate = check_game(label, game)
            games[name] = game
        else:
            check(exact_fit(label), "claimed zero distance")
        values[name] = rate
        sparse = min(label, FULL ^ label, key=int.bit_count)
        blocks[name] = dict(distances=delta, locked_adaptive_errors=witness,
                            follow_count=label.bit_count(), listed_follow=sparse == label,
                            listed_rows=[i+1 for i in positions(sparse)],
                            repeated_follow=[(label >> i) & 1 for i in REPEATED],
                            minimax=str(rate), draws_05=draws(rate, 20), draws_025=draws(rate, 40))
    if saved is not None:
        check(saved == games, "extraneous minimax certificate")
    totals = {v: [sum(column) for column in zip(*rows, strict=True)] for v, rows in matrices.items()}
    check(all(len(rows) == 16 for rows in matrices.values()), "context counts")
    best = max(values.values())
    uniform = Fraction(totals["code"][2], N*16)
    imbalanced = sum(sum(r["repeated_follow"]) != 2 for r in blocks.values())
    summary = dict(seal_sha256=sha256((RUNS/f"panel_{k}"/"seal.json").read_bytes()).hexdigest(),
                   repeat_pairs=counts, disagreements=0, totals=totals, code=blocks,
                   code_unbalanced_repeats=imbalanced,
                   code_uniform=str(uniform), uniform_draws_05=draws(uniform, 20),
                   optimal_contexts=[name for name in values if values[name] == best] if best else [],
                   minimax=str(best), minimax_draws_05=draws(best, 20), minimax_draws_025=draws(best, 40),
                   all_match_upper_at_64=round(float((1-best)**64), 9))
    return summary, games


def report(certificates):
    reference = json.loads((ROOT/"panel.json").read_bytes())
    if certificates is not None:
        check(set(certificates) == set("qgt"), "incomplete certificate set")
    profiles, games = {}, {}
    for k in "qgt":
        profiles[k], games[k] = analyze(k, reference[k], None if certificates is None else certificates[k])
    return dict(distance_order=["fixed", "fixed_locked", "adaptive", "adaptive_locked"],
                descriptive=True, future_audits_run=0, construction=verify(),
                raw_bounds=raw_bounds(),
                iid_sensitivity=[precision(n) for n in (64, 192, 224)], profiles=profiles), games
