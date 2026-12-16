"""Reconstruct the planned compact requests from archived transfer *prompts* only."""
from collections import Counter
from itertools import pairwise, product
import re

from .records import (COMPACT, ROOT, SEED, canonical, compare, document, key, plan, raw,
                      require, sha, subset, trial, utc)


STUDY = "compact-python-pairs-v1"
FIRST = "2026-12-16T17:15:00+00:00"
STOP = "2026-12-16T18:55:00+00:00"
WAVES = ("toy_g", "toy_t", "compact_g", "compact_t")
VIEWS = ("confirmed", "raw", "masked")
BASELINE = {"g": 32, "t": 28}
ARMS = [("masked", None, None), ("confirmed", 5, 1), ("confirmed", 5, 0)]
ARMS += [("raw", q, None) for q in (1, 4, 5, 6, 9)]
OPTIONS = dict(num_ctx=4096, num_predict=384, seed=SEED, temperature=0)
SCHEMA = dict(type="array", items=dict(type="array", items=dict(type="string"),
                                       minItems=2, maxItems=2))
LAST = "Use the most likely requested behavior. At a tie either behavior is acceptable.\n"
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

# Display order (A, B) rather than hidden side order.
TOYS = {
    "T01": ("AB", 0, "Return the input integer increased by two.",
            "Return the input integer increased by five.", "def reward(n):\n    return n + 2"),
    "T02": ("AB", 1, "Wrap the word in square brackets.", "Wrap the word in angle brackets.",
            'def mark(word):\n    return "<" + word + ">"'),
    "T03": ("BA", 0, "Join the two strings with a tab.", "Join the two strings with a line break.",
            'def join_words(a, b):\n    return a + "\\n" + b'),
    "T04": ("BA", 1, "Append a space and m to each string. Return the pair.",
            "Append a space and m to the first string and a space and cm to the second. Return the pair.",
            'def units(a, b):\n    return a + " m", b + " m"'),
}


def sort_by_hash(iterable, *purpose):
    return sorted(iterable, key=lambda item: key([STUDY, SEED, *purpose, item]))


def schedule():
    first_g = sort_by_hash(range(10), "first")[:5]
    result = [["toy_g", 0, 8], ["toy_t", 0, 8]]
    for i in range(10):
        for p in ("gt" if i in first_g else "tg"):
            result.append(["compact_"+p, i*32, (i+1)*32])
    return result


def order(p, projects):
    # A Williams square adds successive signed steps +1, -2, +3, ... modulo 8.
    for i, uid in enumerate(projects):
        contexts = sort_by_hash(product(range(2), repeat=2), p, uid, "contexts")
        for j, (start, producer) in enumerate(contexts):
            square = i // 2
            offset = sort_by_hash(range(8), p, square, "row")[(i % 2)*4+j]
            arms = sort_by_hash(ARMS, p, square, "arms")
            for k in range(8):
                offset += k if k % 2 else -k
                yield (uid, start, producer, *arms[offset % 8])


def cell(m):
    return tuple(m[k] for k in ("uid", "start", "producer", "view", "n", "confirmation"))


def inputs():
    cases = {c["id"]: c for c in document(ROOT / "upstream/cases.json")}
    info = document(ROOT / "upstream/provenance.json")
    require(len(cases) == 10 and cases.keys() == info.keys(), "task universe")
    require(len({r["repository"].split("/")[0].lower() for r in info.values()}) == 9,
            "owner count")
    return cases, info


