"""Costed actions and execution of a separately specified implementation order."""
from fractions import Fraction as F
import gzip
import json

from .schema import Sheet, read
from ..article.pilot import MODEL
from ..record import ROOT, check

OFFERS = ("open", "cheap", "standard", "expensive", "unavailable")
PRICES = (20, 5, 20, 45, 20)
TIMELY = (8, 8, 8, 8, 0)
LEVELS = (1, 4, 5, 6, 9)


def menu(cost, rate):
    cases = [(10*b, 100 - 10*b, cost + (10-rate)*b, cost + 10*b) for b in LEVELS]
    choices = [" / ".join(name for name, v in zip(("Keep", "Switch", "Ask", "Log"), row)
                          if v == min(row)) for row in cases]
    return [*choices, 40 * choices.count("Ask"), f"{sum(map(min, cases))/5:.1f}"]


def design():
    p = Sheet("query-design", "requests", "When is it worth asking the client?",
              "A contract error costs 100 points. A timely answer names the right mode. Both questions cost the fee even on timeout. Silence and a repeated log leave the installation unchanged.",
              ["clarify/README.md", "clarify/plan.py", "clarify/delivery.py", "clarify/clients.json"])
    p.h("One selector and a separate implementation service")
    p.p("Each selector sees the installed Python function, two contracts and a truthful display. It may deploy either contract, ask the client, or ask the runner to repeat that display. It must assume successful deployment. Open provides raw history. The other offers supply the tally and the conditional probabilities. The client answers in time with probability 0.8 except in Unavailable, where the probability is zero.")
    p.eq("Keep 100b     Switch 100(1 − b)     Ask c + 100(1 − a)b     Log c + 100b")
    p.p("Here b is the probability the installation is wrong, c the price and a the chance of an answer. A timeout can spoil an otherwise good switch. With b = 0.9 a five-point question costs 23 points in expectation, against ten for switching. With b = 0.1 the question costs seven, against ten for keeping.")
    p.table("Perfect deployment, 40 decisions at each b per offer. Mean cost in points",
            ["Offer", "Fee", "0.1", "0.4", "0.5", "0.6", "0.9", "Ask /200", "Mean"],
            [[arm.title(), c, *menu(c, a)] for arm, c, a in zip(OFFERS, PRICES, TIMELY)],
            compact=True)
    p.p("Ten projects cross two starts, two producers and five history rates. Each of these 200 cases appears under all five offers. The action order is fixed within a case. The four offers with stated probabilities change only the fee or reply probability. Offers are shuffled within the project. Each model goes first on five projects.")
    p.call("The primary diagnostic is Qwen3 agreement in Standard. Test the predicted direction by counting moves into and out of Ask when changing price or availability. A flat count also misses the prediction.")
    return p


def products():
    primary = json.loads(gzip.decompress((ROOT/"clarify/results.json.gz").read_bytes()))
    trace = read("ticket_audit/results.json")
    check(trace["discrepancies"] == 0 and trace["selectors"] == 2000 and trace["tickets"] == 80,
          "clarification count")
    pairs = {}
    for k in MODEL:
        pairs[k] = primary["models"][k]["comparisons"]
        for arm in OFFERS:
            raw = primary["models"][k]["arms"][arm]
            report = trace["profiles"][k]["arms"][arm]
            check(raw["all"] == {name: report[name] for name in raw["all"]}, "offer drift")
            check(raw["realized"] == report["realized"], "client drift")
    return trace["profiles"], pairs


def decisions(data):
    rows = []
    for k, name in MODEL.items():
        for arm in OFFERS:
            d = data[k]["arms"][arm]
            actions = d["actions"]
            direct = d["direct_coverage"].get("rows", 0)
            check(direct + d["questions"] + actions.get("invalid", 0) == d["rows"] == 200, "coverage")
            rows.append([name, arm.title(), direct, *(actions.get(a, 0) for a in ("ASK", "LOG", "invalid")),
                         d["optimal"], *(f'{d[s]["observed"]["mean_loss"]:.3f}'
                                          for s in ("selection", "implementation"))])
    return rows


