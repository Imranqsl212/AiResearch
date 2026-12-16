"""Composition, paired descriptive comparisons and exact and simulated resampling records."""
from fractions import Fraction
from itertools import product

from .model import Q, M, L, REC, COMPLETE, LABELS, Page, f, interval, percent, read, require, result

SECTION = "Statistical sensitivity"
MENUS = ["analysis/menus.md", "analysis/menus.py", "results/menus.json",
         "results/menus.csv", "checks/menus.py"]
RANGES = ["analysis/paired.md", "analysis/finite.py", "results/finite.json", "checks/finite.py"]
SIM = ["analysis/sampling.py", "results/resampling.json", "checks/bootstrap.py",
       "review/resampling.json"]
SCHEMES = {"project":"Package", "namespace":"Cluster", "equal_namespace":"Equal"}
OPPORTUNITIES = {"prompt":"Order", "pair":"Pair", "installation":"Site"}


def types():
    d = result("menus")
    p = Page("types", SECTION, "When one option is None",
             "The overall comparison on explicit orders depends on which packages enter it. "
             "We examined the type pairs after seeing the result for the subset without "
             "None. These splits do not isolate the effect of a type.", MENUS)
    rows = []
    for keys, entry in d["types"].items():
        row = [keys.replace("+", " and "), entry["sites"]]
        for key in (Q,L,REC):
            row.extend([entry["direct"][key]["passed"],entry["direct"][key]["hits"]])
        rows.append(row)
    p.table("Qwen3 explicit orders by unordered pair of literal types",
            ["Values", "N", "A/B", "Hits", "Lit.", "Hits", "Rec.", "Hits"], rows,
            [128, 50, 52, 56, 52, 56, 56, 56], density="normal",
            note="Each series column counts installations passing all four orders out of N. The "
                 "following column counts individual successes out of 4N. Lit. is strict and "
                 "rec. is the secondary reading of the same responses. None is its own category.")
    hist = []
    for tag, key in product(("with_none", "without_none"), (Q,L,REC)):
        sample = d["strata"][tag]
        v = sample["direct"][key]
        hist.append(["Yes" if tag=="with_none" else "No", LABELS[key], sample["sites"],
                     *v["errors_per_site"], v["hits"]])
    p.table("How individual failures accumulate", ["None", "Series", "N", "0", "1", "2", "3", "4",
            "Hits"], hist, [63, 118, 45, 45, 44, 44, 44, 44, 69], left=2, density="compact", rules=(3,),
            note="Columns 0 through 4 count installations with that many unsuccessful orders. "
                 "A wrong proposal or a rejection both count as a failure. Zero failures is a "
                 "complete success. Hits again count correct orders out of 4N.")
    p.note("Of the 24 sites without None, eight pass both primary interfaces, seven only "
           "letters and eight only literals. One passes neither. With literals, four sites lose "
           "all four decisions. With letters, no site loses more than two. This is how 86 "
           "individual successes can yield fewer passing installations than 75.")
    return p


def targets():
    d = result("menus")
    p = Page("type-targets", SECTION, "Requesting the same value under both labels",
             "At every installation with None on the menu, one order requests None and one "
             "requests its partner. Presenting each of these under both assignments gives "
             "72 orders per target category. The two presentations share the same installation.", MENUS)
    rows = []
    for key, target in product((Q,L,REC), ("null","partner")):
        v = d["strata"]["with_none"]["direct"][key]["targets"][target]
        rows.append([LABELS[key], "None" if target=="null" else "Other", v["correct_A"],
                     v["correct_B"], v["histogram"].get("HH",0), v["correct"], v["wrong"], v["out"]])
    p.table("Qwen3 at the 36 menus offering None", ["Series", "Target", "A", "B", "Both",
            "Hits", "Wrong", "Out"], rows, [117, 75, 42, 42, 62, 58, 66, 54], left=2,
            density="normal", rules=(2,4),
            note="A and B count hits out of 36 orders naming the same physical target. Both "
                 "counts sites with a hit under each assignment. The last three columns partition "
                 "all 72 responses. Out indicates an unusable reply.")
    p.p("Under strict reading, 14 orders for None succeed under both assignments. Another "
        "16 succeed only when None is B and none succeed only when it is A. The remaining six "
        "fail twice. Of the 16 successes unique to B, 12 have a valid wrong counterpart and "
        "four have an unusable counterpart. Name, position and final ticket all change.")
    gaps = []
    for k,tag in product((L,REC), ("with_none","without_none")):
        v = d["contrasts"][k]["direct"][tag]
        gaps.append([LABELS[k], "Yes" if tag=="with_none" else "No", v["namespaces"],
                     percent(v["decision"]["gap"]), percent(v["site"]["gap"]),
                     "["+", ".join(percent(x) for x in v["site"]["deletion"])+"]"])
    p.table("Qwen3 letters minus the stated literal reading, percentage points",
            ["Literal rule", "None", "Groups", "Orders", "Sites", "Delete one group"], gaps,
            [108, 56, 74, 72, 65, 141], left=2, density="normal", rules=(2,),
            note="Groups count distinct namespaces represented within each subset. The final "
                 "column ranges over exclusions of one represented namespace, with equal package "
                 "weights among the remaining sites.")
    p.note("If w is the weight on menus with None, the strict difference in full success "
           "proportions is (49w − 3)/72, with zero at 3/49. For the secondary rule it is "
           "(17w − 3)/24. Both retain the observed conditional rates. They are sensitivity "
           "calculations on these sites, with unknown relevance to a future mix.")
    return p


