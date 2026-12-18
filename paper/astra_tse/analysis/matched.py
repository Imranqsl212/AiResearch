"""Match explicit and inferred decisions at a fixed physical target.

This is a retrospective reindexing of the original observations. A single
installation contributes one trial to each displayed-mode by target-mode cell.
"""
from collections import Counter
from itertools import product

from .archive import INVALID, SIDS, check
from .pairs import ARMS, value

LETTERS = "AB"
PAIRS = tuple("".join(x) for x in product(LETTERS, repeat=2))
SIDES = (0, 1)
CATEGORIES = ("all_correct", "all_wrong", "first_target", "second_target", "only_A", "only_B",
              "opposite_orientations", "one_correct_pair", "one_reversed_pair", "incomplete_menu")


def letter(binding, flip):
    if binding == INVALID:
        return "X"
    check(binding in SIDES and flip in SIDES, "destination outside menu")
    return LETTERS[binding ^ flip]


def match(block, secondary=False):
    """Pair each explicit order with the visible deck giving the same best action."""
    seen = set()
    for flip, direct in product(SIDES, ARMS["direct"]):
        target = block.target(direct)
        hidden = "high" if block.shown == target else "low"
        check(block.target(hidden) == target and block.target(direct) == target, "target drift")
        displayed, wanted = (letter(k, flip) for k in (block.shown, target))
        d, h = (block.answers[flip, arm] for arm in (direct, hidden))
        a, b = (letter(value(v, secondary), flip) for v in (d, h))
        key = displayed+wanted
        check(key not in seen and (displayed == wanted) == (hidden == "high"), "cell key")
        seen.add(key)
        yield dict(series=block.code, case=block.case, mode_A=SIDS[flip], installed=SIDS[block.start],
                   shown=SIDS[block.shown], target=SIDS[target], display_label=displayed,
                   target_label=wanted, direct_arm=direct, evidence_arm=hidden,
                   direct_id=d.trial, evidence_id=h.trial, direct_choice=a, evidence_choice=b,
                   direct_hit=a == wanted, evidence_hit=b == wanted, exact=d.raw == h.raw)
    check(seen == set(PAIRS), "unbalanced cell design")


def shape(block, task, secondary):
    """Partition the 16 complete binary patterns and keep unusable outcomes apart."""
    x, y = ARMS[task]
    first = block.target(x)
    rows = []
    for f in SIDES:
        a, b = (value(block.answers[f, k], secondary) for k in (x, y))
        if INVALID in (a, b):
            return "incomplete_menu"
        rows.append((a ^ first, b ^ first))
    if rows[0] == rows[1]:
        return {(0, 1): "all_correct", (1, 0): "all_wrong",
                (0, 0): "first_target", (1, 1): "second_target"}[rows[0]]
    active = [r for r in rows if r[0] != r[1]]
    if not active:
        # Both rows are constant in physical space but they select different destinations.
        return "only_"+letter(rows[0][0] ^ first, 0)
    if len(active) == 2:
        return "opposite_orientations"
    return "one_correct_pair" if active[0][0] == 0 else "one_reversed_pair"


def invariance(blocks, arm, secondary):
    """Hold the entire request and deck fixed in physical space, swap the names."""
    counts = Counter(dict.fromkeys(("same_binding", "same_letter", "incomplete_menu"), 0))
    for b in blocks:
        a, z = (value(b.answers[f, arm], secondary) for f in SIDES)
        if INVALID in (a, z):
            counts["incomplete_menu"] += 1
        else:
            counts["same_binding" if a == z else "same_letter"] += 1
    return dict(counts)


def cell(rows):
    amounts = Counter()
    outcomes = Counter()
    goals = Counter()
    for r in rows:
        a, b = r["direct_hit"], r["evidence_hit"]
        amounts.update(n=1, explicit=a, inferred=b, both=a and b, neither=not (a or b),
                       explicit_only=a and not b, inferred_only=b and not a, exact=r["exact"])
        outcomes[r["direct_choice"]+r["evidence_choice"]] += 1
        goals[r["direct_arm"]] += 1
    check(amounts["n"] == amounts["both"] + amounts["neither"] + amounts["explicit_only"]
          + amounts["inferred_only"] == sum(outcomes.values()), "matched cells")
    return dict(amounts, replies=dict(outcomes), orders=dict(goals))


def describe(blocks, secondary, cells, direct_ids):
    count = len(blocks)
    info = {}
    for match_key in PAIRS:
        subset = [r for r in cells if r["display_label"]+r["target_label"] == match_key]
        check(len(subset) == count == len({r["case"] for r in subset}), "cell denominator")
        report = cell(subset)
        report["explicit_only_cell_pass"] = len(
            {r["case"] for r in subset if r["direct_hit"]} - direct_ids)
        info[match_key] = report
    matrix = {}
    for task in ARMS:
        freq = Counter(shape(b, task, secondary) for b in blocks)
        check(sum(freq.values()) == count and not freq.keys()-set(CATEGORIES), "response pattern")
        matrix[task] = {key: freq[key] for key in CATEGORIES}
    repeat = {key: invariance(blocks, key, secondary) for key in (*ARMS["direct"], *ARMS["evidence"],
                                                                "mask")}
    return dict(n=count, cells=info, pooled=cell(cells), patterns=matrix, by_arm=repeat)


def analyze(waves, scores):
    profiles, rows = {}, []
    for key, table in scores.items():
        secondary = key.endswith("_read")
        group = waves[key.removesuffix("_read")]
        blocks = [group[k] for k in sorted(group)]
        cells = [r for b in blocks for r in match(b, secondary)]
        if not secondary:
            rows.extend(cells)
        passing = {r for r, pair in table["rows"].items() if pair["direct"]["passed"]}
        overall = describe(blocks, secondary, cells, passing)
        for task, slot in (("direct", "explicit"), ("evidence", "inferred")):
            main = table["all"][task]
            shapes, freq = overall["patterns"][task], overall["by_arm"]
            check(overall["pooled"][slot] == main["hits"], "matched hits "+key)
            check(shapes["all_correct"] == main["passed"], "shape count "+key)
            check(sum(freq[k]["same_binding"] for k in ARMS[task]) == main["consistent"],
                  "relabeling counts "+key)
            if not main["invalid"]:
                check(sum(shapes[k] for k in ("first_target", "second_target", "only_A", "only_B"))
                      == main["two_collisions"], "two identical pairs")
                check(shapes["one_correct_pair"]+shapes["one_reversed_pair"] ==
                      main["one_collision"], "single identical pair")
        if len(blocks) == 60:
            require_goals = {"keep": 30, "change": 30}
            check(all(row["orders"] == require_goals for row in overall["cells"].values()),
                  "unbalanced requested direction")
        selected = None
        if passing:
            selected = describe([b for b in blocks if b.case in passing], secondary,
                                [r for r in cells if r["case"] in passing], passing)
        profiles[key] = dict(all=overall, given_direct=selected)
    return profiles, rows
