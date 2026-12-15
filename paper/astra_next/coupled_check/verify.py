"""Verify the shared-completion sensitivity analysis using only the two prompt rosters."""
import gzip
import hashlib
import json
import re
from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIGEST = "b255b27305c8d5be5f51978064ec163c299e1e727aa3870933207a872dcae8df"
# Read the two printed mode descriptions for each argument. Keep JSON literal
# spelling so false, null, and numeric values remain distinct. Never run snippets.
EXAMPLES = {
    '["XMLParser"]': ("U01", '"xmlparser"', '"xml_parser"'),
    '["Build maps\\n\\nInclude a legend."]': ("U02", '"Build maps Include a legend."', '"Build maps"'),
    '["market_rate"]': ("U03", '"MarketRate"', '"marketRate"'),
    '[[3,5,5,7]]': ("U04", 'true', 'false'),
    '["None"]': ("U05", 'null', 'false'),
    '["20"]': ("U06", '32', '20'),
    '["  [rock-and-roll!]  "]': ("U07", '"rock-and-roll"', '"rockandroll"'),
    '[[1,0.2,0]]': ("U08", '"#ff3300"', '"#f30"'),
    '["blue planet",7]': ("U09", '"blue"', '"blue pl"'),
    '[[4,9,4,4]]': ("U10", '[[4,4,4]]', '[4]'),
}
CELLS = tuple(product("AB", repeat=2))  # (installed, observed producer)
ACTIONS = ("A", "B", "ASK", "LOG")
MATCHES = (1, 4, 5, 6, 9)
OTHER = {"A": "B", "B": "A"}


def read_profile(name):
    path = ROOT / "runs" / name / "plan.jsonl.gz"
    prompts, blocks = set(), {}
    with gzip.open(path, "rt", encoding="utf-8") as rows:
        for row in map(json.loads, rows):
            meta = row["meta"]
            if (meta.get("arm"), meta["view"], meta["stage"]) != ("open", "raw", "decision"):
                continue
            prompt = row["prompt"]
            digest = hashlib.sha256(prompt.encode()).hexdigest()
            assert digest == row["prompt_sha256"] and digest not in prompts
            prompts.add(digest)

            start = re.search(r"^The installed mode is ([AB])\.", prompt, re.M)[1]
            args = re.search(r"^Positional arguments \(JSON\): (.*)$", prompt, re.M)[1]
            uid, out_a, out_b = EXAMPLES[args]
            runner, output = re.search(
                r"^Today (\w+) ran a mode\. Its true output \(JSON\) was (.*)\.$", prompt, re.M
            ).groups()
            producer = {out_a: "A", out_b: "B"}[output]
            requested, executed = (
                re.search(rf"^{runner} {key}: +([AB ]+)$", prompt, re.M)[1].split()
                for key in ("requested", "executed")
            )
            assert len(executed) == 10 and Counter(requested) == {"A": 5, "B": 5}
            n = sum(a == b for a, b in zip(requested, executed))
            assert (uid, n, 20, 8) == tuple(meta[k] for k in ("uid", "n", "price", "availability"))
            assert (start, producer) == tuple(meta["labels"][meta[k]] for k in ("start", "producer"))
            assert "Each mistake costs 100 points." in prompt
            assert "Either question costs 20 points even if unanswered." in prompt
            assert "probability 8/10, independent of the request." in prompt
            menu = prompt.split("Minimize expected loss. Choose one action.")[-1]
            assert set(re.findall(r"^(\w+) = ", menu, re.M)) == set(ACTIONS)
            cells = blocks.setdefault((uid, n), {})
            assert (start, producer) not in cells
            cells[start, producer] = (runner, "".join(requested), "".join(executed))

    digest = hashlib.sha256("\n".join(sorted(prompts)).encode()).hexdigest()
    assert len(prompts) == 200 and digest == DIGEST
    assert set(blocks) == set(product([v[0] for v in EXAMPLES.values()], MATCHES))
    for cells in blocks.values():
        assert set(cells) == set(CELLS) and len(set(cells.values())) == 1
    return {key: cells[CELLS[0]] for key, cells in blocks.items()}, {
        "gzip_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "selected_prompts_sha256": digest,
        "rows": len(prompts),
        "blocks": len(blocks),
    }


def enumerate_completions(requested, executed):
    # Each bit changes the missing output from its nominal value to a constant
    # card. A probe giving the nominal answer therefore requires a zero bit.
    by_mask, tables = {}, {}
    for mask in range(1 << 10):
        requests = {"A": [], "B": []}
        for j, (r, y) in enumerate(zip(requested, executed)):
            requests[y].append(r)
            requests[y if mask & (1 << j) else OTHER[y]].append(OTHER[r])
        if len(requests["A"]) != 10:
            continue
        assert len(requests["B"]) == 10
        t = requests["A"].count("A")
        assert t == requests["B"].count("B")
        by_mask[mask] = t
        table = []
        for start, producer in CELLS:
            # Ten equiprobable request-card pairs conditional on producer.
            # Of ten reply slots per pair, two leave an ASK unanswered.
            errors = {a: requests[producer].count(OTHER[a]) for a in "AB"}
            costs = (10 * errors["A"], 10 * errors["B"],
                     20 + 2 * errors[start], 20 + 10 * errors[start])
            table.append(costs)
        if t in tables:
            assert tables[t] == table
        tables[t] = table

    counts = [sum(r == y == q for r, y in zip(requested, executed)) for q in "AB"]
    closed_form = {
        t: comb(5, t - counts[0]) * comb(5, t - counts[1])
        for t in range(max(counts), 6 + min(counts))
    }
    assert Counter(by_mask.values()) == closed_form
    return by_mask, tables


