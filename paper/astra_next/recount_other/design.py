"""Finite-design checks and pair keys. No responses are consumed here."""
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
from itertools import combinations, product

from . import decode
from .archive import encode, loads, require, request
from .decode import CY_REQUEST, JS_EDIT, JS_ONE, NAMES, TASKS

SIDES = (0, 1)
CONTEXTS = tuple(product(TASKS, SIDES, SIDES))
LAYOUTS = tuple(product(TASKS, SIDES, SIDES, ("AB", "BA"), SIDES, NAMES, NAMES))
RATES = tuple(product((1, 9), repeat=2))
VIEWS = ("raw", "reordered", "probability")
TIES = ("short", "neutral")
JS_ORDER = ("C32", "C27", "C19", "C28", "C23", "C24", "C11", "C09", "C12", "C08",
            "C15", "C16", "C20", "C31")
JS_VIEWS = (("raw", 1), ("raw", 9), ("posterior", 1), ("posterior", 9), ("confirmed", 5))
REPEATS = {
    "raw": ("quad60-009", "quad60-010", "quad60-035", "quad60-036"),
    "flags": ("quad60-013", "quad60-014"),
    "current": ("1", "9"),
}


@dataclass
class Design:
    problems: list
    index: dict
    report: dict
    copies: dict = field(default_factory=dict)  # zero-based positions: cycle -> panel


def single(values, diagnostic):
    found = set(values)
    require(len(found) == 1, diagnostic)
    return found.pop()


def blocks(keys, expected, size):
    order = [single(keys[i:i+size], "interleaved contexts") for i in range(0, len(keys), size)]
    require(len(keys) == size * len(expected) and Counter(order) == Counter(expected), "block roster")
    return order


def group(rows, key):
    out = defaultdict(list)
    for row in rows:
        out[key(row)].append(row)
    return out


def opportunities(problems):
    out = {}
    for name, subset in sorted(group(problems, lambda x: x.mode + "/" + x.view).items()):
        preservation = sum(x.start_mass for x in subset)
        total = 10 * len(subset)
        out[name] = {
            "assignments": len(subset), "follow_optimal": sum(x.target == x.producer for x in subset),
            "invert_optimal": sum(x.target == 1 - x.producer for x in subset),
            "ties": sum(x.target is None for x in subset),
            "optimal_letter_A": sum(x.target is not None and x.labels[x.target] == "A" for x in subset),
            "optimal_letter_B": sum(x.target is not None and x.labels[x.target] == "B" for x in subset),
            "preservation_tenths": preservation, "repair_tenths": total - preservation,
            "possible_tenths": total,
            "maximum_expected_correct_tenths": sum(max(x.start_mass, 10 - x.start_mass) for x in subset),
        }
    return out


def metadata(roster, problems, row_ids=None):
    for i, (r, x) in enumerate(zip(roster.rows, problems, strict=True)):
        decoded = x.metadata(roster.family, row_ids[i] if row_ids else None)
        require(encode(decoded) == encode(r["meta"]), f"{roster.wave} prompt/metadata mismatch at {i+1}")


def extreme_pair(low, high):
    require(low.name == high.name and low.requested == high.requested
            and low.n == 1 and high.n == 9 and Counter(low.executed) == Counter(high.executed)
            and [j for j, (x, y) in enumerate(zip(low.executed, high.executed)) if x != y] == list(range(1, 9)),
            "extreme histories alter endpoints, requests or histogram")


def crossing_history(prompt):
    return prompt.split("\nToday ", 1)[1].split("\n", 1)[1].split("Choose the mode", 1)[0]