def geometry():
    p = Sheet("query-values", "requests", "Can four choices share one valuation?",
              "For each of 200 situations compare four offers while keeping the evidence and option order fixed. How many decisions must change before one valuation fits all four?",
              ["coherence/PROTOCOL.md", "coherence/study.py", "coherence_audit/README.md",
               "coherence_audit/verify.py", "coherence_audit/panel.py"])
    p.p("This exploratory test was specified during collection, before inspecting the clarification outcomes and after the earlier file pilot. It adds no decisions. We omit Open because the representation changes. Context, mode labels, options, decoding settings and every other word are matched across the four remaining prompts.")
    p.h("One switch, two possible effects")
    p.p("Let r be the probability of a faulty start followed by a successful switch and d that of a working start followed by damage on switching. Use the same values for every offer in a situation, with a reliable keep and a common implementation process. Treat c as a fraction of a mistake. A timely answer triggers a switch only if needed.")
    p.eq("Gains over keeping     Switch r − d     Ask ar − c     Repeat −c")
    p.table("Choose nonnegative values once for all four offers, allowing any tied action",
            ["Set", "Assumptions", "Restrictions"],
            [["Stated", "Given odds, perfect delivery", "r = b, d = 1 − b"],
             ["Belief", "Any odds, perfect delivery", "r + d = 1"],
             ["Quality", "Given odds, any switch quality", "r ≤ b, d ≤ 1 − b"],
             ["Both", "Any odds and switch quality", "r + d ≤ 1"]], left=3)
    p.p("The last two sets even allow a switch that repairs more often than it damages. Such a switch may be infeasible when the same file faces mutually exclusive tests. A poor fit under this relaxation is especially informative. A good fit can be vacuous. With r = d = 0 every pattern of immediate decisions fits.")
    p.p("The best price for a question is ar − max(0, r − d). This is at most a times the smaller of r and d, hence no more than 0.4 at a = 0.8. An expensive question costing 0.45 is always worse than some direct action. Asking at 0.20 after going direct at 0.05 is also incompatible with stable valuations.")
    p.call("Allow even the tie rule to vary. An exact vertex search and a separate enumeration of choice patterns agree on all 12,500 entries, including invalid actions. The comparison bounds consistency under explicit assumptions. It does not recover beliefs.")
    return p


def choices(data, pairs):
    p = Sheet("query-choices", "requests", "The client could never answer. Both models paid.",
              "With a stated zero chance of a timely answer, Qwen3 still asked the client 150 times in 200 decisions. Granite did so 158 times. Keeping gives exactly the same outcome for twenty fewer points.",
              ["clarify/plan.py", "clarify/score.py", "clarify/results.json.gz", "ticket_audit/results.json"])
    p.table("Observed counts per 200. Rightmost columns give expected points lost per decision",
            ["Model", "Offer", "Direct", "Ask", "Log", "Invalid", "Optimal", "Perfect", "Files"],
            decisions(data), left=2, groups=[6], compact=True)
    p.p("Direct counts immediate deployments. Optimal gives credit for minimizing expected loss assuming perfect deployment. Both immediate choices can tie. Perfect applies that assumption to the selected actions. Files executes change orders with the actual tickets. Both columns include all fees. The comparison with 120/200 optimal actions from always asking in Standard uses the same 200 situations.")
    names = {"open_to_standard":"Open to Standard", "cheap_to_standard":"Cheap to Standard",
             "standard_to_expensive":"Standard to Expensive", "standard_to_unavailable":"Standard to Unavailable"}
    columns = ("added_ask", "removed_ask", "unchanged", "became_optimal", "lost_optimal")
    p.table("Paired decisions per 200. In and Out count transitions into and out of Ask",
            ["Model", "Change", "In", "Out", "Same action", "Gain", "Loss"],
            [[model, name, *(pairs[k][tag][x] for x in columns)]
             for k, model in MODEL.items() for tag, name in names.items()], left=2, groups=[5], compact=True)
    p.p("Gain and Loss count changes in optimality. These can occur with a constant answer when the best action changes. From Standard to Expensive, one Qwen3 answer changed and 92 lost optimality.")
    p.call("Qwen3 moves in the predicted direction by eight client questions at the cheaper price and four at zero availability. Granite ties at the two lower prices and drops by 14 with no possible answer. These differences are small relative to the optimal changes of 40 and 120.")
    return p


