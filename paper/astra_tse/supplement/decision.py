"""Screening diagnostics, fixed-prior counterfactuals and the limits of the lookup."""
from fractions import Fraction
from itertools import product

from .model import Q, L, M, ML, SERIES, LABELS, Page, require, result, percent, f

SECTION = "Decision analysis"
AGREE = ["analysis/agreement.md", "results/agreement.csv", "results/agreement.json",
         "analysis/agreement.py", "checks/agreement.py"]
COSTS = ["analysis/stakes.md", "analysis/stakes.py", "results/stakes.json", "checks/stakes.py"]
TASKS = {"direct":"Order", "evidence":"Deck"}
RULES = {"labels":"Labels", "opposite":"Opposites", "joint":"All four"}


def label_screen():
    d = result("agreement")
    p = Page("screen", SECTION, "If the tool requires agreement across labels",
             "Compare two presentations of one decision. Translate letters into physical "
             "values first. Accept only identical usable values. The comparison sees the two "
             "menus and replies. It needs neither the correct answer nor a caller test.", AGREE)
    rows = []
    for k, task in product(SERIES, TASKS):
        r = d[k][task]["labels"]
        n = r["groups"]
        require(r["covered"]+r["unusable"]+r["conflict"] == n and
                r["covered"] == r["right"]+r["reversed"], k)
        rows.append([LABELS[k], TASKS[task], n, r["covered"], r["right"], r["reversed"],
                     r["conflict"], r["unusable"], percent(r["precision"], digits=1)])
    p.table("Count of decisions after comparing two replies", ["Series", "Task", "N", "Take",
            "Best", "Wrong", "Split", "Out", "Best %"], rows, [99, 54, 41, 48, 50, 54, 48, 47, 62],
            left=2, density="compact", rules=(6,12),
            note="Take counts accepted comparisons, including those that call for switching. "
                 "Best and wrong split this count. Split means two different usable choices. "
                 "Out means an unusable reply. Best % conditions on acceptance. A dash means "
                 "the accepted set is empty. Coder covers only the observed prefix.")
    p.h("Accepted choices can agree for the wrong reason")
    p.p("On the visible decks, all 67 accepted Qwen3 letter choices follow the display. The "
        "33 high choices are all optimal. The 34 low choices are all wrong. The 53 disagreements "
        "discard one optimal reply apiece. The conditional fraction optimal is 33/67 and the "
        "expected fraction of requests met is (33 × 0.9 + 34 × 0.1)/67.")
    p.note("On the masked prompts, 37 of 60 Qwen3 letter pairs agree and 23 split. The "
           "Ministral letter pairs all split. Both values have equal expected agreement on a "
           "mask, so we do not score one as more accurate.")
    return p


def contrast():
    d = result("agreement")
    p = Page("contrast", SECTION, "If the tool also checks the opposite request",
             "An opposite pair passes when the values differ. A full site passes the check "
             "when both opposing pairs differ and both exchanges of labels preserve the chosen "
             "values. These checks require corresponding prompts on both sides.", AGREE)
    rows = []
    for k, t in product(SERIES, TASKS):
        pair, site = (d[k][t][r] for r in ("opposite", "joint"))
        rows.append([LABELS[k], TASKS[t], pair["groups"], pair["covered"], pair["right"],
                     pair["reversed"], site["groups"], site["covered"], site["right"]])
    p.table("Counts for two comparison units", ["Series", "Task", "Pairs", "Pass", "Best", "Rev.",
            "Sites", "Pass", "Best"], rows, [111, 56, 53, 48, 48, 48, 51, 48, 53], left=2,
            rules=(6,12), density="compact",
            note="Pair columns count opposing presentations under one assignment. Pass requires "
                 "the expected relation. Best requires the right orientation among those passing. "
                 "Rev. counts reversed pairs. The final three columns apply to all four responses "
                 "at the same installation. The checks reject any group with an unusable response.")
    p.h("Why two kinds of agreement give dependent results")
    p.p("Consider N comparisons with two usable responses, K retained and J entirely correct. "
        "Each discarded comparison has exactly one optimal choice. Thus the total number of "
        "optimal replies is S = 2J + N − K. For K positive, J/K − 1/2 equals N/K times "
        "the deviation S/(2N) − 1/2.")
    p.note("With Qwen3 letters, both the exchange and the opposite-pair check have S − N = −1 "
           "on visible decks. They must each accept one more wrong group than right group. The "
           "identity assumes two usable choices. It need not hold for a site of four or a third "
           "alternative. The full check could accept a fully reversed site.")
    return p


