"""Units, labels and values for each artifact used by the article."""
from collections import Counter, defaultdict
from fractions import Fraction

from .measures import HOLDOUT, I, LIT, M, MATRIX, MENUS, Q, R, S, load, require, show

SERIES = {
    Q: ("Qwen3", "Letter", "structured_t"),
    "release_t": ("Qwen3", "Literal", "strict_t"),
    M: ("Ministral", "Letter", "structured_m"),
    "release_m": ("Ministral", "Literal", "strict_m"),
}
TASKS = {"direct": "Explicit", "evidence": "Inferred"}


def tab(caption, columns, rows, left, sources, note, *, wide=False, rules=(), pad=2.2):
    body = [[str(v) for v in row] for row in rows]
    require(rows and all(len(r) == len(columns) for r in body), caption)
    return dict(caption=caption, columns=columns, rows=body, left=left,
                sources=sources, note=note, wide=wide, rules=list(rules), pad=pad)


def sensitivity(s, limits, name):
    rate, masked = s["raw_mass_pp"], s["mask_mass_pp"]
    interval = limits[name]["gain"]["project"]
    require(round(s["difference_pp"], 4) == interval["estimate"], "paired change")
    lo, hi = interval["percentiles"]
    bounds = f"[{show(lo)}, {show(hi)}]" if lo != hi else "constant"
    return [show(rate), show(masked), show(s["difference_pp"]), bounds]


def models(summary, limits):
    controls, trials, gain = [], [], []
    for code, (name, reply, label) in SERIES.items():
        all_rows = summary["profiles"][code]["all"]
        d, e = all_rows["direct"], all_rows["evidence"]
        require(d["projects"] == e["projects"] == 60 and d["pairs"] == e["pairs"] == 120,
                "complete series")
        controls.append([name, reply, d["first"], d["second"], d["passed"], d["invalid_answers"]])
        for task, kind in TASKS.items():
            r = all_rows[task]
            trials.append([name, reply, kind, r["both"], r["opposite"], r["same"], r["invalid"],
                           r["exact"], r["passed"]])
        gain.append([name, reply, *sensitivity(e, limits, label)])
    return dict(
        explicit=tab("Following explicit orders on 60 installations",
            ["Model", "Reply", "Keep", "Switch", "All four", "Invalid"], controls, 2,
            [S+"#profiles.*.all.direct"],
            "Keep and switch each count hits out of 120. All four counts installations. "
            "Invalid counts replies outside the menu among the 240 explicit orders.", rules=(2,)),
        patterns=tab("Responses to 120 pairs per task, model and interface",
            ["Model", "Reply", "Task", "Both right", "Both wrong", "Same value", "Unusable",
             "Same text", "All four"], trials, 3, [S+"#profiles.*.all"],
            "The first four counts partition the pairs. Same value requires two usable replies. "
            "Unusable means at least one rejection. Same text counts exact matches independently of "
            "usability. All four counts installations out of 60. For inferred requests, right means "
            "the more likely action.", wide=True, rules=(2, 4, 6), pad=3),
        agreement=tab("Expected agreement with a hidden request",
            ["Model", "Reply", "Deck", "Mask", "Gap", "95% range"], gain, 2,
            [S+"#profiles.*.all.evidence", I+"#*.gain.project"],
            "Deck and mask are percentages over 60 installations. The gap is their paired difference "
            "in points. Ranges resample installations. A constant gap has no variation to resample.",
            rules=(2,), pad=1.7))


def match_labels():
    source = load(MATRIX)[Q]["all"]
    fields = ("explicit", "inferred", "both", "neither")
    cell = source["cells"]
    keys = ("AA", "AB", "BA", "BB")
    require(set(cell) == set(keys) and all(r["n"] == 60 for r in cell.values()), "label cells")
    rows = [[code[0], code[1], *(cell[code][f] for f in fields)] for code in keys]
    total = [source["pooled"][f] for f in fields]
    require(total == [sum(col) for col in list(zip(*rows))[2:]], "label totals")
    rows.append(["Total", "", *total])
    return tab("Qwen3 letters for the same optimal action",
        ["Shown", "Best", "Explicit", "Inferred", "Both", "Neither"], rows, 2,
        [MATRIX+"#pickrelease_t.all.{cells,pooled}"],
        "Shown identifies the letter assigned to the observed value. Best is the optimal letter "
        "in both tasks. Each row counts 60 installations. The last two columns count matches "
        "to Best on both tasks or on neither. Totals pool four decisions per installation.",
        rules=(4,), pad=1.9)