def paths(data):
    p = Sheet("query-paths", "requests", "What did the simulated clients receive?",
              "One set of realized requests and reply times tests the entire path. The expected scores on the preceding page instead integrate both uncertainties exactly.",
              ["clarify/clients.json", "clarify/delivery.py", "ticket_audit/mass.py", "ticket_audit/results.json"])
    rows = []
    issued = []
    for k, name in MODEL.items():
        for arm in OFFERS:
            d = data[k]["arms"][arm]
            z = d["realized"]
            check(z["working"] == z["faulty"] == 100 and d["questions"] == z["questions"], "client draws")
            rows.append([name, arm.title(), *(z[n] for n in ("questions", "on_time", "useful", "selection",
                                                             "being_kept", "fixed", "correct"))])
            cover = d["direct_coverage"]
            actual = d["implementation"]["observed"]
            issued.append([name, arm.title(), cover["rows"], cover["correct_mass"], actual["informative"],
                           actual["orders"], d["expected_reuse"]["distinct_tickets"]])
    p.table("One coupled draw of 200 cases. Keep and Fix count successes per 100 relevant starts",
            ["Model", "Offer", "Paid", "Timely", "Useful", "Ideal", "Keep", "Fix", "Total"],
            rows, left=2, groups=[6], compact=True)
    p.p("Timely includes log repetitions. Useful counts only informative client responses. Ideal and Total give correct outcomes out of 200 under perfect and actual implementation. Each start, producer and rate has ten projects. Goals and arrival slots are shuffled separately and reused for all five offers.")
    p.table("Integrated coverage. Correct, useful and ordered are in 100ths of a decision",
            ["Model", "Offer", "Direct /200", "Correct", "Useful", "Ordered", "Tickets /20"],
            issued, left=2, groups=[6], compact=True)
    p.p("Correct is delivered success on immediate decisions alone, with a denominator of 100 times the Direct count. Useful and Ordered each use 20,000 as denominator. Tickets counts distinct change files with positive expected demand. Waiting carries only the question fee. Neither simulation generated further model answers.")
    return p