def subsets():
    d = result("subsets")
    p = Page("subsets", SECTION, "How much do panel restrictions matter?",
             "Each row starts from the same 60 installations. Rows overlap. The restrictions "
             "describe this convenience frame and do not create independent replications.",
             ["results/subsets.json", "analysis/diagnostics.py", "results/installations.csv",
              "../astra_next/release_expansion/context.json",
              "../astra_next/release_expansion/owner_groups.json"])
    keys = {"all":"All", "no_overlap":"No earlier name", "same_layout":"Same layout",
            "singletons":"Single package", "combined":"All three", "without_none":"Without None",
            "matched_tree":"Same syntax", "reads_both":"Read in both", "old_base":"Older base",
            "new_base":"Newer base", "display_base":"Shows base", "display_other":"Shows other",
            "first_half":"First 30", "second_half":"Last 30"}
    require(d.keys() == keys.keys(), "subset definitions")
    rows = []
    for k,title in keys.items():
        v = d[k]["series"]
        a = v[Q]
        require(a["evidence"] == v[L]["evidence"] == 0 and len(d[k]["ids"]) == a["n"], k)
        rows.append([title, a["n"], a["direct"], v[L]["direct"], a["correct"], a["reversed"],
                     a["exact"], a["hits"], f(a["expected"],1)])
    p.table("Qwen3, strict readings", ["Subset", "N", "A/B", "Lit.", "Best", "Rev.", "Repeat",
            "Hits", "Mean %"], rows, [119, 37, 42, 40, 45, 43, 58, 46, 76], density="compact",
            rules=(1,5,8,10,12),
            note="A/B and Lit. count full explicit successes out of N. No full evidence sites "
                 "pass. Remaining columns describe letter replies on decks. Best, reversed and "
                 "identical partition 2N pairs. Hits count optimal choices out of 4N. Mean is "
                 "expected agreement with the hidden request.")
    p.h("Membership rules")
    p.p("No earlier name removes Click, Jinja2, Pydantic and Rich. Same layout requires the "
        "same parameter names, kinds, order and optionality. Single package removes every "
        "member of a repeated namespace. All three is their intersection.")
    p.p("Same syntax compares the two function trees after masking the selected default and "
        "removing outer annotations and docstrings. Read in both requires a syntactic "
        "read of the parameter in each release. The final three pairs of rows partition the "
        "sample by installation, display relative to it, and order of collection.")
    p.note("The seven sites with matching trees give four complete explicit successes under "
           "each interface. Matching the tree leaves imports and runtime dependencies open.")
    return p


