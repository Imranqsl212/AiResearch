"""Score one additional profile on the original 4,528 distinct messages.

This is a descriptive bridge. No repeats, additional model or follow-up panel
changes the decision for the three profiles in the original experiment.
"""
from collections import Counter, defaultdict

from .. import analyze, design, execute, extension, impact, paired_check, replication, transitions
from ..guard import check


def _release(rows, seen):
    result, _ = replication.summarize(rows, seen)
    # Reconstruct quartet patterns from the text, with the installed value
    # labeled A in the first pair and B in the second. Masks remain unscored.
    cells = defaultdict(dict)
    for item, answer in rows:
        case = item.meta["case"]
        installed, arm, target, _, _ = paired_check.parse(
            item.message, design.projects()[case]["parameter"])
        check(arm == item.arm and target == design.release_target(item.meta),
              "text and release metadata disagree")
        cells[case][installed, arm] = (answer, target)
    result["patterns"] = {}
    for contrast, arms in (("orders", ("keep", "change")), ("inference", ("high", "low"))):
        patterns = Counter()
        for case in cells.values():
            answers, targets = zip(*(case[k, a] for k in "AB" for a in arms), strict=True)
            patterns[paired_check.pattern(answers, targets)] += 1
        check(patterns.total() == 60 and patterns["all_correct"] == result["scores"][contrast+"_four"],
              "release pattern counts")
        result["patterns"][contrast] = dict(patterns)
    return result


def summarize(replies):
    """Return JSON-ready results using original denominators and control gates.

    Supply decoded letters keyed by item.uid. A present None is an unusable
    response, an absent key is unobserved. Unusable and missing replies both
    fail accuracy and incur the original loss penalty. Completion bounds permit
    only absent replies to change. Unknown keys and illegal letters are errors.
    """
    inputs = {"R": list(design.releases()), "C": list(design.transfers()),
              "B": list(design.routing())}
    labels = {item.uid: tuple(item.labels) for items in inputs.values() for item in items}
    check(len(labels) == sum(map(len, inputs.values())) == 4528, "bridge roster")
    check(all(uid in labels for uid in replies), "unexpected bridge uid")
    check(all(k is None or k in labels[uid] for uid, k in replies.items()), "unexpected bridge letter")
    rows = {p: [(item, replies.get(item.uid)) for item in items] for p, items in inputs.items()}
    seen = set(replies)
    coverage = {}
    for p, data in rows.items():
        received = sum(item.uid in seen for item, k in data)
        usable = sum(k is not None for item, k in data)
        coverage[p] = dict(assigned=len(data), received=received, usable=usable,
                           invalid=received-usable, missing=len(data)-received)

    panels = {"archive": impact.earlier(), "fresh": execute.validated_calls()[1]}
    release = _release(rows["R"], seen)
    bridge = analyze.bridge(rows["R"], "followup", panels, defaultdict(list), seen)
    tests = execute.read_std()
    first = [(x, k) for x, k in rows["C"] if x.meta["first"]]
    half, _ = extension.transfer(first, seen, tests)
    full, _ = extension.transfer(rows["C"], seen, tests)
    full["changes"], _ = transitions.paired(rows["C"], tests, full)

    routing, deployment = {}, {}
    for panel, table in panels.items():
        routing[panel], records = extension.routing(rows["B"], seen, execute.panels(table))
        # Preserve the original per-stratum and diagnostic summaries, including
        # the matched comparator and fee-adjusted loss for each ask condition.
        deployment[panel] = records
    packages = routing["fresh"]["packages"]
    check(packages == routing["archive"]["packages"], "deployment block mismatch")
    blocks = {key: sum(v[key] for v in packages.values())
              for key in ("both", "only_code", "only_table", "neither")}
    check(sum(blocks.values()) == 64, "deployment block coverage")
    return analyze.rounded(dict(coverage=coverage, release=release, bridge=bridge,
                                transfer_first=half, transfer_full=full, routing=routing,
                                routing_blocks=blocks, deployment=deployment))