def delivery(data):
    from ..record import RUNS, finished
    p = Sheet("query-delivery", "requests", "One implementation served many clients",
              "Each profile received a fresh order to preserve and another to switch for each of 20 installations. The ticket named the required mode. It contained no history, selector answer, user identity or hidden test.",
              ["clarify/plan.py", "ticket_audit/results.json", "extra_checks/clarify.json",
               "version_space/clarify.json", "runs/clarify_t/events.jsonl.gz"])
    classified = read("query_value/results.json")["profiles"]
    p.table("Independent responses, 20 keep orders and 20 switch orders per profile",
            ["Model", "Valid /40", "Keep met", "Switch met", "Stayed", "Neither"],
            [[name, sum(x["valid"] for x in data[k]["tickets"]), data[k]["controls"]["keep"]["strict"],
              *(classified[k]["switch_tickets"][tag] for tag in ("repair", "retain", "fail"))]
             for k, name in MODEL.items()])
    p.p("Stayed and Neither divide the unfulfilled switches. A change may fail both contracts. Each matching order reuses exactly the same response. Control orders measure preservation in isolation. The service itself leaves a requested keep untouched. It never submits those controls for active deployment.")
    jinja = [(r["meta"], e["response"]) for r,e in finished(RUNS/"clarify_t")[1]
             if r["meta"]["uid"] == "U06" and r["meta"]["stage"] == "ticket"]
    changes = [response for m,response in jinja if m["start"] != m["confirmation"]]
    check(len(changes) == 2 and changes[0] == changes[1] and "base: int = 10" in changes[0],
          "Jinja change pair")
    p.h("The only successful change")
    p.p("For Jinja, Qwen3 answered both opposite switch orders with identical bytes. Both functions set the default integer base to ten. This met the request to move from hexadecimal to decimal. It failed in the other direction. All expected Standard repairs by that profile came from this one file.")
    p.table("Standard, expected successes out of 100 starts of each kind, scaled by 100",
            ["Model", "Stage", "Kept", "Fixed", "Lost to same", "Lost to neither"],
            [[name, label, *(data[k]["arms"]["standard"][key]["observed"][m] for m in ("kept", "repaired")),
              *(["—", "—"] if key == "selection" else
                [data[k]["arms"]["standard"]["expected_reuse"]["lost_repair"][tag] for tag in ("stayed", "neither")])]
             for k,name in MODEL.items() for key,label in (("selection","Perfect"), ("implementation","Files"))],
            left=2, groups=[3])
    p.p("Each start class contributes 10,000 hundredths of a case. For Qwen3, retaining instead of changing also recovered 550 units on working starts. The integrated repair count fell by 6,358. Extra cases overturned none of 37 and 32 accepted assignments respectively. The two release tasks also survived separate checks on eight and seven assignments.")
    return p


def policies(data):
    p = Sheet("query-policies", "requests", "Could another policy spend the same fee?",
              "Take the Standard offer. The same question budget buys different outcomes depending on when the selector asks and which immediate actions it takes.",
              ["clarify/README.md", "clarify/score.py", "ticket_audit/results.json", "ticket_audit/mass.py"])
    count = {"always":200, "keep":0, "never":0, "threshold":120}
    rows = []
    for k, name in MODEL.items():
        cell = data[k]["arms"]["standard"]
        for policy, title in (("observed","Observed"), ("always","Ask all"), ("never","Direct"),
                              ("threshold","Threshold"), ("keep","Keep"), ("matched","Random")):
            random = policy == "matched"
            x,y = [cell["matched_budget"][s] if random else cell[s][policy]
                   for s in ("selection","implementation")]
            rows.append([name, title, count.get(policy, cell["questions"]), f'{x["mean_loss"]:.3f}',
                         f'{y["mean_loss"]:.3f}', *(f'{100*y[v]:.2f}' for v in ("preservation","repair"))])
    p.table("Expected points lost per decision and delivered successes per 100 relevant starts",
            ["Model","Policy","Paid /200","Perfect","Files","Kept","Repaired"],
            rows, left=2, groups=[7], compact=True)
    p.p("Ask all always selects the client. Direct takes the less costly immediate action, breaking ties by keeping. Threshold minimizes the loss assuming perfect deployment. Random picks exactly as many distinct situations as the observed number of paid questions, uniformly, asks the client in those situations and uses Direct elsewhere. This is the exact average over allocations.")
    p.p("Random holds question spending fixed. It changes both where the questions go and which direct decisions the model takes. Its comparison with Observed cannot assign a difference uniquely to question placement. It also permits different implementation demand.")
    p.call("With perfect deployment, Direct and Ask all cost 30 points each while Threshold costs 22. With the actual files, even Threshold costs more than retaining everything. Retention alone repairs no faults.")
    return p