def exact_law():
    logs = read("review/resampling.json")
    require(logs["estimates"] == 360 and logs["values"] == 1800 and logs["disagreements"] == 0,
            "independent draws")
    p = Page("law", SECTION, "What changes in a resample?",
             "One installation contributes the entire set of prompts for that package, including "
             "both labelings, both tasks, the shared masks and all interfaces. Each resample draws "
             "whole groups with replacement. A difference uses the same draws on both sides.",
             [*RANGES, "analysis/sampling.py", "review/resampling.json"])
    p.table("Resampling schemes", ["Short name", "Draws", "One draw", "How the mean is formed"], [
        ["Package", 60, "One package", "Give each drawn package the same weight."],
        ["Cluster", 54, "One namespace", "Include every member at unit weight. The number of "
          "packages varies."],
        ["Equal", 54, "One namespace", "Average within each namespace. Then give each draw "
          "the same weight."]], [84, 56, 127, 249], left=4,
          note="There are 51 singletons, two groups of size two and one of size five. "
               "Namespace groups are derived from source URLs. They cannot establish that "
               "developers, forks or training data are independent.")
    p.h("Full finite distribution")
    p.p("For a group g let x(g) and y(g) be a numerator and its positive denominator. For an "
        "equal-weight namespace mean, multiply both by ten divided by group size. Each "
        "term is now an integer. Start with one way to reach (0, 0). At each step add the "
        "current count at (u, v) to (u + x(g), v + y(g)) in a new count table for every g.")
    p.p("After G draws over G groups, the counts sum to G raised to G. Combine equal rational "
        "ratios. For each endpoint take the smallest ratio whose cumulative mass reaches "
        "1/40 or 39/40 respectively. We use the same inverse distribution convention on "
        "10,000 simulated draws with seed 20261215. Neither calculation interpolates.")
    p.h("Independent arithmetic checks")
    p.p("A second implementation conditions on the multiplicities of the three repeated "
        "namespaces. Binomial counts allocate their positions. Histograms of singleton sums "
        "supply the remaining mass. It checks the probabilities just before and at each cutoff "
        "and the number of possible ratios. Small cases are also enumerated directly.")
    p.note("The simulated check separately reproduced 360 estimates, 720 interval endpoints "
           "and 720 deletion extremes from the prompts. All agree at saved precision. These "
           "ranges describe empirical reweighting. They exclude variation in serving hardware, "
           "generation, prompts, future packages and model choice.")
    return p


def short_interval(values):
    return "["+", ".join(percent(v) for v in values)+"]"


def contrasts():
    d = result("finite")
    p = Page("contrasts", SECTION, "Exact gaps between orders and inferences",
             "Within each installation subtract the fraction of optimal inferences from the "
             "fraction of correct explicit orders. These are differences in best actions, in "
             "percentage points. The two tasks have different maximum expected agreement.", RANGES)
    rows = []
    for k, unit in product(COMPLETE,OPPORTUNITIES):
        cells = [d[k+"_"+unit][scheme]["fractions"] for scheme in SCHEMES]
        a,b,c = cells
        require(a[0] == b[0], "equal central score")
        rows.append([LABELS[k], OPPORTUNITIES[unit], percent(a[0]), short_interval(a[1:]),
                     short_interval(b[1:]), percent(c[0]), short_interval(c[1:])])
    p.table("Central 95% ranges under the full resampling distribution",
            ["Series", "Unit", "Gap", "Package", "Cluster", "Mean", "Equal"], rows,
            [89, 49, 48, 94, 94, 48, 94], left=2, rules=(3,6,9,12,15), density="compact",
            note="Gap gives the original package-weighted difference for the Package and Cluster "
                 "columns. Mean gives the difference with equal weight per namespace. The Equal "
                 "column uses that weighting. Constant ranges reflect identical scores throughout.")
    p.h("What is required for a hit?")
    p.p("At the order level compare four single decisions per task. At the pair level compare "
        "two sets of opposing prompts per task, requiring two correct decisions under a common "
        "assignment. At the site level require both pairs. The denominators are 240, 120 and "
        "60 respectively. A rejection earns zero on the decision and prevents success of its "
        "pair and site.")
    p.note("For Ministral with A/B, half the decisions are right in each task. Strict literals "
           "give no hits on either task. Their zero gaps have different meanings. Recovered "
           "Ministral has one more full success on inferences than orders despite the positive "
           "single-decision gap.")
    return p