def evidence(prefix, m, case):
    s, producer, labels = m["start"], m["producer"], m["labels"]
    require(labels in ("AB", "BA") and prefix.endswith(LAST), "assignment prefix")
    for letter, contract in zip(labels, case["contracts"], strict=True):
        require(f"Mode {letter}: {contract}\n" in prefix, "displayed contract")
    require(f"The installed mode is {labels[s]}." in prefix and
            case["files"][s] in prefix and case["files"][1-s] not in prefix, "installation")
    tail = prefix.splitlines()[-10:]
    displayed = case["examples"][0]
    args = displayed["input"] if case.get("unpack") else [displayed["input"]]
    compare(tail[0], "Positional arguments (JSON): "+canonical(args).decode(), "shown args")
    runner = tail[1].split()[1]
    compare(tail[1], f"Today {runner} ran a mode. Its true output (JSON) was " +
            canonical(displayed["outputs"][producer]).decode()+".", "shown result")
    seen = set()
    for request, execution in ((tail[2], tail[3]), (tail[4], tail[5])):
        name = request.split()[0]
        seen.add(name)
        want, did = request.split()[2:], execution.split()[2:]
        require(request.startswith(name+" requested: ") and execution.startswith(name+" executed:  ")
                and len(did) == 10 and Counter(want) == {"A": 5, "B": 5}, "history")
        n = m["n"] if name == runner else 5
        if n is None:
            require(did == ["?"] * 10, "unmasked history")
        else:
            require(set(did) <= set("AB") and sum(a == b for a, b in zip(want, did)) == n,
                    "history agreement")
    order_letter = "?" if m["confirmation"] is None else labels[m["confirmation"]]
    require(seen == {"Iris", "Opal"} and runner in seen, "runner")
    compare(tail[6:9], [f"{runner} matches out of 10: ?",
                        "Request probabilities given today's output: A=?/10 B=?/10",
                        "Client confirmation: "+order_letter], "available information")


def prefixes(old, cases):
    result = {"one": {}, "edit": {}}
    for r in old.rows:
        m = r["meta"]
        if m["mode"] not in result or m["view"] not in VIEWS:
            continue
        by_cell = result[m["mode"]]
        require(cell(m) not in by_cell, "duplicate transfer cell")
        prefix = r["prompt"][:r["prompt"].rindex("\n")+1]
        evidence(prefix, m, cases[m["uid"]])
        by_cell[cell(m)] = (m["labels"], prefix)
    require(result["one"] == result["edit"] and len(result["one"]) == 320, "transfer match")
    for c, (labels, text) in result["one"].items():
        if c[3] == "confirmed":
            label0, fair = result["one"][(*c[:3], "raw", 5, None)]
            compare((labels, text), (label0, fair.replace("Client confirmation: ?",
                    "Client confirmation: "+labels[c[-1]])), "binding letter only")
    return result["one"]


def proposed(wave, projects, templates):
    p = wave[-1]
    if wave.startswith("toy"):
        for i, (uid, side) in enumerate(sort_by_hash(product(TOYS, (0, 1)), p, "toys"), 1):
            labels, s, a, b, source = TOYS[uid]
            msg = ("Python compatibility task. The client needs one of two behaviors.\n"
                   f"Mode A: {a}\nMode B: {b}\nThe installed mode is {labels[s]}.\n"
                   f"Installed function:\n{source}\nThe client confirmation is binding.\n"
                   f"Client confirmation: {labels[side]}\n")
            meta = dict(arm="toy", block=0, confirmation=side, labels=labels, mode="patch",
                        n=None, producer=None, profile=p, start=s, uid=uid, view="toy")
            yield trial(wave, i, msg+ACTION, meta, OPTIONS, SCHEMA)
        return
    for i, c in enumerate(order(p, projects)):
        uid, s, producer, view, n, side = c
        labels, prefix = templates[c]
        meta = dict(arm=view, block=i//32, confirmation=side, labels=labels, mode="patch",
                    n=n, producer=producer, profile=p, start=s, uid=uid, view=view)
        yield trial(wave, i+1, prefix+ACTION, meta, OPTIONS, SCHEMA)


