"""Separate the fragility of an exact zero from the size of the performance gap."""
from .model import LABELS, Q, RAW, Page, require, result


def page():
    d = result("replacements")
    q = d[Q]
    p = Page("replacements","Response sensitivity","How easily could the zero change?",
        "Keep the orders fixed. Replace individual visible inference replies with optimal "
        "answers. Choose the most favorable locations. The first table counts installations "
        "by the number of replacements needed for complete success.",
        ["analysis/replacements.md","results/replacements.csv","results/replacements.json",
         "analysis/replacements.py","checks/replacements.py"])
    rows = []
    for s in RAW:
        hist = d[s]["sites"]["histogram"]
        require(len(hist)==5 and sum(hist)==60,"four decisions at each of 60 sites")
        rows.append([LABELS[s],*hist])
    p.table("Installations by number of missed inferences",
        ["Series","None","One","Two","Three","Four"],rows,[144,79,70,74,82,67],density="normal",
        note="Unusable replies count as misses. An installation contributes four visible "
             "decisions. A masked response never counts toward the four.")
    qsites = q["sites"]
    a,b = qsites["histogram"][1:3]
    others = qsites["target"]-a
    require(0<others<=b and a+2*others==qsites["minimum"],"two price levels")
    p.p(f'For Qwen3 letters, {a} installations missed just one inference. One correction '
        f'would break the zero. To match the {qsites["target"]} successes on orders, first '
        f'correct those {a} misses. Then choose {others} of the {b} sites that missed two. '
        f'This costs {qsites["minimum"]} replacements altogether.')
    rows = []
    for s in RAW:
        count = d[s]
        values = [count[k] for k in ("prompts","pairs","sites")]
        rows.append([LABELS[s],*[v for rec in values for v in (rec["target"],rec["minimum"])]])
    p.table("Minimum corrections to reach each explicit score",
        ["Series","Orders","Cost","Pairs","Cost","Sites","Cost"],rows,
        [137,82,61,63,56,63,54],density="normal",
        note="Orders, Pairs and Sites give the explicit successes out of 240, 120 and 60. "
             "Each Cost is in individual replies. A zero cost means the inference score "
             "already reaches that explicit score, even if both scores are zero.")
    p.p("At any one level the units are disjoint. Each missed decision in a unit must be "
        "corrected for it to pass. Sorting the units by misses and taking the cheapest "
        "ones gives the exact minimum. Each column solves a separate problem.")
    c = q["control"]
    p.p(f'Now vary the explicit replies instead. Qwen3 letters passed {c["keep"]} keep and '
        f'{c["change"]} switch orders out of 120 each. The screen requires {c["required"]} on '
        f'each margin. Losing {c["to_fail"]} correct switch replies would remove qualification.')
    p.note("These are targeted changes to a fixed record. One answer per prompt gives "
           "no estimate of how often an answer would differ on another run.")
    return p
