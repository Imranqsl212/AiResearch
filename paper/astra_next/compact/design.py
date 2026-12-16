"""Rebuild the four compact-edit plans and check against prior transfer plans only."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from datetime import datetime
import gzip
from itertools import product
import json
from pathlib import Path

from ..profiles import PROFILES
from ..record import (ROOT, SEED, build, check, create, digest, dump, frozen, lines,
                      obj_hash, trial, utc)
from ..transfer import plan as transfer
from ..usage.reader import assignment, regular, utc as timestamp


HERE = Path(__file__).resolve().parent
ROSTERS = HERE / "rosters"
PREFLIGHT = HERE / "preflight.json"
NAME = "compact-python-pairs-v1"
START_BEFORE = "2026-12-16T17:15:00+00:00"
STOP = "2026-12-16T18:55:00+00:00"
WAVES = ("toy_g", "toy_t", "compact_g", "compact_t")
N, TOY_N, BLOCK = 320, 8, 32
TOTAL = 2 * (N + TOY_N)
CTX, LIMIT = 4096, 384
ARMS = tuple(("raw", n, None) for n in (1, 4, 5, 6, 9)) + (
    ("masked", None, None), ("confirmed", 5, 0), ("confirmed", 5, 1))
WILLIAMS = (0, 1, 7, 2, 6, 3, 5, 4)
JOIN = ("uid", "start", "producer", "labels", "view", "n", "confirmation")
STRICT_PRESERVED = {"g": 32, "t": 28}

DECISION = "Use the most likely requested behavior. At a tie either behavior is acceptable.\n"
ACTION = (
    'Return only a JSON array of ["search text","replacement text"] pairs. '
    "Return [] if the installed function already implements the required behavior. "
    "Otherwise give short, literal edits to this function. Each search must be nonempty "
    "and occur exactly once in the original function, from def through its last line "
    "excluding the final newline. Searches must not overlap. All edits apply at once. "
    "Keep the function name, parameter names, order and which arguments are optional. "
    "Default values and the body may change. Honor explicit options. "
    "Use only the available imports and constants."
)

# Public, unrelated fixtures for transport. No alternative program is stored here.
TOYS = {
    "T01": dict(entry="reward", source="def reward(n):\n    return n + 2\n",
                contracts=("Return the input integer increased by two.",
                           "Return the input integer increased by five."),
                labels="AB", start=0),
    "T02": dict(entry="mark", source='def mark(word):\n    return "<" + word + ">"\n',
                contracts=("Wrap the word in square brackets.", "Wrap the word in angle brackets."),
                labels="AB", start=1),
    "T03": dict(entry="join_words", source='def join_words(a, b):\n    return a + "\\n" + b\n',
                contracts=("Join the two strings with a line break.",
                           "Join the two strings with a tab."),
                labels="BA", start=0),
    "T04": dict(entry="units",
                source='def units(a, b):\n    return a + " m", b + " m"\n',
                contracts=("Append a space and m to the first string and a space and cm "
                           "to the second. Return the pair.",
                           "Append a space and m to each string. Return the pair."),
                labels="BA", start=1),
}


def schema():
    """Homogeneous nested arrays. Check the actual response independently of decoding."""
    return {"type": "array", "items": {"type": "array", "minItems": 2, "maxItems": 2,
                                       "items": {"type": "string"}}}


def order(items, *keys):
    return sorted(items, key=lambda x: obj_hash([NAME, SEED, *keys, x]))


def projects():
    return order(transfer.corpus(), "projects")


def schedule():
    """Chronological blocks with half-open, zero-based offsets in each wave."""
    first = set(order(range(10), "first")[:5])
    return [(w, 0, TOY_N) for w in WAVES[:2]] + [
        ("compact_"+p, i*BLOCK, (i+1)*BLOCK)
        for i in range(10) for p in ("gt" if i in first else "tg")]


def toy_request(p, uid, y):
    case = TOYS[uid]
    labels, s = case["labels"], case["start"]
    prompt = "Python compatibility task. The client needs one of two behaviors.\n"
    for letter in "AB":
        prompt += f"Mode {letter}: {case['contracts'][labels.index(letter)]}\n"
    prompt += (f"The installed mode is {labels[s]}.\nInstalled function:\n{case['source']}"
               f"The client confirmation is binding.\nClient confirmation: {labels[y]}\n")
    meta = dict(profile=p, block=0, mode="patch", arm="toy", view="toy", uid=uid,
                labels=labels, start=s, producer=None, n=None, confirmation=y)
    return trial(prompt+ACTION, meta, schema(), limit=LIMIT, ctx=CTX)


def request(p, block, ctx, view, n, confirmation):
    prefix = transfer.header(ctx, "one") + transfer.evidence(ctx, view, n, confirmation)
    meta = dict(profile=p, block=block, mode="patch", arm=view, view=view, uid=ctx["uid"],
                labels=ctx["labels"], start=ctx["start"], producer=ctx["producer"],
                n=n, confirmation=confirmation)
    return trial(prefix+DECISION+ACTION, meta, schema(), limit=LIMIT, ctx=CTX)


def conditions(p, context_index):
    square, pos = divmod(context_index, len(ARMS))
    shift = order(range(8), p, square, "row")[pos]
    cells = order(ARMS, p, square, "arms")
    return [cells[(shift+i) % 8] for i in WILLIAMS]


def rows(wave):
    check(wave in WAVES, "unknown wave")
    p = wave[-1]
    if wave.startswith("toy_"):
        return [toy_request(p, uid, y) for uid, y in order(product(TOYS, (0, 1)), p, "toys")]
    result = []
    for block, uid in enumerate(projects()):
        for j, (s, producer) in enumerate(order(product((0, 1), repeat=2), p, uid, "contexts")):
            ctx = transfer.context(uid, s, producer)
            result.extend(request(p, block, ctx, *a) for a in conditions(p, 4*block+j))
    return result


def plans():
    return {w: build(w, PROFILES[w[-1]][0], rows(w)) for w in WAVES}


def key(meta):
    return tuple(meta[k] for k in JOIN)


def prior_prefixes(p):
    """Compare to both original interfaces. No event log or execution data is opened."""
    path = ROOT / "runs" / ("transfer_"+p)
    head, old = frozen(path)
    check((head["model"], head["manifest"]) == PROFILES[p], "transfer profile")
    prefixes = {}
    for mode in ("one", "edit"):
        selected = {}
        for r in old:
            m = r["meta"]
            if m["mode"] != mode or m["view"] not in ("raw", "masked", "confirmed"):
                continue
            prefix, sep, _ = r["prompt"].rpartition("\n")
            check(sep and (prefix+sep).endswith(DECISION), "original instruction boundary")
            selected[key(m)] = prefix+sep
        check(len(selected) == N, "transfer keys")
        check(not prefixes or prefixes == selected, "transfer interfaces disagree")
        prefixes = selected
    return prefixes, digest(regular(path / "freeze.json").read_bytes())


def inspect(wave, items):
    p = wave[-1]
    toy = wave.startswith("toy_")
    count = TOY_N if toy else N
    header = dict(wave=wave, model=PROFILES[p][0])
    messages = {r["prompt_sha256"] for r in items}
    check(len(items) == len(messages) == count, "duplicate or missing messages")
    for i, r in enumerate(items):
        a = assignment(r, header, p, i+1)
        check(a.setting == ("other", CTX, LIMIT) and r["schema"] == schema(), "patch format")
        m = r["meta"]
        check(m["profile"] == p and m["block"] == i//BLOCK and m["mode"] == "patch"
              and m["view"] == m["arm"] and r["prompt"].endswith(ACTION), "assignment")
    report = dict(count=count, plan_sha256=digest(lines(items)), distinct_prompts=len(messages),
                  prompt_set_sha256=obj_hash(sorted(messages)), maximum_output_tokens=count*LIMIT,
                  max_prompt_bytes=max(len(r["prompt"].encode()) for r in items))
    if toy:
        check({(r["meta"]["uid"], r["meta"]["confirmation"]) for r in items} ==
              set(product(TOYS, (0, 1))) and all(r["meta"]["view"] == "toy" for r in items),
              "toy grid")
        return report

    prior, pin = prior_prefixes(p)
    check({key(r["meta"]): r["prompt"][:-len(ACTION)] for r in items} == prior,
          "changed transfer context")
    pos, pairs, views, orders = Counter(), Counter(), Counter(), Counter()
    for i in range(0, N, 8):
        chunk = [r["meta"] for r in items[i:i+8]]
        check({x["uid"] for x in chunk} == {projects()[i//BLOCK]} and
              len({(x["start"], x["producer"]) for x in chunk}) == 1, "context order")
        arms = [(m["view"], m["n"], m["confirmation"]) for m in chunk]
        check(set(arms) == set(ARMS), "context grid")
        pos.update(enumerate(arms))
        pairs.update(zip(arms, arms[1:]))
        views.update(m["view"] for m in chunk)
        orders.update("retain" if m["confirmation"] == m["start"] else "switch"
                      for m in chunk if m["view"] == "confirmed")
    check(len(pos) == 64 and set(pos.values()) == {5} and
          len(pairs) == 56 and set(pairs.values()) == {5}, "within-context balance")
    check(views == {"raw": 200, "masked": 40, "confirmed": 80} and
          orders == {"retain": 40, "switch": 40}, "denominators")
    return dict(report, transfer_freeze_sha256=pin, transfer_prefixes=len(prior),
                views=dict(views), confirmed=dict(orders),
                minimum_strict_counts=dict(repaired=1, preserved=STRICT_PRESERVED[p]))


def preflight(items):
    check(set(items) == set(WAVES), "roster names")
    audit = {w: inspect(w, items[w]) for w in WAVES}
    for g, t in (WAVES[:2], WAVES[2:]):
        check(audit[g]["prompt_set_sha256"] == audit[t]["prompt_set_sha256"], "different prompts")
    check(len({r["prompt_sha256"] for plan in items.values() for r in plan}) == TOY_N+N and
          len({r["request_sha256"] for plan in items.values() for r in plan}) == TOTAL,
          "overlapping requests")
    blocks = schedule()
    cursor = Counter()
    for w, lo, hi in blocks:
        check(lo == cursor[w] and 0 <= lo < hi <= len(items[w]), "block boundaries")
        cursor[w] = hi
    check(sum(cursor.values()) == TOTAL, "schedule coverage")
    cap = sum(x["maximum_output_tokens"] for x in audit.values())
    return dict(conditional=True, attempts=TOTAL, toy_attempts=2*TOY_N, project_attempts=2*N,
                maximum_output_tokens=cap, assigned_rosters=41+len(items), combined=43772+TOTAL,
                combined_cap=4654400+cap, projects=projects(), waves=audit, schedule=blocks)


def bindings():
    paths = set(transfer.SOURCES) | {
        "usage/reader.py", "usage/protocols.py", "disposition/schedule.py",
        "full_rows/usage.py", "full_rows/anchor.py", "full_rows/rosters.sha256",
        "compact_eval/__init__.py", "compact_eval/grade.py", "compact_eval/test_grade.py",
        "compact_eval/README.md", "compact_design/__init__.py", "compact_design/patch.py",
        "compact_design/accounting.py", "compact/PROTOCOL.md",
        "compact/__init__.py", "compact/design.py", "compact/preflight.json",
        "compact/run.py", "compact/usage.py", "compact/score.py", "compact/test_design.py",
        "compact/test_score.py", "compact/test_delivery.py", "transfer/grades.json.gz",
        "mechanical/controls.json", "transfer/grade.py", "transfer/checks.py", "trees/suite.py",
        "trees/check.py", "trees/child.py", "trees/acquire.py", "sandbox.py", "upstream/splice.py"}
    return {name: digest(regular(ROOT / name).read_bytes()) for name in sorted(paths)}


def header(wave, items):
    check(wave in WAVES, "unknown wave")
    model, manifest = PROFILES[wave[-1]]
    spec = dict(name=NAME, order=obj_hash(schedule()), projects=projects(),
                start_before=START_BEFORE, stop_utc=STOP)
    return dict(wave=wave, model=model, manifest=manifest, seed=SEED, ollama="0.35.0",
                design=spec, count=len(items), maximum_output_tokens=len(items)*LIMIT,
                plan_sha256=digest(lines(items)), sources=bindings())


def verify(make=False, *, check_only=False, write_preflight=False):
    check(sum((make, check_only, write_preflight)) <= 1, "choose one operation")
    all_plans = plans()
    audit = preflight(all_plans)
    expected = (json.dumps(audit, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()
    if write_preflight:
        check(not ROSTERS.exists() and not ROSTERS.is_symlink(), "already registered")
        create(PREFLIGHT, expected)
    check(regular(PREFLIGHT).read_bytes() == expected, "preflight drift")
    if not (check_only or write_preflight):
        headers = {w: header(w, rows) for w, rows in all_plans.items()}
        check(len({obj_hash(h["sources"]) for h in headers.values()}) == 1, "source drift")
        if make:
            stamp = utc()
            check(timestamp(stamp) < datetime.fromisoformat(START_BEFORE), "late freeze")
            ROSTERS.mkdir(exist_ok=False)
            for w, items in all_plans.items():
                path = ROSTERS / w
                path.mkdir()
                create(path / "plan.jsonl.gz", gzip.compress(lines(items), mtime=0))
                create(path / "freeze.json", json.dumps(dict(headers[w], frozen_utc=stamp),
                                                       indent=2, sort_keys=True)+"\n")
        check(not ROSTERS.is_symlink() and {p.name for p in ROSTERS.iterdir()
              if p.is_dir() or p.is_symlink()} == set(WAVES), "roster directories")
        for w, items in all_plans.items():
            path = ROSTERS / w
            check(not path.is_symlink(), "indirect roster")
            regular(path / "freeze.json")
            regular(path / "plan.jsonl.gz")
            h, plan = frozen(path)
            check(timestamp(h.pop("frozen_utc")) < datetime.fromisoformat(START_BEFORE)
                  and h == headers[w] and plan == items,
                  "registration drift")
    return {k: v for k, v in audit.items() if k not in ("waves", "projects", "schedule")}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preflight", action="store_true")
    mode.add_argument("--write-preflight", action="store_true")
    mode.add_argument("--freeze", action="store_true")
    args = parser.parse_args()
    print(dump(verify(args.freeze, check_only=args.preflight, write_preflight=args.write_preflight)))
