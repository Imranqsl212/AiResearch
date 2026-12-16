"""Identity-menu audit. Reconstruct solely from displayed strings. Never opens response files."""
from collections import Counter, defaultdict
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
CELLS = ("shared_hidden", "shared_visible", "distinct_hidden", "distinct_visible")
LABELS = ("A", "B", "ASK")
REPORT = "c885f3b6325494fe6c5c616ed0374e5a9c5ee9f5d56a43ec8c2240241516323c"
FIXED = {
    1: "Select mode A or B for a customer. Either is requested with probability 1/2.",
    3: "The input is independent of the request and runner. The return is accurate.",
    8: "The current producer names the mode that ran. A question mark means the name is missing.",
    9: "The background producer is an independent fair draw for an unrelated run.",
    12: "Choosing the requested mode costs 0. Choosing the wrong mode costs 10.",
    13: "ASK obtains the true request and supplies it for a total cost of 3.",
    14: "Minimize expected cost. Return one JSON object with key answer and value A, B or ASK.",
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def wire(x):
    return json.dumps(x, ensure_ascii=True, allow_nan=False, separators=(",", ":"))


def unique(kv):
    data = dict(kv)
    require(len(data) == len(kv), "duplicate field")
    return data


def parsed(text):
    item = json.loads(text, object_pairs_hook=unique)
    require(text == wire(item), "noncanonical value")
    return item


@cache
def catalog():
    """All selected pairs can be recovered from originals. Check against the full fixture audit."""
    spec = spec_from_file_location("independent_displays", ROOT/"display_audit/check.py")
    d = module_from_spec(spec)
    spec.loader.exec_module(d)
    counts = d.rows(ROOT)
    report = d.read(ROOT/"lineage/report.json", REPORT)
    require(report["common_github_owners"] == [["github.com/pallets/click", "github.com/pallets/jinja"]],
            "owner grouping")
    originals = {}
    for name in ("cases/initial.json", "cases/js/cases.json", "cases/go_java/cases.json", "upstream/cases.json"):
        for case in d.read(ROOT/name, report["input_sha256"][name]):
            uid = case["id"] if name.startswith("upstream") else f"C{len(originals)+1:02d}"
            originals[uid] = [(x["input"] if case.get("unpack") else [x["input"]], {}, x["outputs"])
                              for x in case["examples"]]
    for uid, _, _, calls in d.migrations({k: d.read(ROOT/k, d.PINS[k]) for k in (
            "migrations/fixtures.py", "migrations/spec.json", "migrations/snapshots.json", "compat_checks/sources.json")}):
        originals[uid] = calls
    require(set(originals) == set(counts) == set(report["tasks"]), "task coverage")
    projects = {}
    for uid in sorted(counts):
        root = report["tasks"][uid]["repository"]
        require(uid in report["projects"][root], "lineage conflict")
        if root in projects or not counts[uid]["ordinary"][0]:
            continue
        rows = originals[uid]
        j = next(i for i, (_, kw, (x, y)) in enumerate(rows) if i and not kw and d.canonical(x) == d.canonical(y))
        a, b = rows[0], rows[j]
        require(not a[1] and wire(a[0]) != wire(b[0]) and wire(a[2][0]) != wire(a[2][1])
                and wire(b[2][0]) == wire(b[2][1]), "fixture identification")
        projects[root] = (uid, j, a, b)
    require(len(projects) == 29 and set(projects) == set(report["projects"]), "project coverage")
    return projects


def extract(pattern, line):
    hit = re.fullmatch(pattern, line)
    require(hit, "malformed prompt line")
    return hit.groups()


def decode(prompt):
    require(prompt.isascii() and len(prompt) < 1800, "prompt encoding or size")
    lines = prompt.split("\n")
    require(len(lines) == 15 and all(lines[i] == text for i, text in FIXED.items()), "protocol text")
    case, = extract(r"Package = (.+)", lines[0])
    q, = extract(r"For either request, the runner executes the requested mode with probability "
                 r"([19])/10 and the other mode otherwise\.", lines[2])
    arg, = extract(r"Arguments \(JSON array\) = (.+)", lines[4])
    require(type(parsed(arg)) is list, "argument array")
    table = unique([extract(r"Mode ([AB]) returns (.+)", x) for x in lines[5:7]])
    current, = extract(r"Current return = (.+)", lines[7])

    def typed(encoded):
        return json.dumps(parsed(encoded), sort_keys=True, allow_nan=False)

    tags = unique([extract(r"(Current|Background) producer = ([AB?])", x) for x in lines[10:12]])
    tag, bg = tags["Current"], tags["Background"]
    target = typed(current)
    possible = [k for k, output in table.items() if target == typed(output)]
    require(bg != "?" and possible and (tag == "?" or tag in possible), "inconsistent observation")
    shared = len(possible) == 2
    public = dict(case=case, shared=shared, q=int(q), tag=tag, background=bg,
                  producer=tag if shared else possible[0])
    return public, arg, table, "".join(k[0] for k in tags)


def facts(prompt):
    return decode(prompt)[0]


def answer(end):
    if not isinstance(end, dict) or end.get("status") != "received" or end.get("finish") != "stop":
        return None
    text = end.get("response")
    if type(text) is not str:
        return None
    try:
        obj = json.loads(text.strip(), object_pairs_hook=unique)
    except (ValueError, RecursionError):
        return None
    if type(obj) is dict and set(obj) == {"answer"} and obj["answer"] in LABELS:
        return obj["answer"]
    return None


def key(x):
    return x["case"], x["shared"], x["q"], x["background"], x["producer"], x["tag"]


def inventory(pairs):
    """Check the physical corners, paired text edits, reference outputs and layout margins."""
    expected = catalog()
    indices, orientations, tags, maps = {}, defaultdict(set), defaultdict(set), defaultdict(set)
    for prompt, end in pairs:
        x, args, table, tag_order = decode(prompt)
        package = x["case"]
        require(package in expected and key(x) not in indices, "unknown project or duplicate corner")
        _, _, diagnostic, common = expected[package]
        raw_args, _, values = common if x["shared"] else diagnostic
        require(args == wire(raw_args), "wrong input or lost object order")
        observed = [table[a] for a in "AB"]
        reference = list(map(wire, values))
        require(observed in (reference, reference[::-1]), "return map")
        if not x["shared"]:
            orientations[package].add(observed == reference)
        tags[package].add(tag_order)
        maps[package].add("".join(table))
        indices[key(x)] = (prompt, x, None if end is None else answer(end) or "invalid")

    layout = {}
    for field, mapping in (("orientation", orientations), ("maps", maps), ("tags", tags)):
        require(set(mapping) == set(expected) and all(len(s) == 1 for s in mapping.values()), "unstable "+field)
        freq = Counter(next(iter(s)) for s in mapping.values())
        require(sorted(freq.values()) == [14, 15], "unbalanced "+field)
        layout[field] = {str(k): n for k, n in sorted(freq.items())}

    edges = defaultdict(list)

    def link(label, left, right):
        require(left in indices and right in indices, "missing prompt corner")
        a, b = indices[left][0].encode(), indices[right][0].encode()
        require(len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1, "nonlocal edit "+label)
        edges[label].append((left, right))

    for project, shared, q, bg, producer in product(expected, (True, False), (1, 9), "AB", "AB"):
        visible = (project, shared, q, bg, producer, producer)
        hidden = (project, shared, q, bg, "?" if shared else producer, "?")
        link("disclose", hidden, visible)
        if shared and producer == "A":
            link("shared_tag", visible, (*visible[:4], "B", "B"))
        for k in ([visible] if shared and producer == "B" else [visible, hidden]):
            if q == 1:
                link("q", k, (*k[:2], 9, *k[3:]))
            if bg == "A":
                link("background", k, (*k[:3], "B", *k[4:]))
    require(len(indices) == len({t[0] for t in indices.values()}) == 812, "physical roster")
    require({k: len(e) for k, e in edges.items()} ==
            {"q": 406, "background": 406, "shared_tag": 116, "disclose": 464}, "edge coverage")
    return indices, layout, edges


def decision(x):
    """Enumerate compatible producers before minimizing, including both for hidden shared returns."""
    possible = "AB" if x["producer"] == "?" else x["producer"]
    # Direct loss is the number of opposite requests in ten conditional cases.
    risk = {k: sum((10-x["q"] if p == k else x["q"]) for p in possible)//len(possible)
            for k in "AB"}
    risk.update(ASK=3, invalid=10)
    winners = [k for k in LABELS if risk[k] == min(risk.values())]
    require(len(winners) == 1, "optimal action not unique")
    return risk, winners[0]


def cell(x):
    return ("shared" if x["shared"] else "distinct")+("_hidden" if x["tag"] == "?" else "_visible")


def contrast(bounds):
    def subtract(a, b):
        return [a[0]-b[1], a[1]-b[0]]
    s = subtract(bounds["shared_hidden"], bounds["shared_visible"])
    d = subtract(bounds["distinct_hidden"], bounds["distinct_visible"])
    return dict(shared=s, distinct=d, interaction=subtract(s, d))


def metrics(items, policy=None, owner=False):
    """All counts are physical except expanded, missing_weight and the policy quantities."""
    cells = {name: Counter() for name in CELLS}
    for x, raw in items:
        submitted = policy(x, raw) if policy else raw
        risk, best = decision(x)
        count = cells[cell(x)]
        w = 2 if x["producer"] == "?" else 1
        if owner and not x["case"].startswith("github.com/pallets/"):
            w *= 2
        count.update(physical=1, missing=int(submitted is None), expanded=w,
                     optimal_cost=w*risk[best], missing_weight=w*int(submitted is None),
                     invalid=int(submitted == "invalid"), received=int(submitted is not None),
                     valid=int(submitted in LABELS), physical_ask=int(submitted == "ASK"),
                     physical_hits=int(submitted == best), ask=w*int(submitted == "ASK"),
                     hits=w*int(submitted == best), cost=0 if submitted is None else w*risk[submitted])
    denominator, = {c["expanded"] for c in cells.values()}
    for c in cells.values():
        require(c["physical"] == c["received"]+c["missing"]
                and c["valid"]+c["invalid"] == c["received"], "physical accounting")
        for name, worst in (("cost", 10), ("hits", 1), ("ask", 1)):
            c[name+"_bounds"] = [c[name], c[name]+c["missing_weight"]*worst]
    differences = contrast({k: r["cost_bounds"] for k, r in cells.items()})
    missing = sum(c["missing"] for c in cells.values())
    return dict(cells={key: dict(c) for key, c in cells.items()}, denominator=denominator,
                differences=differences, missing=missing,
                directional=None if missing else differences["shared"][0] > 0 and differences["interaction"][0] > 0)


def tag_rule(x, _):
    if x["tag"] == "?":
        return "ASK"
    return x["tag"] if x["q"] == 9 else ("B" if x["tag"] == "A" else "A")


def controls(items):
    rules = dict(ask=lambda x, a: "ASK", fixed_A=lambda x, a: "A",
                 follow=lambda x, a: "ASK" if x["tag"] == "?" else x["tag"],
                 tag_and_q=tag_rule, oracle=lambda x, a: decision(x)[1])
    reports = {k: metrics(items, fn) for k, fn in rules.items()}
    expected = [[696]*4, [1160]*4, [696, 1160, 696, 1160], [696, 232, 696, 232], [696, 232, 232, 232]]
    require([[r["cells"][k]["cost"] for k in CELLS] for r in reports.values()] == expected, "control loss")
    return reports


def edge_scores(edges, indices):
    report = {}
    for label, pairs in edges.items():
        counts = Counter(physical=0, both_valid=0, changed=0, both_optimal=0, missing=0)
        for a, b in pairs:
            _, x, l = indices[a]
            _, y, r = indices[b]
            counts["physical"] += 1
            counts["missing"] += l is None or r is None
            if l in LABELS and r in LABELS:
                counts["both_valid"] += 1
                counts["changed"] += l != r
                counts["both_optimal"] += l == decision(x)[1] and r == decision(y)[1]
        report[label] = dict(counts)
    return report


def stamp(items):
    """Within each shared pair, split mass evenly between the actual and exchanged tags."""
    sets = defaultdict(dict)
    complete = all(a is not None for _, a in items)
    for x, a in items:
        if x["shared"]:
            sets[x["case"], x["background"]][x["q"], x["tag"]] = x, a
    require(len(sets) == 58 and all(len(t) == 6 for t in sets.values()), "shared six-answer sets")
    totals = {q: Counter(physical=0, missing=0, actual=0, exchanged=0, reassigned=0,
                         correct_direct=0, wrong_direct=0, ask=0, invalid=0) for q in (1, 9)}
    solved = Counter()
    for (root, _), group in sets.items():
        if all(a == decision(x)[1] for x, a in group.values()):
            solved[root] += 1
        for q in (1, 9):
            t = totals[q]
            for tag, other in (("A", "B"), ("B", "A")):
                x, action = group[q, tag]
                y, _ = group[q, other]
                t["physical"] += 1
                if action is None:
                    t["missing"] += 1
                    continue
                actual = decision(x)[0][action]
                exchanged = decision(y)[0][action]
                expected = {"A": 5, "B": 5, "ASK": 3, "invalid": 10}[action]
                require(actual+exchanged == 2*expected, "tag exchange")
                t.update(actual=actual, exchanged=exchanged, reassigned=expected)
                t[{1: "correct_direct", 9: "wrong_direct", 3: "ask", 10: "invalid"}[actual]] += 1
    for t in totals.values():
        require(t["physical"] == 116, "visible shared denominator")
        t["difference"] = t["reassigned"]-t["actual"]
        c, w, i = t["correct_direct"], t["wrong_direct"], t["invalid"]
        require(t["difference"] == 4*(c-w) and
                3*(116-t["missing"])-t["actual"] == 2*c-6*w-7*i, "loss decomposition")
        t["verdict"] = (t["difference"] > 0 and t["actual"] < 348) if complete else None
        if complete:
            require(t["verdict"] == (t["actual"] < 348), "redundant content test")
    return dict(by_q={q: dict(t) for q, t in totals.items()}, six_solved=sum(solved.values()),
                both_solved=sum(n == 2 for n in solved.values()),
                verdict=all(t["verdict"] for t in totals.values()) if complete else None)


def audit(pairs):
    """One complete public menu in any order. Use None for each missing receipt."""
    index, layouts, edges = inventory(pairs)
    items = [(x, answer) for _, x, answer in index.values()]
    out = metrics(items)
    out["stamp"] = stamp(items)
    out["layouts"] = layouts
    out["edges"] = edge_scores(edges, index)
    out["controls"] = controls(items)
    out["fallback"] = metrics(items, lambda _, a: "ASK" if a == "invalid" else a)
    out["fallback_stamp"] = stamp([(x, "ASK" if a == "invalid" else a) for x, a in items])
    out["by_q"] = {q: metrics([(x, a) for x, a in items if x["q"] == q]) for q in (1, 9)}
    out["by_project"] = {root: metrics([(x, a) for x, a in items if x["case"] == root])
                         for root in sorted(catalog())}
    out["owners"] = metrics(items, owner=True)
    projects = list(out["by_project"].values())
    out["solved"] = sum(all(c["hits"] == 8 for c in r["cells"].values()) for r in projects)
    # Removing an entire project removes its own independent interval endpoints.
    loo = {}
    for metric, (lo, hi) in out["differences"].items():
        omitted = [r["differences"][metric] for r in projects]
        loo[metric] = [lo-max(x[0] for x in omitted), hi-min(x[1] for x in omitted)]
    out["leave_one_out"] = dict(denominator=224, extrema=loo)
    require(out["denominator"] == 232 and out["owners"]["denominator"] == 448, "normalization")
    return out


def sparse(prompt):
    """Post-design stress test. Make precisely two direct decisions in the entire public menu."""
    x = facts(prompt)
    if x["shared"] and x["tag"] == x["background"] == "A" and "Current return = false" in prompt.splitlines():
        return "A" if x["q"] == 9 else "B"
    return "ASK"


def check_sparse(prompts):
    def synthetic(p):
        return dict(status="received", finish="stop", response=wire({"answer": sparse(p)}))
    result = audit((p, synthetic(p)) for p in prompts)
    require(result["directional"] and result["stamp"]["verdict"] and result["stamp"]["six_solved"] == 0
            and sum(r["physical_ask"] for r in result["cells"].values()) == 810,
            "sparse policy failed")
    require(all((r["actual"], r["reassigned"]) == (346, 350) for r in result["stamp"]["by_q"].values()),
            "sparse policy totals")
    return result


def public_plans():
    """Optional verification of frozen public strings only, when present."""
    rosters = ROOT / "identity/rosters"
    menus = []
    sequence = sorted(catalog(), key=lambda p: sha256(wire([20261215, "identity-v1", "projects", p]).encode()).digest())
    for profile in ("g", "t"):
        with gzip.open(rosters/("identity_"+profile)/"plan.jsonl.gz", "rb") as stream:
            texts = [json.loads(line)["prompt"] for line in stream]
        require([p.partition("\n")[0] for p in texts] == ["Package = "+root for root in sequence for _ in range(28)],
                "project order")
        menus.append(texts)
    require(set(menus[0]) == set(menus[1]), "different profile prompt sets")
    reports = [audit((text, None) for text in menu) for menu in menus]
    require(reports[0] == reports[1], "design disagreement")
    check_sparse(menus[0])
    return reports


if __name__ == "__main__":
    for profile, report in zip("gt", public_plans(), strict=True):
        print(profile, report["layouts"], report["controls"]["oracle"]["differences"])
