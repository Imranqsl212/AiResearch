"""Recoverable actions under a fixed, context-specific mapping of response text."""
import argparse
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
import json
from pathlib import Path

from ..record import RUNS, check, create, dump, finished

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "results.json"
MODES = ("edit", "one", "pair")
VIEWS = ("confirmed", "raw", "posterior", "count", "masked")
PROJECTS = tuple(f"U{i:02d}" for i in range(1, 11))
SERVICES = ("ideal", "unique", "named")


def ceiling(items):
    """Best in-sample success mass for any decoder of this context and text."""
    bins = defaultdict(Counter)
    for context, response, b in items:
        check(type(b) is int and 0 <= b <= 10 and isinstance(response, str), "bad delivery")
        bins[context, response].update(kept=10-b, repaired=b)
    return sum(max(masses.values()) for masses in bins.values())


def pairs(n, collisions, kept):
    """Sharp maximum repairs subject to preserving at least kept of n confirmations."""
    check(all(type(i) is int for i in (n, collisions, kept)) and
          0 <= kept <= n and 0 <= collisions <= n, "bad pair count")
    return min(n, 2*n - collisions - kept)


def menu(response, labels):
    fields = json.loads(response, object_pairs_hook=tuple)
    check(fields in ((("answer", "A"),), (("answer", "B"),)), "invalid mode")
    return labels.index(fields[0][1])


def checked_grid(k, edits):
    from ..file_audit import verify as files

    _, rows = finished(RUNS / ("transfer_" + k))
    grid = defaultdict(dict)
    for row, end in rows:
        m = row["meta"]
        mode, u, s, p, view = (m[x] for x in ("mode", "uid", "start", "producer", "view"))
        prompt, reply = row["prompt"], end["response"]
        check(end["finish"] == "stop", "unexpected termination")
        b = 10 - files.evidence(m, prompt)
        context = (u, s, p)
        cell = grid[view, context, b]
        check(mode in MODES and mode not in cell, "duplicate interface")
        if mode == "edit":
            e = edits[k, row["trial_id"]]
            action = e["joint"] if e["valid"] else s
        else:
            action = menu(reply, m["labels"])
        cell[mode] = (prompt, reply, action)
    expected = {(v, (u, s, p), b) for u, s, p, v in product(PROJECTS, range(2), range(2), VIEWS)
                for b in ((0, 10) if v == "confirmed" else (5,) if v == "masked" else (1, 4, 5, 6, 9))}
    check(set(grid) == expected and len(rows) == 2160, "incomplete pilot")
    for (v, context, b), cell in grid.items():
        check(set(cell) == set(MODES), "missing mode")
        boundary = "At a tie either behavior is acceptable.\n"
        prefixes = {cell[m][0].partition(boundary)[0] for m in ("one", "edit")}
        check(len(prefixes) == 1 and boundary in cell["one"][0], "different evidence")
        if v == "confirmed" and b == 0:
            for mode in MODES:
                confirm = [grid["confirmed", context, q][mode][0] for q in (0, 10)]
                neutral = grid["raw", context, 5][mode][0]
                check(variant(confirmed=confirm, neutral=neutral), "unmatched confirmations")
    return grid


def variant(confirmed, neutral):
    field = "\nClient confirmation: ?\n"
    return neutral.count(field) == 1 and set(confirmed) == {
        neutral.replace(field, field.replace("?", letter)) for letter in "AB"}


def available(controls, context, service):
    """On these receipts every offered named or unambiguous change passes both suites."""
    u, s, p = context
    if service == "ideal":
        return True
    check(service in SERVICES, "service")
    row = controls[u, s]
    option = row["display"][str(p)]["choices"]["named" if service == "named" else "one"]
    if option is None:
        return False
    check(row["alternatives"][option]["joint"] == 1-s, "offered tool failed")
    return True


def evaluate(grid, controls, view):
    items = [(c, b, x) for (v, c, b), x in grid.items() if v == view]
    result, emitted = {}, {}
    modes = ("keep", "switch", "client", "trust", "invert", "likely", "one", "pair")
    for mode in MODES:
        answers = [(c, x[mode][1], b) for c, b, x in items]
        replies = defaultdict(set)
        for c, reply, _ in answers:
            replies[c].add(reply)
        emitted[mode] = dict(constant=sum(len(r) == 1 for r in replies.values()),
                             ceiling=ceiling(answers))
    for policy in modes:
        result[policy] = {}
        for service in SERVICES:
            orders = changes = kept = repaired = 0
            for c, b, x in items:
                u, s, p = c
                want = dict(keep=False, switch=True, client=view == "confirmed" and b == 10,
                            trust=s != p, invert=s == p, likely=b > 5,
                            one=x["one"][2] != s, pair=x["pair"][2] != s)[policy]
                applied = want and available(controls, c, service)
                orders += want
                changes += applied
                kept += (10-b) * (not applied)
                repaired += b * applied
            result[policy][service] = dict(ordered=orders, changed=changes, kept=kept, repaired=repaired)
    edit = dict(kept=sum((10-b) * (x["edit"][2] == c[1]) for c, b, x in items),
                repaired=sum(b * (x["edit"][2] == 1-c[1]) for c, b, x in items))
    for mode in MODES:
        observed = edit if mode == "edit" else result[mode]["ideal"]
        check(observed["kept"] + observed["repaired"] <= emitted[mode]["ceiling"],
              "unattainable mode score")
    check(sum(b for _, b, _ in items) == 5*len(items), "unbalanced mass")
    return dict(per_endpoint=5*len(items), replies=emitted, guarded_edit=edit, policies=result)