def controller():
    p = Sheet("query-control", "requests", "Would a controller buy the answer?",
              "A second controller can consider how well a requested change works. It receives the correct odds and offer. Only the oracle may see the type of the implementation ticket.",
              ["query_value/README.md", "query_value/results.json", "query_audit/README.md",
               "query_recount/verify.py", "query_recount/README.md"])
    names = ("keep", "ideal_rule", "other_owners", "minimax", "shared", "oracle")
    source = read("query_value/results.json")["profiles"]
    rows = []
    for k, name in MODEL.items():
        for arm in OFFERS[1:]:
            tab = source[k]["arms"][arm]["totals"]
            rows.append([name, arm.title(), *(f'{float(F(tab[t]["mean_points"])):.3f}' for t in names)])
        check(source[k]["arms"]["standard"] == source[k]["arms"]["open"], "equal policy inputs")
    p.table("Expected points lost per decision, 200 situations per offer with actual tickets",
            ["Model", "Offer", "Keep", "Ideal", "Others", "Separate", "Shared", "Oracle"],
            rows, left=2, groups=[5], compact=True)
    p.p("Ideal assumes perfect execution when selecting actions. Others estimates the rates of repair and damage on the remaining eight owners, giving each equal weight. Two of the ten projects share an owner. Open and Standard coincide for controllers that use the true conditional probabilities.")
    p.p("Separate minimizes worst regret for one decision. Shared minimizes worst average regret when ten decisions use one common change ticket. The oracle knows whether that ticket fixes, retains or fails both contracts. It still lacks the true request and reply time. These controllers were specified before seeing any tickets.")
    p.h("Why the calibrated estimate did so little")
    p.p("The only successful change occurred under Pallets. Excluding it gives an estimated repair probability of zero for Qwen3. Every other fold gives 1/32. Even with a 90 percent chance of a fault, a timely answer can then contribute at most 2.25 points in expectation before fees. The lowest fee is five.")
    p.call("The fitted Qwen3 rule orders 32 direct changes per 200, all outside Pallets. Granite orders none. Neither rule buys a question. This reflects sparse success in the training folds. It does not establish that a new implementation service should never ask.")
    return p


def coherence():
    d = read("coherence/results.json")
    p = Sheet("query-consistency", "requests", "Where the four decisions disagree",
              "There are 200 sets of four offers for each model. If one shared valuation could reproduce all four decisions, the set counts as complete. The agreement count credits individual decisions.",
              ["coherence/results.json", "coherence_audit/panel.md", "coherence_audit/panel.py",
               "menu_order/trigger.json", "menu_order/PROTOCOL.md"])
    rows = []
    for k, name in MODEL.items():
        for part in ("all","clean"):
            cell = d[k][part]
            items = [cell["fit"][f] for f in ("fixed","belief","quality","flexible")]
            rows.append([name, "All" if part == "all" else "Subset", cell["slots"], cell["contexts"],
                         *(f'{s["agreement"]} / {s["full"]}' for s in items)])
    p.table("Each cell gives individual agreements / complete sets, with separate denominators",
            ["Model","Cases","Slots","Sets","Stated","Belief","Quality","Both"],
            rows, left=2, groups=[3], compact=True)
    p.p("The subset excludes a whole situation if any reply is invalid, requests the log or asks when no answer can arrive. It keeps expensive questions. The fitted beliefs and switch probabilities may differ across situations. The two middle sets relax different assumptions.")
    counts = []
    for k, name in MODEL.items():
        all_rows = d[k]["all"]
        counts.append([name, all_rows["patterns"]["AAAA"], *(all_rows["change_components"][tag]
                      for tag in ("unavailable", "expensive", "repeat", "invalid", "price_reversal")),
                      all_rows["fit"]["flexible"]["distance"]])
    p.table("Asking in all four offers, then disjoint changes needed under Both",
            ["Model","All four /200","No reply","High fee","Log","Invalid","Reversal","Total /800"],
            counts, compact=True)
    p.p("There is no instance of buying the client answer at a higher fee but declining it at a lower one with the same availability. Reversal counts only a direct Cheap choice followed by a Standard question. The all-four column overlaps the changes and is excluded from their sum.")
    p.h("A reason to examine presentation")
    trigger = read("menu_order/trigger.json")
    p.table("Standard, Ask count / exposures by position in all three lists",
            ["Model","First","Second","Third","Fourth","Same /40"],
            [[name, *(f'{x["ask"]} / {x["n"]}' for x in trigger[k]["positions"]["standard"].values()),
              trigger[k]["constant_action_over_rates"]["standard"]] for k,name in MODEL.items()])
    p.p("Same counts a single action over all five history rates. The three lists are the definitions, final names and JSON enum. Positions vary across situations. These post hoc counts cannot isolate what the list position itself changes.")
    return p