def cutoffs():
    d = result("finite")
    p = Page("cutoffs", SECTION, "Exact limits and a discrete cutoff",
             "The same empirical resampling law also covers interface differences, repeated "
             "strings and the change in expected agreement when the cards become visible.",
             [*RANGES, "results/resampling.json", "checks/bootstrap.py"])
    keys = {"letter_vs_strict":"A/B minus strict", "letter_vs_recovered":"A/B minus rec.",
            Q+"_identical":"Repeated text", Q+"_gain":"Visible gain"}
    rows = []
    for key, scheme in product(keys, SCHEMES):
        r = d[key][scheme]
        a,b,c = r["fractions"]
        rows.append([keys[key], SCHEMES[scheme], percent(a), percent(b), percent(c), f'{r["support"]:,}'])
    p.table("Additional Qwen3 comparisons", ["Statistic", "Scheme", "Estimate", "2.5%", "97.5%",
            "Values"], rows, [126, 86, 77, 71, 79, 77], left=2, density="normal", rules=(3,6,9),
            note="The first two compare full explicit success in points. Repeated text is the "
                 "percentage of visible pairs with identical letter responses. Visible gain is "
                 "letter agreement minus masked agreement in points. Values counts distinct "
                 "possible scores.")
    e = d[Q+"_gain"]["project"]
    simulation = result("resampling")["structured_t"]["gain"]["project"]
    a,b = [Fraction(int(v),int(e["ordered_draws"])) for v in e["bracket_counts"][0]]
    require(a < Fraction(1,40) < b, "lower cutoff")
    p.h("Why the two computations can disagree")
    p.p(f"Under package resampling the visible gain has {percent(a,digits=4)}% of its probability "
        f"strictly below {percent(e['fractions'][1])} points and {percent(b,digits=4)}% at or below "
        "that score. The latter is barely above 2.5%. A small change in probability can move "
        "the sample endpoint by one entire step.")
    p.p("For the same statistic, the 10,000 simulated draws put the central 95% range at "
        f"{interval(simulation['percentiles'])} points. The full distribution gives "
        f"{short_interval(e['fractions'][1:])}. The point estimate is unchanged.")
    p.note("Both intervals span zero. This does not establish equivalence of the two conditions. "
           "No equivalence margin was fixed. The full enumeration removes the effect of Monte "
           "Carlo variation for this law and leaves the selection of the panel untouched.")
    return p


def simulation():
    p = Page("simulation", SECTION, "Simulated ranges and single deletions",
             "For each statistic the same package or cluster draws carry every reply of a site. "
             "A separate check deletes one package or one namespace at a time. It recomputes "
             "the denominator after each deletion.", SIM)
    d = result("resampling")["structured_t"]
    labels = {"keep":"Keep", "switch":"Switch", "direct_hits":"Orders", "direct_pairs":"Order pairs",
              "all_four":"All orders", "evidence_hits":"Inferences", "evidence_pairs":"Deck pairs",
              "reversal":"All decks", "evidence_equal":"Repeats", "accuracy":"Agreement",
              "best":"Lookup", "gain":"Visible gain", "preserve_change":"Keep gain",
              "switch_change":"Switch gain"}
    rows = []
    for key,name in labels.items():
        a,b = d[key]["project"], d[key]["namespace"]
        require(a["estimate"] == b["estimate"], "weighted means")
        rows.append([name, f(a["estimate"]), interval(a["percentiles"]),
                     interval(b["percentiles"]), interval(a["leave_one_out"]),
                     interval(b["leave_one_out"])])
    p.table("Qwen3 letter responses", ["Measure", "Rate", "Package", "Cluster", "Drop one",
            "Drop group"], rows, [92, 48, 94, 94, 94, 94], density="normal", rules=(5,9,11),
            note="Package and Cluster are central 95% ranges over 10,000 draws. Drop one and "
                 "Drop group give the extreme deletion scores. The three gains are signed "
                 "differences in points. Other entries are percentages.")
    p.p("Keep and switch each cover 120 orders. Orders and inferences count hits in 240 "
        "decisions per task. Pair and repeat measures use 120 opposing pairs. All orders and "
        "all decks require four hits on an installation. Agreement weights each visible deck by "
        "its conditional request probabilities. Lookup fits a function of one reply for each "
        "installation and labeling.")
    p.note("Each gain compares visible with masked agreement. Keep gain and switch gain "
           "condition on the type of request. The two conditional gains have opposite signs. "
           "Their deletion ranges preserve those signs. Both simulated package ranges for "
           "the conditional gains span zero. The deletion check is local to this sample.")
    return p


def pages():
    return [types(), targets(), subsets(), exact_law(), contrasts(), cutoffs(), simulation()]