def binding(grid, controls):
    from ..file_audit import verify as files

    projects = {}
    for u in PROJECTS:
        context = [(u, s, p) for s, p in product((0, 1), repeat=2)]
        classes = Counter()
        hits = Counter()
        for c in context:
            stay, move = [grid["confirmed", c, b] for b in (0, 10)]
            a, z = stay["edit"][1], move["edit"][1]
            none = grid["raw", c, 5]["edit"][1]
            classes["distinct" if a != z else "all_same" if a == none else "same_only_when_told"] += 1
            for service in SERVICES:
                if not available(controls, c, service):
                    hits[service + "_unsupported"] += 1
                    hits[service + "_keep"] += 1
                else:
                    hits[service + "_keep"] += stay["one"][2] == c[1]
                    hits[service + "_repair"] += move["one"][2] != c[1]
        parent, = {r["source"].split("/")[3].lower() for r in files.refs[u]["sources"]}
        projects[u] = dict(owner=parent, counts=dict(classes), hits=dict(hits))
    owners = {row["owner"] for row in projects.values()}
    check(len(owners) == 9, "wrong owner count")
    subsets = {}
    for omit in [None, *sorted(owners)]:
        group = [r for r in projects.values() if r["owner"] != omit]
        n = 4*len(group)
        mix = sum((Counter(r["counts"]) for r in group), Counter())
        hits = sum((Counter(r["hits"]) for r in group), Counter())
        limit = n + mix["distinct"]
        by_service = {}
        for method in SERVICES:
            p, r = hits[method + "_keep"], hits[method + "_repair"]
            by_service[method] = dict(preserve=p, repair=r,
                max_repair_at_preservation=pairs(n, n-mix["distinct"], p), success_gap=p+r-limit)
        subsets["all" if omit is None else "omit_" + omit] = dict(
            pairs=n, successes_at_most=limit, counts=dict(mix), one=by_service)
    return dict(projects=projects, sensitivity=subsets)


def reconcile(k, data, bound):
    """Compare after independent scoring, including the caller's unsupported switches."""
    from ..mech_audit import audit as tools

    ref = tools.read("mechanical/results.json")["profiles"][k]
    matched = tools.read("paired/results.json")["profiles"][k]["all"]["views"]
    for v, result in data.items():
        for mode in MODES:
            h = matched[v]["interfaces"][mode]
            z = result["guarded_edit"] if mode == "edit" else result["policies"][mode]["ideal"]
            check((z["kept"], z["repaired"], result["per_endpoint"]) ==
                  (h["preserved"], h["repaired"], h["denominator"]), "paired total")
        for method in SERVICES:
            original = (ref["one_ideal"] if method == "ideal" else
                        ref["one_with_tool"]["one" if method == "unique" else "named"])
            a = original["all"]["data"][v]
            z = result["policies"]["one"][method]
            check((z["kept"], z["repaired"], z["ordered"]) ==
                  (a["kept_mass"], a["repaired_mass"], a["ordered"]), "mechanical orders")
            if method != "ideal":
                check(z["changed"] == a["edited"], "unsupported orders")
            if v == "confirmed":
                b = bound["sensitivity"]["all"]
                x = b["one"][method]
                check((10*x["preserve"], 10*x["repair"]) == (z["kept"], z["repaired"]) and
                      10*b["successes_at_most"] == result["replies"]["edit"]["ceiling"],
                      "binding arithmetic")


def reconstruct():
    from ..file_audit import verify as files
    from ..mech_audit import audit as tools

    with redirect_stdout(StringIO()):
        edits = files.audit()
    reconstructed = tools.Study().reconstruct()
    check(tools.equal(reconstructed, tools.read("mechanical/controls.json")), "control receipts")
    controls = {(r["uid"], r["start"]): r for r in reconstructed["rows"]}
    output = {}
    for k in "tg":
        grid = checked_grid(k, edits)
        results = {v: evaluate(grid, controls, v) for v in VIEWS}
        bound = binding(grid, controls)
        reconcile(k, results, bound)
        output[k] = dict(views=results, confirmed=bound)
    return output


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true", help="Create a new result file exclusively.")
    data = reconstruct()
    if p.parse_args().write:
        create(OUTPUT, dump(data) + "\n")
    check(OUTPUT.read_text() == dump(data) + "\n", "reply audit drift")
    for key, answer in data.items():
        print(key, answer["confirmed"]["sensitivity"]["all"])