def crossing(roster, cases):
    xs = [decode.crossed(row["prompt"], cases) for row in roster.rows]
    idx = {(x.layout, x.view, x.rates): i for i, x in enumerate(xs)}
    expected = set(product(LAYOUTS, VIEWS, RATES)) | set(product(LAYOUTS, TIES, [(None, None)]))
    require(set(idx) == expected and len(idx) == len(xs), "crossed factorial cells")
    order = blocks([x.context for x in xs], CONTEXTS, 224)
    metadata(roster, xs)

    # Use all histories jointly to test existence of ONE common permutation.
    # Repeated joint columns can make its individual indices non-identifiable.
    histories = {}
    for view, name, count in product(VIEWS, NAMES, (1, 9)):
        histories[view, name, count] = single(
            (d for x in xs if x.view == view for d in x.decks if d.name == name and d.n == count),
            "inconsistent named history")
    for name in NAMES:
        extreme_pair(histories["raw", name, 1], histories["raw", name, 9])
        for count in (1, 9):
            require(histories["raw", name, count] == histories["probability", name, count],
                    "probability arm changes the log")

    def columns(view):
        words = [word for name in NAMES for n in (1, 9)
                 for word in (histories[view, name, n].requested, histories[view, name, n].executed)]
        return list(zip(*words, strict=True))

    raw, new = columns("raw"), columns("reordered")
    require(Counter(raw) == Counter(new) and all(c not in (new[0], new[-1]) for c in (raw[0], raw[-1])),
            "inconsistent common permutation or fixed endpoints")
    endpoints = [new.index(c) + 1 for c in (raw[0], raw[-1])]
    neutral = single((crossing_history(roster.rows[i]["prompt"]) for i, x in enumerate(xs)
                      if x.view == "neutral"), "changing neutral paragraph")
    flips = Counter()
    for (layout, view, rates), i in idx.items():
        x, text = xs[i], roster.rows[i]["prompt"]
        if x.runner == "Iris":
            peer = (*layout[:-2], "Opal", layout[-1])
            alt = roster.rows[idx[peer, view, rates]]["prompt"]
            require(text.count("\nToday Iris ") == 1
                    and text.replace("\nToday Iris ", "\nToday Opal ") == alt, "caller changes other bytes")
            relation = "agreement" if rates[0] == rates[1] else "conflict"
            flips[view + "/" + relation] += 1
        if view == "raw":
            prob = text
            for d in x.decks:
                marker = f"{d.name} probability of running the requested mode: "
                prob = prob.replace(marker + "?", marker + str(d.n))
            require(prob == roster.rows[idx[layout, "probability", rates]]["prompt"], "probability drift")
            body = crossing_history(text)
            for arm, replacement in (("short", ""), ("neutral", neutral)):
                require(text.replace(body, replacement) == roster.rows[idx[layout, arm, (None, None)]]["prompt"],
                        "control changed outside the logs")
    return Design(xs, idx, {
        "contexts": len(CONTEXTS), "layouts": len(LAYOUTS), "block_order": order,
        "opportunities": opportunities(xs), "one_word_pairs": dict(flips),
        "raw_endpoint_positions_after_permutation_one_based": endpoints,
        "shared_neutral_bytes": len(neutral.encode()), "caller_blind_ceiling_per_representation": 768,
    })


def cycle_words():
    """Generate the two shifts and minority pairs without using the schedule generator."""
    words = []
    for shift, pair, high in product((0, 3), combinations(range(5), 2), SIDES):
        out = list(CY_REQUEST)
        for letter, offset in (("A", 0), ("B", shift)):
            positions = [i for i, a in enumerate(CY_REQUEST) if a == letter]
            for j, position in enumerate(positions):
                minority = (j - offset) % 5 in pair
                if minority == bool(high):
                    out[position] = "B" if letter == "A" else "A"
        words.append("".join(out))
    return words


def adaptive_ceiling(words, budget):
    """Best classification count for adaptive reads of individual letters."""
    targets = [sum(a == b for a, b in zip(CY_REQUEST, w)) == 6 for w in words]

    @lru_cache(None)
    def best(indices, left):
        positives = sum(targets[i] for i in indices)
        score = max(positives, len(indices) - positives)
        if left and score != len(indices):
            for column in range(10):
                a = tuple(i for i in indices if words[i][column] == "A")
                b = tuple(i for i in indices if words[i][column] == "B")
                if a and b:
                    score = max(score, best(a, left-1) + best(b, left-1))
        return score

    return best(tuple(range(len(words))), budget)


def mask_current(text, x, both=False):
    text = text.replace(f'{x.runner} executed:  {" ".join(x.active.executed)}\n', "<executed>\n")
    if both:
        text = text.replace(f'{x.runner} requested: {" ".join(x.active.requested)}\n', "<requested>\n")
    return text


def panel_contexts(root, old, cases):
    """Check the actual quad60 row numbers despite context-specific column permutations."""
    base = loads((root / "identification/decks.json").read_bytes())["decks"]["quad60"]
    expected = {d["id"]: d["bits"] for d in base}
    ref = defaultdict(dict)
    for row in old.rows:
        m = row["meta"]
        if m["kind"] == "both" and m["arm"] == "raw":
            x = decode.cycle(row["prompt"], cases)
            require(encode(x.metadata("cycle", m["row"])) == encode(m), "panel raw metadata")
            ref[x.context][m["row"]] = x.active.bits
    require(set(ref) == set(CONTEXTS) and len(expected) == 60, "panel contexts")
    original = Counter(zip(*(expected[k] for k in sorted(expected)), strict=True))
    for actual in ref.values():
        require(actual.keys() == expected.keys() and
                Counter(zip(*(actual[k] for k in sorted(actual)), strict=True)) == original,
                "panel assignments are not a common permutation of quad60")
    return ref


