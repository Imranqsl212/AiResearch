"""Independent, read-only checks for the frozen wording prompts and ticket links."""

import ast
import gzip
import hashlib
import json
import re
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WAVES = {"wording_t": "qwen3:4b-instruct-2507-q4_K_M", "wording_g": "granite4:micro"}
# SHA-256 over each frozen header, including the digest of the uncompressed plan.
HEADERS = {
    "wording_t": "514918b04289f5cab06f392fa109a6124ef5b349036e9264cb3f29437f58d366",
    "wording_g": "beb40a0d18ab6a82033c033c045a7ac9ac0bab927fb4adf46ce59a63907fe636",
    "clarify_t": "86851376da5e80a9679c1082454fad6764ac87bd3d5c2adb818c028662a51ab1",
    "clarify_g": "9d29e8d03096c632c725825a18867b2aebdef65e25e8f81f3dfb64b8094a409c",
}
PROJECTS = tuple(f"U{i:02d}" for i in range(1, 11))
CELLS = tuple(f"{i:03b}" for i in range(8))
EDGES = {(a, b) for a, b in product(CELLS, repeat=2) if int(a, 2) ^ int(b, 2) in (1, 2, 4) and a < b}
OPTIONS = {"num_ctx": 4096, "num_predict": 1152, "seed": 20261215, "temperature": 0}


def check(test, where):
    if not test:
        raise ValueError(f"wording audit failed at {where}")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, sort_keys=True,
                      separators=(",", ":")).encode()


def obj_digest(obj):
    return digest(compact(obj))


def unique(pairs):
    result = {}
    for k, v in pairs:
        check(k not in result, f"duplicate JSON key {k!r}")
        result[k] = v
    return result


def decode(data):
    return json.loads(data, object_pairs_hook=unique)


def frozen(root, wave):
    folder = root / ("wording/rosters" if wave in WAVES else "runs") / wave
    header = (folder / "freeze.json").read_bytes()
    check(digest(header) == HEADERS[wave], f"{wave} header")
    meta = decode(header)
    data = gzip.decompress((folder / "plan.jsonl.gz").read_bytes())
    check(digest(data) == meta["plan_sha256"], f"{wave} plan")
    rows = list(map(decode, data.splitlines()))
    check(meta["wave"] == wave and len(rows) == meta["count"], f"{wave} size")
    for i, row in enumerate(rows, 1):
        check(row["position"] == i and row["prompt_sha256"] == digest(row["prompt"].encode()),
              f"{wave} line {i} position or prompt")
        wire = dict(model=meta["model"], stream=False, keep_alive="3m", options=row["options"],
                    messages=[dict(role="user", content=row["prompt"])])
        if row["schema"] is not None:
            wire["format"] = row["schema"]
        check(row["trial_id"] == obj_digest([wave, row["meta"]])[:24] and
              row["request_sha256"] == obj_digest(wire), f"{wave} line {i} identity or request")
    for key in ("trial_id", "prompt", "request_sha256"):
        check(len({r[key] for r in rows}) == len(rows), f"{wave} duplicate {key}")
    return meta, rows


def reference(root, header, path):
    data = (root / path).read_bytes()
    check(digest(data) == header["sources"][path], path)
    return decode(gzip.decompress(data) if path.endswith(".gz") else data)


def order_key(row):
    m = row["meta"]
    return m["uid"], m["start"], m["confirmation"]


def visible_ticket(ticket, cases, trees):
    """Read the actual mode mapping from printed contracts, then verify the entire prefix."""
    uid, start, target = order_key(ticket)
    case = cases[uid]
    tree = trees[f"{uid}-{start if uid in ('U01', 'U02') else 0}"]
    path = tree["path"]
    paths = sorted([s for s in tree["siblings"] if s != path][:4] + [path])
    lines = ticket["prompt"].splitlines()
    labels = {}
    for line in lines[1:3]:
        match = re.fullmatch(r"Mode ([AB]): (.+)", line)
        check(match and match[1] not in labels, f"{uid} mode lines")
        labels[match[1]] = case["contracts"].index(match[2])
    check(set(labels.values()) == {0, 1}, f"{uid} contracts")
    letters = "".join(sorted(labels, key=labels.get))
    check(ticket["meta"]["labels"] == letters, f"{uid} mapping")
    prefix = "\n".join([
        "Python compatibility task. The client needs one of two behaviors.",
        *lines[1:3], f"The installed mode is {letters[start]}.", "Project tree (excerpt):",
        *(f"  {p}" for p in paths), f"Installed {path} (excerpt):", case["files"][start],
    ])
    check(ticket["prompt"].startswith(prefix), f"{uid} public prefix")
    return prefix, letters[target], case["contracts"][target]