def fee():
    d = result("agreement")
    p = Page("fees", SECTION, "Would it help to ask on a disagreement?",
             "Suppose a client resolves any question perfectly for a fee c. Charge a wrong or "
             "unusable decision one unit. Ignore latency and generation cost. The archived "
             "models had no way to ask. The policies below are analytic comparisons.", AGREE)
    p.h("Compare three policies under equal weighting")
    p.p("Let a be the fraction of decisions accepted by a check. Let r and s be the expected "
        "loss on the accepted and rejected decisions respectively. A correct explicit action "
        "costs zero. Optimal and opposite actions on visible decks cost 0.1 and 0.9 on average.")
    p.table("Expected loss", ["Policy", "Loss"], [
        ["Act on every answer", "a × r + (1 − a) × s"],
        ["Ask on rejection only", "a × r + (1 − a) × c"],
        ["Ask on every request", "c"]], [245, 271], left=2, density="compact")
    rows = []
    for k in (Q, L):
        for t, rule in product(TASKS, RULES):
            v = d[k][t][rule]
            interval = v["strict_cost_interval"]
            loss = lambda x: f(x,3) if x is not None else "—"
            rows.append([LABELS[k], TASKS[t], RULES[rule], v["accepted"], loss(v["loss_on_kept"]),
                         loss(v["loss_on_rejected"]), "("+", ".join(loss(x) for x in interval)+")"
                         if interval else "None"])
    p.table("Qwen3, 240 original decisions for each row", ["Series", "Task", "Check", "Retained",
            "r", "s", "Fees"], rows, [91, 53, 75, 64, 52, 55, 126], left=3, rules=(3,6,9),
            density="compact",
            note="Retained counts original replies, two or four per accepted comparison. The "
                 "fees column gives the open interval for strict improvement over both reference "
                 "policies. Endpoints are rounded to three decimals. The JSON gives exact values.")
    p.p("If 0 < a < 1, asking on rejection beats acting on every response exactly when c < s. "
        "It beats asking always when r < c. Both inequalities hold only for r < c < s. If a "
        "is zero or one the proposed policy coincides with one of the alternatives.")
    p.note("On visible Qwen3 letter replies there is no such fee for any of these three "
           "checks. This finding compares two reference policies only. Reading the deck or "
           "ticket directly can be a better option.")
    return p


def priors():
    d = result("stakes")["series"][Q]
    p = Page("priors", SECTION, "What changes with a different prior?",
             "We hold the Qwen3 letter replies fixed at the values recorded under equal priors. "
             "The table changes the weight given to keep and switch requests. The models did "
             "not receive any of these alternative priors.", COSTS)
    p.h("Conditional signal law")
    p.p("Let p be the chance of a keep request in a fixed context. Let X denote the action "
        "favored by the visible deck under equal priors. Set q = 0.9. Under the initial equal "
        "mixture of decks the fixed display has probability one half given either request. "
        "Conditioning on that display leaves the prior unchanged.")
    p.table("Joint mass after fixing the display", ["Signal", "Keep requested", "Switch requested"],
            [["X favors keep", "pq", "(1 − p)(1 − q)"],
             ["X favors switch", "p(1 − q)", "(1 − p)q"]], [153, 169, 194], left=3, density="compact",
            note="Each signal row has its own probability. At p = 0.8 their masses are 0.74 and "
                 "0.26. Keeping both rows equally weighted while varying the prior would change "
                 "the assumed signal mechanism.")
    rows = []
    for k in sorted(d["prior"], key=Fraction):
        r = d["prior"][k]
        rows.append([k, *[percent(r[h]) for h in ("observed", "masked", "gap", "no_signal_upper",
                                                 "reply_upper", "full_upper")]])
    p.table("Expected agreement, unit error losses and no clarification", ["Keep prior", "Visible",
            "Masked", "Gap", "Constant", "Lookup", "Deck"], rows,
            [83, 77, 76, 60, 75, 73, 72], rules=(4,), density="compact",
            note="Visible and masked use the saved actions. Gap is visible minus masked in points. "
                 "The last three columns give the best percentage with no signal, the reply as a "
                 "lookup key, or the full signal. All columns refer to the same 120 contexts.")
    p.note("Subtracting the masked result within each request class gives −19/1,200 on keep "
           "and 11/1,200 on switch. Thus the gap as a fraction is (11 − 30p)/1,200 and crosses "
           "zero at 11/30. This is a change in weighting, with the original messages fixed.")
    return p