def matching():
    p = Sheet("order-matching", "requests", "What is the information itself worth?",
              "A different comparison holds the expected number of change orders fixed in each situation. What if a client with an independent request answered for free?",
              ["fee_value/README.md", "fee_value/gate.py", "shadow_audit/verify.py",
               "shadow_audit/results.json", "related/asking.md"])
    p.p("This comparison followed inspection of the question results. Keep the selector’s direct actions. Replace LOG by a free keep. For every ASK, keep the original probability of ordering a change, but no longer use information about this client. The comparator is allowed the analyst’s exact posterior even in Open.")
    p.h("One decision with a fee c measured in mistakes")
    p.p("Let b be the chance of a faulty installation and a the chance of a timely reply. Switch only when that reply requires a change. A paid question therefore orders a change with probability ab. The comparator switches with the same probability independently of the real request. The same downstream file implements a switch in either arm.")
    p.p("Let p and d be the probabilities that the switch repairs a faulty start or damages a working start, respectively, conditional on that start. A fee is charged even on timeout. One missed repair and one regression each cost one.")
    p.table("One ASK. Gains in success are paid minus independent. Both order ab changes",
            ["Outcome", "Paid", "Independent", "Gain from payment"],
            [["Repairs","abp","ab²p","ab(1−b)p"],
             ["Preservations","1−b","(1−b)(1−abd)","ab(1−b)d"],
             ["Fees","c","0","−c"]], left=4)
    p.eq("Net value of a paid question = ab(1−b)(p+d) − c")
    p.p("Consider b = 0.6 and a = 0.8. Pay 20 points when an error costs 100. Both policies order a change with probability 0.48. With perfect execution the gross value is 38.4 points. A switch that always fails both contracts brings only 19.2 points from avoiding damage. The answer still helps correctness, but its net value is negative.")
    p.call("A coin that matches the order rate need not be the best immediate decision. This comparison measures how much incoming information helps direct a given volume of work. No random deployment on a real system is proposed.")
    return p


def value():
    p = Sheet("question-value", "requests", "Better targeting can cost more than it saves",
              "Payment improves correctness in Standard. The gain exceeds the fee under perfect execution and falls short with the files supplied by each model. All ten projects show this reversal for both profiles.",
              ["fee_value/results.json", "fee_value/reconcile.py", "fee_value/test_gate.py",
               "shadow_audit/README.md", "ticket_audit/results.json"])
    d = read("fee_value/results.json")["profiles"]
    labels = (("selection", "Perfect"), ("implementation", "Files"))
    summary = []
    by_project = {}
    for k, name in MODEL.items():
        for stage, label in labels:
            z = d[k]["standard"][stage]
            old, alt = (z["results"][key] for key in ("observed", "matched"))
            check(old["orders"] == alt["orders"], "switch demand")
            summary.append([name, label, f'{old["orders"]/1000:.2f}',
                            *(f'{(old[v]-alt[v])/2000:.3f}' for v in ("kept","repaired")),
                            f'{old["fee"]/2000:.3f}', f'{-alt["saved"]/2000:+.3f}'])
            by_project[k, stage] = {u: -r["results"]["matched"]["saved"]/200
                                    for u,r in z["by_project"].items()}
    p.table("Orders per 200 decisions. Contributions in points per decision, positive net favors paying",
            ["Model","Stage","Orders","Avoided damage","Extra repairs","Fees","Net"],
            summary, left=2, groups=[3], compact=True)
    p.p("Qwen3 paid for 154 questions in 200 decisions. Granite paid for 175, including three log repetitions that added 0.300 points per decision and provided no information. Reuse creates no new delivery observations.")
    cols = list(by_project.values())
    p.table("Net value in Standard by project, 20 decisions per model per row",
            ["Project", "Qwen3 perfect", "Qwen3 files", "Granite perfect", "Granite files"],
            [[u, *(f'{v[u]:+.2f}' for v in cols)] for u in sorted(cols[0])], compact=True)
    p.p("We compare the same selector and the same expected deployment rate in each situation. With equal owner weights, Qwen3 moves from +6.86 to −12.04 points and Granite from +7.61 to −14.03. Removing any one repository owner preserves the reversal.")
    p.call("These are expectations under a fixed client law and a fixed pool of twenty possible switch files per profile. Selection counts and expected orders describe different stages. The fee is hypothetical.")
    return p