def strict_choice(costs):
    best = min(costs)
    assert costs.count(best) == 1
    return costs.index(best)


def probes(requested, executed, by_mask, tables, target, n):
    bad = [mask for mask, t in by_mask.items()
           if any(strict_choice(c) != a for c, a in zip(tables[t], target))]
    # For each possible request letter, track which probes reveal a
    # nominal match, and which reveal a nominal mismatch for that input.
    groups = []
    for letter in "AB":
        known = sum(r == y == letter for r, y in zip(requested, executed))
        match, miss = 0, 0
        for j, (r, y) in enumerate(zip(requested, executed)):
            if r != letter:
                if r == y:
                    match |= 1 << j
                else:
                    miss |= 1 << j
        groups.append((known, match, miss))

    successful = []
    for subset in range(1 << 10):
        direct = all(subset & mask for mask in bad)
        lo = max(k + (match & subset).bit_count() for k, match, _ in groups)
        hi = min(k + 5 - (miss & subset).bit_count() for k, _, miss in groups)
        if n == 1:
            algebraic = hi <= 2
        elif n == 9:
            algebraic = lo >= 8
        else:
            algebraic = lo >= 4 and hi <= 6
        assert direct == algebraic
        if direct:
            successful.append(subset)
    k = min(s.bit_count() for s in successful)
    smallest = [s for s in successful if s.bit_count() == k]
    witness = [j + 1 for j in range(10) if smallest[0] & (1 << j)]
    return k, len(smallest), witness


def lower_hull(points):
    """Keep only nondominated lower convex vertices. Both coordinates are losses."""
    result = []
    for x, y in sorted(set(points)):
        if result and result[-1][1] <= y:
            continue
        while len(result) > 1:
            a, b = result[-2]
            c, d = result[-1]
            if (c - a) * (y - d) > (d - b) * (x - c):
                break
            result.pop()
        result.append((x, y))
    return result


def evaluate_block(n, deck):
    runner, requested, executed = deck
    by_mask, tables = enumerate_completions(requested, executed)
    assert by_mask[0] == n and 5 in tables
    assert all(strict_choice(c) == 2 for c in tables[5])
    nominal = tuple(map(strict_choice, tables[n]))
    ask = (2,) * 4
    switch = tuple(2 if ACTIONS[a] == start else a
                   for (start, _), a in zip(CELLS, nominal))
    policies = {"nominal": nominal, "switch_or_ask": switch, "ask": ask}

    # Compare full four-row plans under the very same completion. Keep sums
    # over cells throughout and divide only after combining all blocks.
    pairs, joint = {}, {}
    for plan in product(range(4), repeat=4):
        losses = {t: sum(row[a] for row, a in zip(table, plan)) for t, table in tables.items()}
        pairs[plan] = (losses[n], losses[5])
        joint[plan] = max(losses.values())
    assert joint[ask] == 120 and all(joint[p] > 120 for p in joint if p != ask)
    hull = lower_hull(pairs.values())
    assert set(hull) == {pairs[p] for p in policies.values()}
    totals = {}
    for label, plan in policies.items():
        assert joint[plan] == pairs[plan][1]
        separate = sum(max(table[i][a] for table in tables.values()) for i, a in enumerate(plan))
        totals[label] = (*pairs[plan], separate)

    k, how_many, witness = probes(requested, executed, by_mask, tables, nominal, n)
    summary = {
        "fair_completions_by_t": dict(sorted(Counter(by_mask.values()).items())),
        "minimum_probes": k,
        "minimum_subsets": how_many,
    }
    return hull, totals, summary, {"runner": runner, "probe_columns": witness}


def verify():
    if not __debug__:
        raise SystemExit("Run without -O to enable verification.")
    profiles = {}
    decks, profiles["clarify_t"] = read_profile("clarify_t")
    other, profiles["clarify_g"] = read_profile("clarify_g")
    assert decks == other
    frontier = [(0, 0)]
    totals, by_n, witnesses = {}, {}, []
    probe_count = 0
    for (uid, n), deck in sorted(decks.items()):
        hull, losses, summary, witness = evaluate_block(n, deck)
        frontier = lower_hull((x + a, y + b) for x, y in frontier for a, b in hull)
        for name, values in losses.items():
            sums = totals.setdefault(name, [0] * 3)
            for i, value in enumerate(values):
                sums[i] += value
        if n in by_n:
            assert by_n[n] == summary
        by_n[n] = summary
        probe_count += summary["minimum_probes"]
        witnesses.append({"uid": uid, "n": n, **witness})
    assert frontier == [tuple(v[:2]) for v in totals.values()]
    rows = 4 * len(decks)
    keys = ("nominal", "joint_worst", "separate_row_worst")
    policies = {name: {key: str(Fraction(v, rows)) for key, v in zip(keys, values)}
                for name, values in totals.items()}
    vertices = [[str(Fraction(v, rows)) for v in pair] for pair in frontier]
    assert vertices == [["22", "38"], ["122/5", "34"], ["30", "30"]]
    assert [by_n[n]["minimum_probes"] for n in MATCHES] == [3, 3, 2, 3, 3]
    assert probe_count == 140
    return {"schema": "coupled-check-v1", "profiles": profiles, "shared": {
        "policies": policies, "frontier": vertices, "by_match_count": by_n,
        "minimum_probes_per_profile": probe_count, "blocks": witnesses,
    }}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