def factors(cell, letter, requirement):
    target = (f"Required mode: {letter}.", f"Required behavior: {requirement}")
    response = (
        ("If the installed code meets that requirement, reply KEEP. Otherwise give", "KEEP or "),
        ("Give", ""),
    )
    parameters = (
        "Keep the public parameters and support explicit options.",
        "Preserve parameter names, order and which arguments are optional. "
        "Default values may change to meet the requirement. Continue to honor explicitly supplied options.",
    )
    t, r, p = map(int, cell)
    return target[t], response[r], parameters[p]


def instruction(parts):
    target, (opening, allowed), params = parts
    return (f"Implementation order. {target}\n{opening} the complete replacement Python function "
            f"in one fenced python code block. Only this function may change. Use the available imports "
            f"and constants. {params} Reply with only {allowed}the code block. No explanation.")


def ranked(values, *tags):
    return sorted(values, key=lambda x: obj_digest(["order-instructions-v1", 20261215, *tags, x]))


def schedule(design):
    """Identify the unique balanced interleaving consistent with the header commitment."""
    matches = []
    for leading in combinations(range(10), 5):
        order = [(i, "wording_" + model) for i in range(10)
                 for model in ("gt" if i in leading else "tg")]
        if obj_digest(order) == design["order"]:
            matches.append(order)
    check(len(matches) == 1, "schedule digest or lead balance")
    check({i for i, wave in matches[0][::2] if wave == "wording_g"} == set(ranked(range(10), "first")[:5]),
          "seeded interleaving")
    return matches[0]


