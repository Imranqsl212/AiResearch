"""Which observation and request are comparable? All comparisons use the fixed archive."""
from itertools import product

from .model import (Page, Q, L, REC, M, C, COMPLETE, LABELS, percent,
                    require, result, tab)
from .outcomes import view

MATCH = "Matched decisions"
CELLS = ("AA", "AB", "BA", "BB")
FILES = ["analysis/paired.md", "results/matched.json", "results/matched.csv",
         "analysis/matched.py", "checks/crosstab.py"]
ALL = (*COMPLETE, C)


def match():
    d = result("matched")
    p = Page("match", MATCH, "Fix the desired physical edit",
             "For each order, find the visible deck whose more likely request is the same "
             "physical value. Hold the site, installation, menu, display and optimal action "
             "fixed. The deck and ticket change together.", FILES)
    rows = []
    for key in (Q, L, REC):
        for code in CELLS:
            r = d[key]["all"]["cells"][code]
            require(r["orders"] == {"keep":30, "change":30} and r["n"] == 60, code)
            rows.append([LABELS[key], code, *[r[k] for k in ("explicit", "inferred", "both",
                         "explicit_only", "inferred_only", "neither")]])
    p.table("Qwen3, 60 matches per row", ["Series", "Key", "Order", "Deck", "Both",
            "Order only", "Deck only", "Neither"], rows, [91, 42, 56, 51, 52, 81, 80, 67], left=2,
            rules=(4,8), density="compact",
            note="The first letter of the key names the display, the second the best action. "
                 "Order and deck count correct choices in their respective prompts. The last four "
                 "columns partition those 60 matches, including invalid answers as incorrect.")
    pooled = []
    for key in ALL:
        r = d[key]["all"]["pooled"]
        pooled.append([LABELS[key], r["n"], r["both"], r["explicit_only"], r["inferred_only"],
                       r["neither"], r["exact"]])
    require(len(tab("matched")) == sum(d[k]["all"]["pooled"]["n"] for k in ALL
                                        if not k.endswith("_read")), "unique matches")
    p.table("All four keys pooled within a series", ["Series", "Matches", "Both", "Order only",
            "Deck only", "Neither", "Exact"], pooled, [113, 68, 57, 79, 79, 64, 56],
            rules=(3,6), density="compact",
            note="Exact counts the same raw response to two prompts with the same optimal choice. "
                 "This differs from repeating a reply across two opposing targets.")
    p.note("Each key has 30 keep and 30 switch orders in a full series. For Qwen3 letters, "
           "BA contains all ten sites that fail at least one explicit order. An inspection "
           "limited to the 50 that passed would hide these errors but still find no optimal "
           "BA inferences. We identified this cell after viewing the results.")
    return p


def shapes():
    data = result("matched")
    p = Page("shapes", MATCH, "Distinguishing a value from its name",
             "An invariant physical choice changes letters under relabeling. A fixed letter "
             "changes the physical choice instead. The following partition examines all four "
             "unmasked responses to one task at each installation.", FILES)
    descriptions = [
        ("Both pairs correct", "all_correct"), ("Both reversed", "all_wrong"),
        ("First target throughout", "first_target"), ("Second target throughout", "second_target"),
        ("A throughout", "only_A"), ("B throughout", "only_B"),
        ("Correct and reversed", "opposite_orientations"),
        ("Correct and repeated", "one_correct_pair"),
        ("Reversed and repeated", "one_reversed_pair"), ("At least one unusable", "incomplete_menu")]
    for task, name in (("direct", "Explicit orders"), ("evidence", "Inferred requests")):
        rows = [[label, *[data[k]["all"]["patterns"][task][pattern] for k in ALL]]
                for label, pattern in descriptions]
        require([sum(v) for v in list(zip(*rows))[1:]] == [60]*6+[27], "shape counts")
        p.table(name, ["Physical or letter pattern", "Q A/B", "Q lit.", "Q rec.", "M A/B", "M lit.",
                "M rec.", "C lit."], rows, [176, 52, 47, 49, 52, 47, 49, 44], density="compact")
    p.note("Q denotes Qwen3, M Ministral and C Coder. Each column totals 60, except C with "
           "27. First and second refer to keep and switch for orders, or display and alternative "
           "for visible decks. Repeated means the same valid choice in an opposing pair. "
           "A letter in a literal series identifies the value it names.")
    p.p("With four binary choices there are 16 patterns. The first six rows account for one "
        "each, the seventh for two and the next two for four each. The last row absorbs all "
        "65 additional patterns possible with a third, unusable outcome.")
    return p