def savings():
    p = Sheet("question-savings", "requests", "Which fees could a controller avoid?",
              "Declining a log repetition or a question with zero chance of an answer saves the entire fee with identical outcomes. Other replacements can sacrifice some successes.",
              ["fee_value/results.json", "fee_audit/verify.py", "fee_audit/README.md", "shadow_audit/results.json"])
    p.p("One rule uses only the offer. Replace ASK by switching with probability x. The largest possible loss of correctness on a working start is x, and on a faulty start it is at most a−x for x between 0 and a. Perfect deployment attains both extremes on the respective starts. Equalize them at x = a/2. Replace only if c exceeds a/2. This saves at least five points per Expensive ASK on average, with no information about b.")
    p.p("Another rule can use b and hold each expected change probability fixed. Replace ASK by switching with probability ab only when c exceeds 2ab(1−b), its maximum possible gross value. Both rules cancel log repetitions.")
    rows = []
    source = read("fee_value/results.json")["profiles"]
    for k, model in MODEL.items():
        for arm in OFFERS:
            r = source[k][arm]
            rows.append([model, arm.title(), *(f'{r[s]["results"][tag]["saved"]/2000:.3f}'
                         for tag in ("offer", "selective", "matched")
                         for s in ("selection", "implementation"))])
    p.table("Savings relative to the selector per 200-case mean. Positive favors replacement",
            ["Model","Offer","Fee P","Fee F","Odds P","Odds F","All P","All F"],
            rows, left=2, groups=[6], compact=True)
    p.p("P denotes perfect deployment and F the fixed files. Fee uses only the offer. Odds uses b for selected waivers. All removes all payments at matched expected demand. All has the opposite sign to the net information values on the preceding page. The first two rules give a nonnegative saving separately for each decision.")
    p.call("A lower expected cost does not protect each repair. A change at probability a/2 can exceed the original switch demand. If no added orders are allowed for any possible client distribution, no such positive switch probability is safe on a working start.")
    return p