def callers(summary):
    directions = load("callers.csv")
    counts = defaultdict(Counter)
    fields = ("switch_only", "keep_only", "both", "neither")
    for row in directions:
        if row["status"] in ("different", "same"):
            key = row["release_test"]
            require(key in fields, "unknown comparison")
            counts[row["project"]][key] += 1
    total = sum(counts.values(), Counter())
    require(all(total[k] == summary["callers"]["outcomes"][k] for k in fields), "caller sums")
    rows = []
    for name, cells in [*sorted(counts.items()), ("Total", total)]:
        require(sum(cells.values()) % 2 == 0, "unpaired inputs")
        rows.append([name, sum(cells.values())//2, *(cells[k] for k in fields)])
    return tab("Which file matches the other release?",
        ["Package", "Inputs", "Edit", "Original", "Both", "Neither"], rows, 1,
        ["callers.csv#project,status,release_test", S+"#callers.outcomes"],
        "Each returning input contributes two directions. Edit and Original count directions where "
        "that file alone matches. Every explicit override stayed stable. Ten incomplete inputs "
        "and one with a reference exception are separate.", rules=(len(counts),), pad=2.1)


def suites():
    observed = defaultdict(dict)
    for r in load("suites.csv"):
        if int(r["returning"]) > 0:
            key = r["project"], r["base"], int(r["returning"]), r["release_test"]
            require(r["series"] not in observed[key], "duplicate caller suite")
            observed[key][r["series"]] = "Yes" if int(r["all_direct"]) else "No"
    rows = []
    what = {"both": "Both", "neither": "Neither", "keep_only": "Original", "switch_only": "Edit"}
    for (name, base, n, test), orders in sorted(observed.items()):
        require(set(orders) == set(SERIES), "mismatched suite")
        rows.append([name, base.title(), n, what[test], orders[Q], orders["release_t"]])
    return tab("Qwen3 orders and tests on the assigned release",
        ["Package", "Base", "Inputs", "Match", "Letter", "Literal"], rows, 2,
        ["suites.csv#project,base,returning,release_test,all_direct"],
        "Match identifies the files that agree with the other release on every returning input. "
        "Yes means the model satisfied all four explicit orders. A test supports the switch alone "
        "only in rows marked Edit. Each model decision is reused for every input on that base.",
        pad=1.65)


def migration():
    data = load(HOLDOUT)["migration"]
    directions = data["directions"]
    fields = ("fixed","signal")
    rows = []
    totals = Counter()
    size = 0
    for name, panels in sorted(directions.items()):
        cells = []
        require(len(panels)==2, "both migration directions")
        for j, block in enumerate(panels):
            require(block["n"]==4 and block["denominator"]==160, "complete direction")
            size += block["denominator"]
            for key in fields:
                totals[j,key] += block["counts"][key]
                cells.append(show(float(Fraction(block["rates"][key])*100),1))
        rows.append([name,*cells])
    require(size==data["denominator"] and all(
        totals[0,key]+totals[1,key]==data["counts"][key] for key in fields),"migration sums")
    rows.append(["Total",*[show(200*totals[j,key]/size,1) for j in (0,1) for key in fields]])
    return tab("Mismatch on four new inputs per package",
        ["Package","Up, fixed","Signal","Down, fixed","Signal"],rows,1,
        [HOLDOUT+"#migration.directions.*",HOLDOUT+"#migration.counts"],
        "Up migrates from the older release to the newer one. Down reverses that direction. "
        "Each pair of columns gives mismatch percentages without and with the recorded "
        "result and sampling rule. Each package has equal weight. A traced exception "
        "counts as an observation.",rules=(len(directions),),pad=2)


def restrictions():
    data = load(R)
    keys = {"all": "All", "no_overlap": "No earlier name", "same_layout": "Same layout",
            "singletons": "Single package", "combined": "All three",
            "with_none": "With None", "without_none": "Without None", "matched_tree": "Same syntax",
            "old_base": "Older base", "new_base": "Newer base"}
    rows = []
    for key, label in keys.items():
        if key == "with_none":
            group = load(MENUS)["strata"][key]
            n = group["sites"]
            first, second = (group["direct"][k]["passed"] for k in (Q, LIT))
            same = data["all"]["series"][Q]["exact"] - data["without_none"]["series"][Q]["exact"]
        else:
            a, b = (data[key]["series"][k] for k in (Q,LIT))
            n, first, second, same = a["n"], a["direct"], b["direct"], a["exact"]
            require(b["n"] == n and a["evidence"] == b["evidence"] == 0, key)
        rows.append([label, n, first, second, f"{same}/{2*n}"])
    return tab("Qwen3 under changes in package composition",
        ["Subset", "N", "Letter", "Literal", "Same text"], rows, 1,
        [R+"#*.series.pickrelease_t", R+"#*.series.release_t", MENUS+"#strata.with_none"],
        "N counts installations. Letter and Literal count all four explicit orders correct. "
        "Neither interface passed all four inferences at any site. Same text counts identical "
        "letter replies on opposing decks. Single package retains namespaces with just one "
        "distribution.", rules=(1, 5, 7, 8), pad=2)


def tables():
    summary = load(S)
    return dict(models(summary, load(I)), matched=match_labels(), callers=callers(summary), suites=suites(),
                migration=migration(), subsets=restrictions())


FIGURES = {
    "decision": dict(wide=True,
        caption=("What a fixed display tells us about the request. The MessagePack example uses "
                 "the recorded decks and Qwen3 replies for one assignment of labels. The runner "
                 "is hypothetical. Both requests have prior probability one half. With nine H "
                 "cards the preferred action is to switch to False. With one, it is to keep True."),
        sources=["installations.csv#R027", "pairs.csv#pickrelease_t.R027.old"]),
    "breakdown": dict(wide=True,
        caption=("Success on one prompt, both prompts in a pair and all four prompts at one "
                 "installation. Denominators per series and task are 240, 120 and 60, respectively. "
                 "Intervals span the central 95% of estimates from resampling repository namespaces "
                 "with package weights. Some intervals fit inside the symbols."),
        sources=[I+"#*.{direct_hits,evidence_hits,direct_pairs,evidence_pairs,all_four,reversal}.namespace"]),
    "tradeoff": dict(wide=False,
        caption=("Expected agreement given a hidden keep or switch request. Bars compare visible "
                 "and masked decks on the same 60 installations. The dashed guides mark 50% within "
                 "each class. The optimal rule with a visible deck attains 90% in each class. "
                 "Unmatched replies receive no credit."),
        sources=[S+"#diagnostics.*.weighted"]),
}