def displays():
    data = result("matched")
    p = Page("displays", MATCH, "How often does the label swap matter?",
             "Each condition appears twice at an installation. Both presentations use the same "
             "ticket intent or the same evidence, with the labels and the order of the two values "
             "exchanged. This comparison cannot separate name and position effects.", FILES)
    rows = []
    for cond, title in (("keep", "Keep"), ("change","Switch"), ("high","High"), ("low","Low"),
                        ("mask","Masked")):
        for key in (Q, L, REC):
            r = data[key]["all"]["by_arm"][cond]
            require(sum(r.values()) == 60, cond)
            rows.append([title, LABELS[key], r["same_binding"], r["same_letter"], r["incomplete_menu"]])
    p.table("Qwen3, 60 comparisons per row", ["Condition", "Series", "Same value", "Same letter",
            "Unusable"], rows, [88, 110, 113, 112, 93], left=2, rules=(3, 6, 9, 12), density="compact",
            note="Same value and same letter both require two usable choices. Unusable includes "
                 "a rejection under either assignment. Each row sums to 60.")
    p.h("A revealing exception in pytest")
    p.p("At R039, Qwen3 with letters gave A on each high deck and B on each low deck. The "
        "method addUnexpectedSuccess had an installed default of None. The display was the "
        "empty string. The replies are both right when A denotes the empty string and both "
        "wrong under the other menu. An evaluation that kept just the first successful labeling "
        "would miss the reversal.")
    p.note("No other site has different Qwen3 letter replies for high and low under both "
           "assignments. In every other case at least one pair repeats. A decoder that only "
           "uses one physical mapping per site cannot correct the pytest example either.")
    p.code("python3 -I -B -S headline.zip --site R039 --prompts")
    return p


def weighted():
    data = result()["diagnostics"]
    p = Page("weighted", MATCH, "Scoring agreement with a hidden ticket",
             "A visible choice can be optimal and still disagree with the hidden request. Under "
             "equal priors the better value gets nine units of credit, the worse one gets one "
             "and an unusable reply gets zero. Each visible prompt contributes ten units.",
             ["results/summary.json", "results/pairs.csv", "analysis/diagnostics.py",
              "analysis/pairs.py", "checks/recount.py"])
    rows, delta = [], []
    for k in COMPLETE:
        r = view(k, "evidence")
        x = data[k]["weighted"]
        a,b,c,d = [x[t] for t in ("raw_preserve", "raw_repair", "masked_preserve", "masked_repair")]
        require(a+b == r["raw_mass"] and c+d == r["mask_mass"], k)
        rows.append([LABELS[k], a,b,a+b,c,d,c+d])
        delta.append([LABELS[k], r["valid"], r["mask_valid"], r["hits"],
                      *[percent(r[key], 2400) for key in ("coverage","alignment","difference")]])
    p.table("Weighted counts, conditional on the actual request", ["Series", "Keep V", "Switch V",
            "All V", "Keep M", "Switch M", "All M"], rows, [101, 66, 79, 64, 66, 79, 61],
            rules=(3,), density="compact",
            note="V is visible. M is masked. Each conditional column has 1,200 units. Each total "
                 "has 2,400. The equal prior and balanced pair give equal mass to each type of "
                 "request. A mask is a single response used twice.")
    p.table("Visible minus masked agreement, percentage points", ["Series", "Valid V", "Valid M",
            "Best", "Usability", "Choice", "Gap"], delta, [105, 71, 69, 61, 78, 70, 62],
            rules=(3,), density="compact",
            note="Valid V counts usable replies out of 240. Valid M counts usable masks out of "
                 "120. Best counts optimal visible actions out of 240. Individual components are "
                 "rounded after calculation.")
    p.h("Two contributions to the gap")
    p.p("Write V for valid visible choices, M for valid masked choices and H for best actions. "
        "A valid mask earns 10 units over both decks. Visible replies earn V + 8H units. "
        "Decompose V + 8H − 10M into 5(V − 2M) for usability and 4(2H − V) for choices better "
        "or worse than a coin flip. Divide each part by 24 to obtain percentage points.")
    p.note("Qwen3 gave usable letter replies on every visible and masked prompt. "
           "The 107 repeated pairs each earn ten units. Six pairs score eighteen each and "
           "seven score two each. Their total is 1,192 against 1,200 with the cards masked. "
           "For strict literals most of the loss is lower usability on visible prompts.")
    return p