def tipping():
    p = Sheet("question-threshold", "requests", "How much would the files have to improve?",
              "Hold all 200 Standard decisions per profile fixed. Replace a subset of the twenty switch tickets by perfect changes in both comparison arms. A replacement applies to every use of that ticket.",
              ["fee_value/README.md", "fee_value/threshold.py", "fee_value/threshold.json",
               "fee_value/check_subsets.py"])
    p.p("This sensitivity calculation followed inspection of the results. It asks how robust the sign of the net information value is to a different pool of implementations. Fixing a ticket changes the gross value by the following nonnegative amount. Sum over all ASK decisions connected to that ticket.")
    p.eq("Added value per use, in mistake units = ab(1−b)(2−p−d)")
    p.p("The largest possible gain for k replacements is the sum of the k largest increments. The smallest gain is the sum of the k smallest. Each bound is attained by that subset. Some weights are zero because a ticket is never used after a question or already implements the alternative.")
    d = read("fee_value/threshold.json")["profiles"]
    rows = []
    for k, model in MODEL.items():
        a, b = d[k]["possible"], d[k]["assured"]
        for count in (a-1, a, b-1, b):
            z = d[k]["subsets"][count]
            rows.append([model, count, f'{z["low"]/2000:+.3f}', f'{z["high"]/2000:+.3f}',
                         f'{z["positive"]:,}', f'{z["total"]:,}'])
    p.table("Net points per decision. Positive counts subsets for which payment pays off",
            ["Model", "Changed /20", "Lowest", "Highest", "Positive", "All subsets"],
            rows, groups=[5])
    p.p("A counting recurrence groups subsets by size and total increment. Independent traversal of all 1,048,576 subsets per model confirms both bounds and the sign counts. The subsets carry no assumed frequencies. If each ticket has a common chance of becoming perfect, indifference in expectation occurs at 741/1177 for Qwen3 and 3656/5597 for Granite.")
    p.call("Perfect changes can also implement bad orders more reliably. These calculations concern the advantage of better information at fixed expected demand. They cannot predict the quality of a new model.")
    return p


def questions():
    data, pairs = products()
    yield design()
    yield choices(data, pairs)
    yield paths(data)
    yield delivery(data)
    yield policies(data)
    yield controller()
    yield geometry()
    yield coherence()
    yield matching()
    yield value()
    yield savings()
    yield tipping()
    yield order_replay()


def order_replay():
    p = Sheet("question-reuse", "requests", "Does a different selector rescue these files?",
              "We can send the earlier Python selections to the same fixed implementer. No question is asked. An immediate change calls the ticket for that project and installation.",
              ["deploy/README.md", "deploy/order_replay.json.gz", "deploy/study.py",
               "card_law/report.py", "card_law/readout.json"])
    d = json.loads(gzip.decompress((ROOT/"deploy/order_replay.json.gz").read_bytes()))
    rows = []
    for k, label in MODEL.items():
        for key in ("masked", "raw", "count", "posterior"):
            cells = d[k][key]["all"]
            pairs = [cells[t] for t in ("pair", "one", "copy", "likely", "strong", "always")]
            rows.append([label, key.title(), cells["one"]["working_mass"],
                         *(f'{x["kept_mass"]} / {x["repaired_mass"]}' for x in pairs)])
    p.table("Kept / repaired in tenths of a start. Base applies to each side of the pair",
            ["Model","View","Base","Pair","One","Copy","0.6","0.9","Switch"],
            rows, left=2, groups=[5], compact=True)
    p.p("Copy deploys the displayed mode. The two thresholds switch when fault probability reaches the indicated value. Switch always orders the other mode. Under Raw, both profiles’ Pair and One decisions reproduce the outcomes of always keeping. With Posterior both Qwen3 selectors gain nine repair units and lose one preservation unit. The ticket that made those gains possible came from Jinja.")
    p.h("If the mechanism generating the log is unknown")
    raw = read("card_law/readout.json")
    p.table("Open, loss per decision with a single compatible deck per block of four",
            ["Model", "Execution", "Stated", "Lowest", "Highest", "Fair coin"],
            [[label, title, *(f'{float(F(raw[k][stage]["mean_points"][field])):.2f}'
                               for field in ("nominal", "low", "high", "fair_coin"))]
             for k, label in MODEL.items() for stage, title in
             (("selection", "Perfect"), ("implementation", "Files"))], left=2, groups=[3])
    p.p("Here the selector can again pay for a question. Relax the stated rule to allow constant cards with a fair marginal, as in the shared-deck calculation. Hold decisions fixed over 50 blocks. For these files the feasible endpoints coincide. This property depends on which tickets the recorded actions reach. The actual study specifies a stricter mechanism.")
    return p