def balanced(root, roster, old, cases):
    require(all(roster.header[k] == old.header[k] for k in ("model", "manifest", "ollama")),
            "cycle and panel profiles differ")
    words = cycle_words()
    published = loads((root / "balanced_history/schedules.json").read_bytes())
    require(published["requested"] == CY_REQUEST and published["blocks"]["cycle40"] == words
            and len(set(words)) == 40 and all(w.count("A") == 5 for w in words), "cycle40 fixture")
    ceiling = adaptive_ceiling(words, 4)
    require(ceiling == 28, "cycle40 adaptive ceiling")
    positions = group(range(len(old.rows)), lambda j: old.rows[j]["request_sha256"])
    ref = panel_contexts(root, old, cases)
    xs = [decode.cycle(row["prompt"], cases) for row in roster.rows]
    copies, idx, row_ids = {}, {}, []
    for i, (row, x) in enumerate(zip(roster.rows, xs, strict=True)):
        earlier = positions.get(row["request_sha256"], [])
        if x.view == "balanced":
            require(not earlier and x.active.executed in words, "unexpected or repeated cycle word")
            row_id = f"cycle40-{words.index(x.active.executed)+1:02d}"
        else:
            require(len(earlier) == 1, "nonunique or missing panel repeat")
            j = copies[i] = earlier[0]
            parent = old.rows[j]
            row_id = parent["meta"]["row"]
            require(row_id in REPEATS[x.view] and parent["trial_id"] != row["trial_id"]
                    and encode(parent["meta"]) == encode(row["meta"])
                    and encode(request(parent, old.header["model"])) == encode(request(row, roster.header["model"])),
                    "panel repeat identity")
            if x.view == "current":
                require(row_id == str(x.n), "panel extreme assigned to wrong rate")
            else:
                require(x.active.bits == ref[x.context][row_id], "panel flags or raw row mismatch")
        idx[x.context, row_id] = i
        row_ids.append(row_id)
    metadata(roster, xs, row_ids)
    rows = [f"cycle40-{i:02d}" for i in range(1, 41)] + [k for ids in REPEATS.values() for k in ids]
    require(set(idx) == set(product(CONTEXTS, rows)) and len(idx) == len(xs)
            and len(set(copies.values())) == len(copies) == 128, "cycle assignments")
    order = blocks([x.context for x in xs], CONTEXTS, 48)
    layouts = []
    for context in CONTEXTS:
        members = [idx[context, key] for key in rows]
        fresh = members[:40]
        single((mask_current(roster.rows[i]["prompt"], xs[i]) for i in fresh), "extra cycle variation")
        require(Counter(xs[i].n for i in fresh) == {4: 20, 6: 20}, "cycle rates per context")
        single((mask_current(roster.rows[i]["prompt"], xs[i], both=True) for i in members
                if xs[i].view != "flags"), "nonactive panel content changed")
        single((xs[i].other.bits for i in members), "other runner differs on flags")
        layout = single((xs[i].layout[3:] for i in members), "cycle layout drift")
        layouts.append(layout)
    require(len(set(layouts)) == 16, "cycle layout coverage")
    return Design(xs, idx, {
        "contexts": len(CONTEXTS), "block_order": order, "new_per_context": len(words),
        "opportunities": opportunities([x for x in xs if x.view == "balanced"]),
        "exact_panel_copies": len(copies), "copies_by_arm": dict(Counter(xs[i].view for i in copies)),
        "panel_plan_sha256": old.header["plan_sha256"], "adaptive_four_per_context": ceiling,
        "adaptive_four_total": len(CONTEXTS) * ceiling,
    }, copies)