def verify_blocks(rows, projects, profile):
    check(sorted(projects) == list(PROJECTS), "project roster")
    check(projects == ranked(PROJECTS, "projects"), "seeded projects")
    placements, transitions = Counter(), Counter()
    for block in range(40):
        group = rows[8 * block:8 * block + 8]
        uid, start, target = order_key(group[0])
        check(uid == projects[block // 4] and len(set(map(order_key, group))) == 1,
              f"block {block} order")
        orders = ranked(product((0, 1), repeat=2), "order", profile, block // 4)
        check((start, target) == orders[block % 4], f"block {block} seeded order")
        cells = [r["meta"]["arm"] for r in group]
        check(sorted(cells) == list(CELLS), f"block {block} treatments")
        codes = ranked(CELLS, profile, block // 8, "labels")
        first = ranked(range(8), profile, block // 8, "step")[block % 8]
        check([(codes.index(c) - first) % 8 for c in cells] == [0, 1, 7, 2, 6, 3, 5, 4],
              f"block {block} square")
        placements.update(enumerate(cells))
        transitions.update(zip(cells, cells[1:]))
        if (block + 1) % 8 == 0:
            check(placements == Counter(product(range(8), CELLS)), f"positions through block {block}")
            check(transitions == Counter(permutations(CELLS, 2)), f"precedence through block {block}")
            placements.clear()
            transitions.clear()


def verify_messages(rows, prior, cases, trees):
    tickets = {order_key(r): r for r in prior if r["meta"]["stage"] == "ticket"}
    check(set(tickets) == set(product(PROJECTS, range(2), range(2))), "baseline orders")
    old_text = {r["prompt"] for r in prior}
    old_requests = {r["request_sha256"] for r in prior}
    messages = {}
    changes = {}
    for i, row in enumerate(rows):
        key = order_key(row)
        cell = row["meta"]["arm"]
        old = tickets[key]
        where = f"{key} {cell}"
        check(row["meta"] == dict(old["meta"], arm=cell, block=i // 32), where + " metadata")
        check(row["options"] == old["options"] == OPTIONS and row["schema"] is old["schema"] is None,
              where + " settings")
        prefix, letter, requirement = visible_ticket(old, cases, trees)
        components = factors(cell, letter, requirement)
        check(row["prompt"] == prefix + instruction(components), where + " wording")
        for field, pool in (("prompt", old_text), ("request_sha256", old_requests)):
            check((row[field] in pool) == (cell == "000"), where + " baseline overlap")
            if cell == "000":
                check(row[field] == old[field], where + " paired baseline")
        check((*key, cell) not in messages, where + " duplicate")
        messages[*key, cell] = row["prompt"]
        changes[key, cell] = components
    for key in tickets:
        for a, b in EDGES:
            check([x != y for x, y in zip(changes[key, a], changes[key, b])] ==
                  [x != y for x, y in zip(a, b)], f"{key} toggle {a} to {b}")
    return tickets, messages


def exposure(rows, cases):
    """Existing examples in installed docstrings survive the no-extra-example restriction."""
    examples = {uid for uid, case in cases.items() if all(
        ">>>" in (ast.get_docstring(ast.parse(source).body[-1]) or "") for source in case["files"])}
    check(all((">>>" in r["prompt"]) == (r["meta"]["uid"] in examples) for r in rows),
          "doctest provenance")
    gaps = {}
    for label, working in (("working", True), ("change", False)):
        covered = {(r["meta"]["arm"], i % 8) for i, r in enumerate(rows)
                   if (r["meta"]["start"] == r["meta"]["confirmation"]) == working}
        gaps[label] = 64 - len(covered)
    return dict(doctest_projects=sorted(examples), messages_with_doctests=sum(
        r["meta"]["uid"] in examples for r in rows), empty_cell_positions=gaps)


def audit_plans(root=ROOT):
    reports, plans, tickets = {}, {}, {}
    all_ids = set()
    common = None
    checksum = (root / "wording/rosters.sha256").read_text().splitlines()
    check(sorted(checksum) == sorted(f"{HEADERS[w]}  {w}" for w in WAVES), "roster checksums")
    for wave, model in WAVES.items():
        past = "clarify_" + wave[-1]
        header, rows = frozen(root, wave)
        old, prior = frozen(root, past)
        for r in rows + prior:
            check(r["trial_id"] not in all_ids, "reused trial id")
            all_ids.add(r["trial_id"])
        check(header["model"] == old["model"] == model and header["seed"] == old["seed"] == 20261215,
              f"{wave} model or seed")
        check(all(header[k] == old[k] for k in ("manifest", "ollama")), f"{wave} model version")
        check(header["count"] == 320 and header["maximum_output_tokens"] == 320 * OPTIONS["num_predict"],
              f"{wave} capacity")
        check(Counter(r["meta"]["stage"] for r in prior) == {"decision": 1000, "ticket": 40},
              f"{wave} baseline exclusions")
        check(digest((root / "wording/PROTOCOL.md").read_bytes()) == header["sources"]["wording/PROTOCOL.md"],
              f"{wave} protocol")
        design = header["design"]
        check(design["start_before"] == "2026-12-16T09:30:00+00:00" and
              design["stop_utc"] == "2026-12-16T14:15:00+00:00", f"{wave} window")
        cases = {c["id"]: c for c in reference(root, header, "upstream/cases.json")}
        trees = reference(root, header, "trees/tree_index.json")
        leads = [design["projects"][i] for i, w in schedule(design)[::2] if w == wave]
        verify_blocks(rows, design["projects"], wave[-1])
        tickets[wave], texts = verify_messages(rows, prior, cases, trees)
        check(common is None or common == (design, texts), "between-profile order or stimuli")
        common = design, texts
        plans[wave] = rows
        overlap = {r["request_sha256"] for r in rows} & {r["request_sha256"] for r in prior}
        reports[wave] = dict(assignments=len(rows), orders=len(tickets[wave]), matched_000=len(overlap),
                             new_requests=len(rows) - len(overlap), excluded_decisions=len(prior) - len(tickets[wave]),
                             toggles_checked=len(EDGES) * len(tickets[wave]), balanced_squares=len(rows) // 64,
                             leads=leads, plan_sha256=header["plan_sha256"],
                             exposure=exposure(rows, cases))
    return reports, plans, tickets


if __name__ == "__main__":
    print(json.dumps(audit_plans()[0], sort_keys=True, indent=2))