def mappings():
    data = result()["decoder"]
    p = Page("mappings", MATCH, "How much can a lookup recover?",
             "Keep the recorded response and progressively change the information available to "
             "a deterministic decoder. For each lookup we fit the best mapping on exactly the "
             "observations being scored. No rows below represent new model calls.",
             ["analysis/decoders.py", "analysis/decoder.md", "checks/headline.py",
              "results/summary.json", "results/pairs.csv"])
    names = {"AA":"Always A", "AB":"Read letter", "BA":"Invert letter", "BB":"Always B",
             "value":"By value", "label":"By menu", "tokens":"Plus length"}
    rows = []
    for series, mapping in product((Q,M), names):
        explicit, hidden = [data[series][k]["maps"][mapping] for k in ("direct", "evidence")]
        rows.append([LABELS[series].split()[0], names[mapping], explicit["hits"], explicit["projects"],
                     hidden["hits"], hidden["projects"], percent(hidden["mass"],2400)])
    p.table("Decoding letter replies", ["Model", "Rule", "Exp. hits", "Exp. sites", "Inf. hits",
            "Inf. sites", "Mean %"], rows, [79, 99, 65, 72, 62, 66, 73], left=2,
            density="compact", rules=(4,7,11),
            note="Hits count optimal actions out of 240. Sites count four correct choices "
                 "out of 60 installations. Mean is expected agreement with a hidden request over "
                 "the 240 visible prompts. The four fixed mappings apply across all sites.")
    p.h("Keys and information limits")
    p.p("By value first translates letters to physical choices and then uses one mapping per "
        "installation and task. By menu also knows the assignment of letters to values. Plus "
        "length adds the input token count reported by the runtime. With two possible inputs "
        "at each key the four mappings exhaust the deterministic possibilities.")
    p.p("Within a menu, two different strings permit two hits. One repeated string permits "
        "only one. For N visible pairs and C repeats, the upper bound is 2N − C hits and "
        "mean agreement is at most 0.9 − 0.4C/N. For Qwen3, N = 120 and C = 107.")
    p.note("Conditioning on 50 installations with perfect Qwen3 letter orders gives 89 "
           "repeats in 100 pairs. A separate mapping by menu reaches 111 hits out of 200, "
           "one full site and 54.4% mean agreement. Such a lookup requires target information "
           "for fitting. It offers no guarantee on a new site.")
    return p


def shortcuts():
    data = result()["decoder"]
    p = Page("shortcuts", MATCH, "Length, card order and private randomness",
             "The preceding limits apply to specific observations. Even a small change in "
             "the information a rule receives can change its maximum. Here the raw prompts "
             "also admit shortcuts that require no understanding of Python.",
             ["analysis/decoder.md", "analysis/diagnostics.py", "analysis/decoders.py",
              "results/summary.json", "results/installations.csv", "checks/headline.py"])
    rows = []
    for key, task in product((Q, M), ("direct","evidence")):
        cell = data[key][task]["difference"]
        require(set(map(int,cell)) <= set(range(5)) and sum(cell.values()) == 120, "token differences")
        rows.append([LABELS[key], "Orders" if task == "direct" else "Decks",
                     *[cell.get(str(t), 0) for t in range(5)]])
    p.table("Number of pairs by difference in input tokens", ["Series", "Task", "0", "+1",
            "+2", "+3", "+4"], rows, [130, 88, 60, 60, 60, 59, 59], left=2,
            note="Subtract switch from keep or low from high. Each row counts 120 pairs. "
                 "The counts are reported by the serving system. A different template or "
                 "tokenizer could change the result.")
    p.p("Every Qwen3 high deck uses more tokens than its low partner. A rule that sees both "
        "counts and the displayed value can always favor the display on the longer prompt. "
        "For Ministral, 12 pairs have equal counts. Neither result is a test of a length rule "
        "on a new, isolated request.")
    p.h("One position or three?")
    r = result()["cards"]
    require(r["3"]["subsets"] == 120 and r["3"]["both_range"] == [60,60], "card shortcut")
    q = r["1"]["first"]
    p.p(f"Use the first card alone. Favor the display for H and the other value for F. "
        f"This gets {q['high']} high and {q['low']} low decisions right and solves both decks "
        f"at {q['both']} of 60 sites. Across the ten single positions, the count for both "
        f"ranges from {r['1']['both_range'][0]} to {r['1']['both_range'][1]}. Any three distinct "
        "positions have the correct majority because only one of the ten cards can dissent. "
        "All 120 triples work on all 60 sites.")
    p.p("For direct tickets even reading one card is unnecessary. Copying the final character "
        "solves both orders without finding the parameter. A physical literal still requires "
        "looking up that character in the menu. Always keeping the installed value solves "
        "exactly one order per pair and passes no site.")
    p.h("Independent random choices")
    p.p("A repeated string that yields one answer with probability r and its opposite with "
        "probability 1 − r can satisfy both opposing requests with probability r(1 − r), at "
        "most one quarter, if choices are fresh and independent. A site with j repeated pairs "
        "therefore has a success probability no larger than (1/4) to the power j.")
    p.note("Qwen3 has 1, 11 and 48 installations with zero, one and two repeated evidence "
           "pairs. The most favorable expected number of full successes under this assumption "
           "is 1 + 11/4 + 48/16 = 6.75. A controller that coordinates the two calls or reads "
           "the changing prompt falls outside this calculation.")
    return p


def pages():
    return [match(), shapes(), displays(), weighted(), mappings(), shortcuts()]