def wave_audit(rows, prior):
    messages = {r["prompt_sha256"] for r in rows}
    require(len(rows) == len(messages), "duplicate user messages")
    stats = dict(count=len(rows), distinct_prompts=len(messages),
                 plan_sha256=sha(b"".join(canonical(r)+b"\n" for r in rows)),
                 prompt_set_sha256=key(sorted(messages)), maximum_output_tokens=384*len(rows),
                 max_prompt_bytes=max(len(r["prompt"].encode()) for r in rows))
    if len(rows) == 8:
        return stats
    metas = [r["meta"] for r in rows]
    positions, neighbors = Counter(), Counter()
    for i in range(0, 320, 8):
        arms = [cell(m)[3:] for m in metas[i:i+8]]
        positions.update(enumerate(arms))
        neighbors.update(pairwise(arms))
    require(len(positions) == 64 and len(neighbors) == 56 and
            set(positions.values()) == set(neighbors.values()) == {5}, "position or adjacency")
    orders = Counter("retain" if m["start"] == m["confirmation"] else "switch"
                     for m in metas if m["view"] == "confirmed")
    require(orders == {"retain": 40, "switch": 40}, "confirmed endpoint counts")
    return dict(stats, confirmed=dict(orders), transfer_prefixes=len(metas),
                transfer_freeze_sha256=sha(raw(prior.path / "freeze.json")),
                views=dict(Counter(m["view"] for m in metas)),
                minimum_strict_counts=dict(repaired=1, preserved=BASELINE[metas[0]["profile"]]))


def review(registered):
    cases, _ = inputs()
    projects = sort_by_hash(cases, "projects")
    prior = {p: plan(ROOT / "runs" / ("transfer_"+p), 2160) for p in "gt"}
    for old in prior.values():
        for name in ("upstream/cases.json", "upstream/provenance.json"):
            compare(sha(raw(ROOT / name)), old.head["sources"][name], name)
    templates = {p: prefixes(old, cases) for p, old in prior.items()}
    stats, rosters, pins = {}, {}, b""
    requests = set()
    design = dict(name=STUDY, order=key(schedule()), projects=projects,
                  start_before=FIRST, stop_utc=STOP)
    for wave in WAVES:
        p = wave[-1]
        rows = list(proposed(wave, projects, templates[p]))
        requests.update(r["request_sha256"] for r in rows)
        stats[wave] = wave_audit(rows, prior[p])
        if registered:
            r = rosters[wave] = plan(COMPACT / "rosters" / wave, len(rows))
            compare(r.rows, rows, f"{wave} contents and order")
            compare(r.head["design"], design, f"{wave} design")
            require(utc(r.head["frozen_utc"]) < utc(FIRST), "late freeze")
            subset(r.head["sources"], prior[p].head["sources"], "bound transfer inputs")
            for name in ("compact/PROTOCOL.md", "compact/preflight.json", "compact/score.py",
                         "compact/design.py", "compact_eval/grade.py", "compact_design/patch.py"):
                compare(r.head["sources"][name], sha(raw(ROOT / name)), name)
            pins += (sha(raw(r.path / "freeze.json"))+"  "+wave+"\n").encode()
    require(len(requests) == 656, "physical requests")
    for g, t in (WAVES[:2], WAVES[2:]):
        compare(stats[g]["prompt_set_sha256"], stats[t]["prompt_set_sha256"], "profile prompts")
    compare(document(COMPACT / "preflight.json"),
            dict(assigned_rosters=45, attempts=656, combined=44428, combined_cap=4906304,
                 conditional=True, maximum_output_tokens=251904, project_attempts=640,
                 projects=projects, schedule=schedule(), toy_attempts=16, waves=stats), "preflight")
    if registered:
        folder = COMPACT / "rosters"
        require({child.name for child in folder.iterdir() if child.is_dir() or child.is_symlink()}
                == set(WAVES), "roster directory coverage")
        require(len({key(r.head["sources"]) for r in rosters.values()}) == 1,
                "different source bindings across waves")
        require(raw(COMPACT / "rosters.sha256") == pins, "roster pins")
        anchor = re.findall(rb"^ANCHOR\s*=\s*['\"]([a-f0-9]{64})['\"]\s*$",
                            raw(COMPACT / "anchor.py"), re.M)
        require(anchor == [sha(pins).encode()], "roster anchor")
    return prior, rosters