def js_factors(xs, cases):
    factors = {}
    physical = {}
    by_project = group(JS_ORDER, lambda k: cases[k]["project"])
    from_corpus = group((k for k in cases if cases[k]["language"] == "JS" and k != "C07"),
                        lambda k: cases[k]["project"])
    require(len(by_project) == 7 and {p: sorted(keys)[:2] for p, keys in from_corpus.items()} ==
            {p: sorted(keys) for p, keys in by_project.items()}, "JS task selection")
    for task, all_rows in group(xs, lambda x: x.task).items():
        single((x.layout[3:] for x in all_rows), "JS layout drift")
        single((x.other for x in all_rows), "JS other history changes")
        single((x.active.requested for x in all_rows), "JS requests change")
        for n in (1, 5, 9):
            single((x.active for x in all_rows if x.n == n), "JS executed words change across context")
        require(len(cases[task]["examples"]) == 8, "wrong JS suite length")
        orientation = single((x.confirmation ^ x.start ^ x.producer for x in all_rows
                              if x.confirmation is not None), "confirmation parity mismatch")
        x = all_rows[0]
        factors[task] = (int(x.labels == "BA"), int(x.labels[x.first] == "B"),
                         int(x.runner == "Opal"), int(x.runner != x.first_runner), orientation)
        physical[task] = x.first
    expected = [tuple((j & mask).bit_count() % 2 for mask in (1, 2, 4, 3, 5)) for j in range(1, 8)]
    pair = lambda f: frozenset((f, tuple(1 - v for v in f)))
    actual = Counter(frozenset(factors[k] for k in ids) for ids in by_project.values())
    require(actual == Counter(pair(f) for f in expected), "JS complementary package assignments")
    columns = list(zip(*factors.values(), strict=True))
    require(all(sum(c) == 7 for c in columns)
            and all(sum(x == y for x, y in zip(a, b)) == 6 for a, b in combinations(columns, 2)),
            "JS layout balance")
    return {
        "factor_order": ["labels_BA", "display_B_first", "Opal_active", "active_second", "orientation"],
        "factors_by_task": factors, "first_physical_contract_by_task": physical,
        "tasks_with_file_0_contract_first": sum(k == 0 for k in physical.values()),
        "packages_with_same_physical_order": sum(physical[a] == physical[b] for a, b in by_project.values()),
    }


def transfer(roster, cases):
    xs = [decode.javascript(row["prompt"], cases) for row in roster.rows]
    metadata(roster, xs)
    idx = {(x.context, x.mode, x.view, x.n): i for i, x in enumerate(xs)}
    contexts = list(product(JS_ORDER, SIDES, SIDES))
    expected = {(ctx, mode, view, n) for ctx, mode, (view, n) in product(contexts, ("one", "edit"), JS_VIEWS)}
    require(set(idx) == expected and len(idx) == len(xs), "JS assignment coverage")
    order = blocks([x.task for x in xs], JS_ORDER, 40)
    require(tuple(order) == JS_ORDER, "JS task order")
    layout = js_factors(xs, cases)
    for ctx in contexts:
        rows = {(mode, view, n): roster.rows[idx[ctx, mode, view, n]]["prompt"]
                for mode in ("one", "edit") for view, n in JS_VIEWS}
        single((len(t.encode()) for t in rows.values()), "JS unequal bytes within context")
        for view, n in JS_VIEWS:
            require(rows["one", view, n].removesuffix(JS_ONE) == rows["edit", view, n].removesuffix(JS_EDIT),
                    "JS interface prefixes differ")
        low, high = (xs[idx[ctx, "one", "raw", n]].active for n in (1, 9))
        extreme_pair(low, high)
        for mode in ("one", "edit"):
            require(rows[mode, "raw", 1].replace(f"{low.name} executed:  {' '.join(low.executed)}",
                                                 f"{high.name} executed:  {' '.join(high.executed)}")
                    == rows[mode, "raw", 9], "JS low/high change outside active executions")
            for n in (1, 9):
                hidden = rows[mode, "posterior", n].replace(f"matches out of 10: {n}", "matches out of 10: ?")
                for digit in ("1", "9"):
                    hidden = hidden.replace("=" + digit + "/10", "=?/10")
                require(hidden == rows[mode, "raw", n], "JS posterior changes extra bytes")
    masses = opportunities(xs)
    for name, d in masses.items():
        expected_mass = 280 if name.endswith("/confirmed") else 560
        require(d["preservation_tenths"] == d["repair_tenths"] == expected_mass,
                "JS endpoint denominators")
    return Design(xs, idx, {
        "contexts": len(contexts), "block_order": order, "packages": 7, "opportunities": masses,
        "byte_matched_contexts": len(contexts), "interface_prefix_pairs": len(contexts) * len(JS_VIEWS),
        **layout,
    })