def risks():
    d = result("stakes")
    q = d["series"][Q]
    p = Page("risks", SECTION, "When the best decision changes",
             "Suppose a missed switch costs one unit, an unwanted switch costs h and a perfect "
             "clarification costs c. Let p be the keep prior. Keep ties between actions. The "
             "same loss table applies at all sites in each illustration.", COSTS)
    p.h("Decision rule")
    p.p("If the two masses in a signal row are a for keep and b for switch, the contribution "
        "to loss is b for retaining the default, ah for switching and (a + b)c for asking. "
        "Take the lowest available loss in each row and add across rows. A zero-mass row "
        "contributes zero. To ignore the signal, first add the masses across rows.")
    rows, risks = [], []
    keys = ("symmetric", "frequent_keep", "boundary", "protect_base", "cheap_ask",
            "intermediate_ask", "costly_ask", "selective_ask")
    def shorthand(names):
        return "/".join(s[0].upper() for s in names)
    for idx, name in enumerate(keys,1):
        pi, harm, miss, ask = d["scenarios"][name]
        require(miss == "1", "unit loss")
        r = q["illustrations"][name]
        rows.append([idx, pi, harm, ask or "—", shorthand(r["without"]),
                     *map(shorthand, r["with_signal"])])
        risks.append([idx, *[f(r[k],4) for k in ("no_signal", "reply", "full", "difference")],
                      r["efficiency"] or "—"])
    p.table("Best actions with the common 90% signal", ["Case", "p", "h", "c", "No signal",
            "X favors keep", "X favors switch"], rows, [47, 43, 41, 55, 91, 112, 127],
            density="compact", rules=(4,),
            note="K means keep, S switch and A ask. K/S marks a tie. A dash for c removes "
                 "clarification from the available actions.")
    p.table("Minimum expected loss in the eight cases", ["Case", "No signal", "Reply", "Signal",
            "Saving", "Fraction"], risks, [49, 93, 85, 82, 102, 105], density="compact", rules=(4,),
            note="Reply is an optimally fitted lookup on Qwen3 letters. Saving is the drop from "
                 "no signal to reply. Fraction divides this saving by the drop with the signal. "
                 "A dash denotes a zero denominator.")
    p.note("In case 8, the posterior keep probabilities are 36/37 and 4/13. The first row "
           "supports keeping. The second warrants asking at a fee of 0.15. The release "
           "experiment did not collect a single clarification response.")
    return p


def value_of_replies():
    series = result("stakes")["series"]
    p = Page("values", SECTION, "Which fraction of the possible gain remains?",
             "Suppose there are N pairs of visible prompts and C pairs produce identical "
             "strings. Within each pair the tool knows the shared context. It sees one reply "
             "but has no other information distinguishing the two decks.", COSTS)
    p.h("The common-loss argument")
    p.p("Call the best expected loss without a signal R0, and the best with the full signal "
        "Rd. If the two strings differ a lookup fitted to this pair can identify the signal "
        "and attain Rd. If the strings coincide a decision must cover both cases, giving R0. "
        "Randomizing averages the losses of possible actions and cannot lower their minimum.")
    p.p("When the prior, conditional signal law, available actions and costs agree across "
        "contexts, the minimum average loss from the replies is [C × R0 + (N − C) × Rd]/N. "
        "If R0 exceeds Rd, the fraction of the available reduction in loss is (N − C)/N.")
    rows = []
    for k in (Q, L, M, ML):
        rec = series[k]
        rows.append([LABELS[k], rec["n"], rec["equal"], rec["separable"], percent(rec["gains"])])
    p.table("Recovery of a common positive reduction in loss", ["Series", "Pairs", "Repeats",
            "Distinct", "Fraction %"], rows, [142, 72, 92, 92, 118], density="compact",
            note="Distinct strings can include invalid proposals. A high lookup value does not "
                 "require a high score under the actual reader. The rule learns the mapping on "
                 "the very responses it scores.")
    weights = sorted(series[Q]["site_weights"].items(),key=lambda pair:int(pair[0]))
    p.table("Qwen3 letters under bounded site weights", ["Maximum weight", "Lowest %", "Highest %"],
            [[cap, percent(low), percent(high)] for cap,(low,high) in weights],
            [206, 155, 155], density="compact",
            note="Each site has weight between one and the first column. Both labelings of a site "
                 "get the same weight. The full signal has common positive value.")
    p.note("In general each pair contributes weight times the potential saving at that pair. "
           "The recoverable fraction sums these contributions on distinct replies and divides "
           "by the sum over all pairs. Concentrating all value on repeats or all on distinct "
           "pairs can produce zero or one. The fraction is neither accuracy nor a measure of "
           "information in bits.")
    return p


def pages():
    return [label_screen(), contrast(), fee(), priors(), risks(), value_of_replies()]
