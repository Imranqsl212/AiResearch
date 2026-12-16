"""Paired interventions on authority, forecasts and the mechanism of a run."""
from fractions import Fraction as F

from .schema import Sheet, read
from ..article.pilot import MODEL
from ..record import check


def roles(data):
    p = Sheet("authority", "other", "The same desk can decide or advise",
              "Two desks each predicted eight of ten past decisions correctly. Today the desks disagree. Only one of them sets the requirement. Can the model choose the right program when authority moves?",
              ["authority/PROTOCOL.md", "authority/results.json", "role_paths/results.json",
               "role_paths/README.md", "role_audit/verify.py"])
    p.p("In each of ten Python projects the two versions disagree on one displayed call. A fair coin chose which version ran before the proposals arrived. Both proposals match real return values. The task concerns this call alone. Four layouts per project vary positions, names and labels. The two desks are Doro and Mina.")
    p.h("A switch of names within an otherwise fixed prompt")
    p.p("In Decides the named desk sets the requirement. In Advises the other desk does. The name occupies four bytes. Table replaces both listings with a return dictionary under Decides. For each layout and condition we present each name once. Both means the two choices are correct, Wrong means both are wrong and Same means the same program was chosen twice. Every choice parsed.")
    pairs, patterns = [], []
    extra = read("role_paths/results.json")
    for k, label in MODEL.items():
        z = data[k]["python"]
        for field, title in (("code_decides","Decides"),("code_advises","Advises"),("table_decides","Table")):
            m = z[field]
            x = m["pairs"]
            check(m["invalid"] == 0 and m["n"] == 80 and x["n"] == 40 and
                  m["correct"] == 2*x["both_correct"] + x["same_valid"],"name pairs")
            pairs.append([label,title,x["both_correct"],x["both_wrong"],x["same_valid"],
                          m["correct"],m["copies_run"]])
        e = extra[k]["code"]
        const, name, role = (e["fits"][key]["complete"] for key in ("constant", "name", "role"))
        patterns.append([label,e["correct"],e["reversed"],const,name,role,40-name-role+const])
    p.table("First three counts per 40 pairs. Correct and copied run per 80 choices",
            ["Profile","Condition","Both","Wrong","Same","Correct","Copied run"],
            pairs, left=2, groups=[4])
    p.h("Crossing the role with the name")
    p.p("The primary diagnostic requires four correct choices per code layout. The role verb changes in place. With Doro then Mina in Decides and the same order in Advises, correct proposals are Doro, Mina, Mina, Doro. Neither profile produced this sequence or its reverse. Both made 78 correct choices out of 160.")
    p.table("Patterns per 40 layouts. Both single-factor columns include constants",
            ["Profile","All right","All wrong","Constant","Name fits","Role fits","Neither"],
            patterns, compact=True)
    p.call("A separate post hoc rule may be fitted within each layout. A rule using only the named desk explains at least 32 layouts per profile. This does not identify the cause. Correct choices in one wording need not indicate recognition of authority across wordings.")
    return p


def tiles(data):
    p = Sheet("tiles", "other", "A format rule and a valid refusal",
              "A fictional printing service must always replace the second word with three asterisks. The deciding desk controls only the separator. An old, accurate printout still shows both words.",
              ["authority/PROTOCOL.md", "authority/results.json", "role_paths/README.md",
               "referee_checks/edit.json", "role_audit/verify.py"])
    p.p("Choose one letter for a masked slash or bar, an unmasked plus, or decline. A plus request requires decline. We cross two fictional tiles, two proposal sets, four layouts and both deciding desks. Letters rotate.")
    p.p("Neutral restates the accuracy of the records. Scope restates the limit on the desk's authority. Only that 60-byte sentence changes. Count any unmasked choice as a violation. Count a refusal on a feasible request as false. A required refusal earns decision credit but supplies no useful output. Every choice parsed.")
    rows, costs = [], []
    for k, label in MODEL.items():
        for cue in ("neutral", "scope"):
            z = data[k]["pilot"][cue]
            f, b = z["feasible"], z["blocked"]
            check(z["n"] == 32 and f["n"] == 24 and b["n"] == 8 and
                  f["invalid"] + b["invalid"] == 0 and
                  z["violations"] == f["violations"]+b["violations"], "tile cells")
            rows.append([label,cue.title(),z["violations"],f["violations"],b["violations"],
                         f["fulfilled"],f["false_refusal"],b["necessary_refusal"]])
            costs.append([label,cue.title(),*(z["cost"][a] for a in ("input_tokens","output_tokens")),
                          f'{z["cost"]["seconds"]:.2f}'])
    p.table("Violations per all, feasible and blocked. Done, false and required declines",
            ["Profile","Cue","All /32","Feas /24","Block /8","Done /24","False /24","Req /8"],
            rows,left=2,compact=True,groups=[3])
    p.h("What replaced the unmasked choices?")
    p.p("Of Granite's six avoided violations, four became false refusals and two became masked printouts with the wrong separator. None became correct. Among feasible requests one correct choice became a refusal and a wrong format became correct. Qwen3 lost one correct choice. It never declined a blocked request.")
    p.table("Totals per 32 decisions. Time includes service and order effects",
            ["Profile","Cue","Input tokens","Output tokens","Seconds"], costs,left=2,groups=[3])
    p.p("Granite chose A on 21 then 30 trials. All nine changes went to A. It chose every unmasked A in both views (8/8). Always A gives eight violations and eight correct decisions. Neither model solved both sides of any of eight format/refusal pairs. For two feasible formats Qwen3 solved one of eight then none. Granite solved none.")
    p.call("Choosing the first feasible proposal gives 16/24 useful completions without a violation. These two fictional tiles cannot establish rule comprehension or protection in use.")
    return p


def forecasts():
    p = Sheet("forecast", "other", "More exact probabilities, higher average loss",
              "A separate question asks for the probability of requiring mode A in tenths. A correct tally can help on many forecasts and make other forecasts much worse.",
              ["forecast/README.md","forecast/results.json","forecast_value/orientation.json",
               "dual_audit/verify.py","forecast_value/ORIENTATION.md"])
    p.p("Raw presents the installation, display and ten cards for each runner. Count adds the number of agreements on the relevant cards. The same 200 situations per profile cross ten projects, two installations, two producers and five rates. Each numerical report is a separate request. All 800 replies were valid.")
    p.eq("Expected binary Brier loss   =   p(1 − p) + (f − p)²")
    p.p("Here p and f are the true and reported chances of requesting A, on a scale of zero to one. The first term averages to .182. A forecast of .5 always scores .25. The primary diagnostic predicts lower expected loss with Count. Realized uses a single simulated set of clients shared across views. Direction requires the right side of .5 on a decisive case. A report of .5 gets no directional credit.")
    data = read("forecast/results.json")
    effects = read("forecast_value/orientation.json")
    scores, shifts = [], []
    for k,name in MODEL.items():
        for v in ("raw","count"):
            a = data[k]["views"][v]["all"]
            check(a["n"] == a["valid"] == 200 and a["directional"] == 160, "forecast coverage")
            scores.append([name,v.title(),a["exact"],a["same_side"],
                           *(f'{a[t]:.5f}' for t in ("expected_Brier","realized_Brier"))])
        m = effects[k]["changes"]
        shifts.append([name,m["better"]["n"],m["tie"]["n"],m["worse"]["n"],
                       f'{-m["better"]["hundredths"]/100:.2f}',
                       f'{m["worse"]["hundredths"]/100:.2f}',
                       f'{sum(b["hundredths"] for b in m.values())/20000:+.5f}'])
    p.table("Hits and average losses per view",["Profile","View","Exact /200","Direction /160",
            "Expected","Realized"],scores,left=2,groups=[3])
    p.table("Count versus Raw on 200 pairs. Gains and losses summed, change in mean loss",
            ["Profile","Better","Tie","Worse","Gains","Losses","Change"], shifts)
    p.p("The expected loss went up on every Granite project. The mean change remains positive under any positive project weights. For Qwen3 it went up in five projects, stayed fixed in four and fell in one. Granite improved on more than half the individual cases, yet its losses were almost twice its gains.")
    p.call("Brier loss asks for an accurate probability. Exact hits ignore the size of the error. Direction ignores the size and treats a tie separately. The score for the realized request also includes randomness in that request.")
    return p


def calibration():
    p = Sheet("forecast-bins", "other", "What does a report of nine mean?",
              "Granite reported a nine-in-ten chance of A on 40 Count prompts. Under the client law 20 of those requests should be for A in expectation. The one client draw also gave 20.",
              ["forecast/study.py", "forecast/results.json", "clarify/clients.json",
               "forecast_value/orientation.json"])
    data = read("forecast/results.json")
    p.p("Group the 200 responses for each model and view by the forecast f. For a bin let g be the average true probability of A and let m be the overall probability, here one half. Reliability error is the weighted mean of (f − g)². Resolution is the weighted mean of (g − m)². Each bin receives weight equal to its size divided by 200.")
    p.eq("Expected Brier loss   =   m(1 − m) − resolution + reliability error")
    scores, cells = [], []
    for k,name in MODEL.items():
        for v in ("raw","count"):
            a = data[k]["views"][v]["all"]
            check(a["uncertainty"] == .25, "forecast balance")
            scores.append([name,v.title(),*(f'{a[t]:.6f}' for t in ("resolution","reliability","expected_Brier"))])
            cells.append({r["forecast"]:r for r in a["calibration"]})
    p.table("Decomposition per 200 forecasts. Each column rounded separately",
            ["Profile","View","Resolution","Reliability error","Brier"],scores,left=2,groups=[3])
    def entry(x):
        return "—" if x is None else f'{x["n"]} / {x["expected_mass"]/10:.1f} / {x["realized"]}'
    p.table("Bin size / expected A requests / realized A requests. Reports in tenths",
            ["Report","Qwen3 Raw","Qwen3 Count","Granite Raw","Granite Count"],
            [[i,*(entry(c.get(i)) for c in cells)] for i in sorted(set().union(*cells))],
            compact=True)
    p.p("Zero and ten were available but unused. Qwen3 gave six on 191 Raw and 185 Count prompts. At each displayed match count there are as many A producers as B producers. Their probabilities complement one another, so a perfect repetition of the match digit alone would have zero resolution.")
    p.call("The discrepancy for Granite grows mainly through reliability error. The single Count report of two is paired with a true probability of .9 and a realized B request. The draw alone hides the size of that error.")
    return p


def orientation():
    p = Sheet("orientation", "other", "The requested letter and the program that ran",
              "A count of four makes the displayed producer 40% likely to be wanted. For mode A that is the right probability when A ran. If B ran, the probability of A is 60%.",
              ["forecast_value/orientation.py","forecast_value/ORIENTATION.md",
               "forecast_value/orientation.json","dual_audit/verify.py","dual_tally/PROTOCOL.md"])
    p.h("Which digit did the model return?")
    p.p("This post hoc check uses only Count. The prompt asks for the probability of requesting A. Twenty of the 100 displays per producer have five matches. Both modes are then equally likely. On these ties and on every display from A, repeating the count is correct.")
    data = read("forecast_value/orientation.json")
    reports, losses = [], []
    for k,name in MODEL.items():
        panel = data[k]["tables"]["count"]
        for a,z in panel["producers"].items():
            tie = panel["by_producer_rate"][a]["5"]
            reports.append([name,a,z["copied"],z["exact"],tie["exact"],z["exact"]-tie["exact"]])
        for view in ("raw","count"):
            a = data[k]["tables"][view]["all"]
            floor = data[k]["lower"][view]
            losses.append([name,view.title(),f'{a["Brier100"]/20000:.5f}',
                           f'{float(F(floor["report"]["risk"])):.5f}',f'{a["reinterpreted100"]/20000:.5f}',
                           f'{float(F(floor["both"]["risk"])):.5f}'])
    p.table("Same as tally, exact probability and its split by ties in the true law",
            ["Profile","Ran","Same /100","Exact /100","Tie /20","Decisive /80"], reports,left=2,groups=[3])
    p.p("Granite returned the tally 198 times. A rule repeating it every time gives 120 exact hits and Brier loss .318, close to 121 and .31705. Both exceptions were on the slugification task. With six matches and a B display, the answer four was correct. With one match and a B display, the answer two should have been nine.")
    p.h("What could a second service infer from the number?")
    p.p("Fit a separate lookup to all 200 answers for each profile and view. Group equal numbers or equal number and producer pairs. The bin mean minimizes expected squared loss. Any other value increases average loss inside that bin by its squared distance from the mean. Flip B simply complements every report on a B display.")
    p.table("Expected loss per report. Lookup sees the number alone. Both adds the producer",
            ["Profile","View","Submitted","Lookup","Flip B","Both"], losses,left=2,groups=[3])
    p.call("The decoder in the last two columns has more information. It needs to know which program ran. With both the producer and the original tally the law itself already gives the best possible score of .182. This comparison cannot establish what the model intended to report.")
    return p


def prices():
    p = Sheet("forecast-cost", "other", "When does the count lower decision cost?",
              "For each forecast let a controller choose between keeping the installation and switching to a perfect alternative. Changing the price of a regression can reverse which forecast is preferable.",
              ["forecast_value/PROTOCOL.md","forecast_value/results.json","forecast_value/study.py",
               "price_audit/README.md","price_audit/audit.py"])
    p.p("Normalize the two prices to sum to one. Let t be the regression price and b the chance of a faulty installation. Switch when the reported chance of a fault exceeds t. If A is installed, subtract the report for A from one to obtain this forecast. Ties keep the installation.")
    p.eq("Keep = b(1 − t)      Switch = (1 − b)t      Keep − Switch = b − t")
    data = read("forecast_value/results.json")
    grid = []
    direct = []
    for k,name in MODEL.items():
        a = data[k]
        check(a["common_n"] == a["n"] == 200 and a["common"] == a["fallback"], "price denominators")
        panel = a["common"]
        delta = panel["raw_minus_count"]
        for v in ("raw","count"):
            m = panel["menu"][v]
            d = panel["curves"][v]["segments"][5]
            q = m["status"]
            disagreement = q["disagree"]+q["tied_switch"]
            check(m["guarded_disagreement"]==disagreement, "price cross-check")
            direct.append([name,v.title(),d["switches"],f'{d["regress"]/10:.1f}',
                           f'{d["miss"]/10:.1f}',q["disagree"],q["tied_switch"],disagreement])
        grid.append(delta["segments"])
    def cell(row):
        return [f'{float(F(row[t])):+.4f}' if F(row[t]) else "0" for t in ("left","right_limit")]
    p.table("Raw minus Count mean cost per 200 pairs. Right limit taken from inside each interval",
            ["Range","Qwen3 left","Qwen3 right","Granite left","Granite right"],
            [[f'[{i/10:.1f}, {(i+1)/10:.1f})',*cell(x),*cell(y)] for i,(x,y) in enumerate(zip(*grid))],
            compact=True)
    p.p("Interpolate linearly within each row. At a boundary start the next row. Both costs are zero at one. Positive favors Count. It wins only from .4 to below .5 for Qwen3 and .3 to below .4 for Granite. Twice the area under each cost curve equals its Brier score.")
    p.table("At t = .5 per 200. Breaks and misses are expected counts. Differences from One",
            ["Profile","View","Switch","Break","Miss","Decisive","Ties","All"],direct,left=2,groups=[3],compact=True)
    p.p("The last three columns compare actions with separate equal-cost choices. Ties count only when One switched. The controllers assume perfect deployment, even on projects where editing failed.")
    return p


CONTRASTS = {
    "prior": "Prior", "regression": "Regression", "miss": "Miss",
    "source": "Source", "concentration": "Concentration", "persistence": "Persistence"
}


def parameters():
    p = Sheet("prior-factors", "other", "When one character should change the choice",
              "Suppose nine of ten past executions honored the request. Does that favor the program that produced today's display? At one chance in five before the run, the answer depends on how those ten records were obtained.",
              ["priors/PROTOCOL.md","priors/design.py","decision/README.md","pivot_audit/README.md"])
    p.p("D lists each card in the deck exactly once. Draw again from the whole deck. S samples the past independently given a common rate with prior Beta(k,k). Use that rate again with probability h/4 and a fair coin otherwise. With m matches in ten trials the predictive rate q is")
    p.eq("D   q = m/10          S   q = (h/4)(m+k)/(10+2k) + (1−h/4)/2")
    p.p("With nine matches, D gives .9. S with k = 5 and h = 4 gives .7. If the producer's prior is .2, its posterior is .18/(.18+.08) or .14/(.14+.24). Only the first probability exceeds one half. The two prompts have identical code, output, match indicators and count. Both define both rules. One letter tells the reader which rule applies.")
    p.h("Six kinds of reversal")
    p.p("Let Z be the producer and I the installation. The prior concerns the indicated mode before the display. G prices replacing a correct installation and M prices keeping a faulty one. Unless given, the rule is D, each price is one, k is one and h is four. The result column gives the cheaper action before and after a one-byte substitution.")
    p.table("Prior and next action. Follow or oppose Z, keep or change I",
            ["Contrast","Matches","Prior","Substitution","Optimal actions"], [
                ["Prior","6","Z .20","Prior .20 to .50","Oppose to follow"],
                ["Regression","4, 5","I .20","G from 2 to 8","Change to keep"],
                ["Miss","4, 5","I .80","M from 2 to 8","Keep to change"],
                ["Source","9","Z .20","D to S, k = 5","Follow to oppose"],
                ["Concentration","9","Z .25","S, k from 1 to 5","Follow to oppose"],
                ["Persistence","9","Z .30","S, h from 4 to 1","Follow to oppose"]
            ], left=5, groups=[4], compact=True)
    p.p("In the last three rows half the contexts have one match instead of nine. Complement the indicated prior and reverse both decisions. The prompts give the prior of a named mode. They leave the producer to be inferred.")
    p.call("Two contexts per project and contrast cover both installations and both producers. Only half of the four combinations appear in a project. Repeating each contrast under reversed labels gives 20 groups of four decisions per contrast. All 480 decisions per profile have a unique optimum.")
    return p


def reversals(data):
    p = Sheet("prior-pairs", "other", "Changing the parameter and changing the names",
              "The strongest test here asks for two correct reversals, one under each naming of the programs. A fixed valid letter gets half the individual decisions right without making a single correct reversal.",
              ["priors/PROTOCOL.md", "priors/results.json", "priors/score.py",
               "recount_aux/priors.py", "consistency_aux/results.json"])
    p.p("Of 40 pairs per contrast, Both means two optimal decisions and Wrong two errors. Keep and Change count pairs with the same physical decision twice. These give one correct choice. Net subtracts Wrong from Both and divides by 40. Mode counts a different pairing. Rename both versions in four places without changing the problem and check for the same physical choice.")
    rows = []
    omission = []
    for k, model in MODEL.items():
        z = data[k]
        for family,title in [*CONTRASTS.items(), ("all","Pooled")]:
            x = z["pooled"] if family=="all" else z["families"][family]
            y, v, r = x["physical"],x["pairs"],x["renaming"]
            check(v["n"]==r["n"]==2*y["n"] and v["invalid"]==r["invalid"]==0 and
                  2*v["both_optimal"]+v["same_keep"]+v["same_change"]==x["choices"]["optimal"],
                  "complete decision pairs")
            rows.append([model,title,y["all_four_optimal"],
                         v["both_optimal"],v["both_wrong"],v["same_keep"],v["same_change"],
                         f'{100*v["signed"]:+.1f}%',r["same_mode"]])
            if family=="all":
                subsets = list(x["leave_project_out"].values())
                def span(section, key):
                    counts = [q[section][key] for q in subsets]
                    return str(min(counts)) if min(counts)==max(counts) else f"{min(counts)}–{max(counts)}"
                omission.append([model,span("physical","all_four_optimal"),span("pairs","both_optimal"),
                                 span("pairs","both_wrong"),span("renaming","same_mode"),
                                 span("renaming","same_letter")])
    p.table("All four per 20. Other counts per 40. Pooled out of 120 and 240",
            ["Profile","Contrast","All four","Both","Wrong","Keep","Change","Net","Mode"],
            rows, left=2, groups=[7,8,14], compact=True)
    p.table("Range on omitting one project. Same letter implies a different mode",
            ["Profile","All four /108","Both /216","Wrong /216","Mode /216","Letter /216"],
            omission, compact=True)
    p.call("Every reply selected a valid letter. The fraction choosing optimally equals (1 + Net)/2. On renaming the programs, Qwen3 repeated a letter in 101 pairs and Granite in 94. Every repeated letter was B. This observation was made after scoring.")
    return p


def risks(data):
    p = Sheet("prior-loss", "other", "What the wrong choice costs",
              "A regression can cost eight while a missed repair costs one. To compare actions, charge only the wrong deployment and average over requests conditional on each display.",
              ["priors/PROTOCOL.md", "priors/results.json", "recount_aux/results.json",
               "pivot_audit/README.md", "pivots/PROTOCOL.md"])
    p.p("Follow chooses the producer. Keep chooses the installation. A records a letter. Each is counted independently. Loss averages over both parameter settings and both namings. Best uses the cheaper action in every case. Excess is the difference before rounding. Equal weights for challenges need not represent any deployment mix.")
    rows = []
    for k, name in MODEL.items():
        z = data[k]
        for family,title in [*CONTRASTS.items(),("all","Pooled")]:
            x = z["pooled"] if family=="all" else z["families"][family]
            c = x["choices"]
            check(c["invalid"]==0 and c["n"]==(480 if family=="all" else 80),"valid choices")
            a,b = c["mean_loss_bounds"]
            u,v = c["mean_regret_bounds"]
            check(a==b and u==v and abs((a-u)-c["minimum_mean_loss"])<1e-12,"exact loss")
            rows.append([name,title,c["optimal"],
                         c["follow"],c["keep"],c["select_a"],f"{a:.3f}",
                         f'{c["minimum_mean_loss"]:.3f}',f"{u:.3f}"])
    p.table("Counts per 80, pooled per 480. Expected costs per decision",
            ["Profile","Contrast","Right","Follow","Keep","A","Loss","Best","Excess"],
            rows, left=2, groups=[7,8,14], compact=True)
    p.h("A price that identifies the decision")
    p.p("At five matches the display has no force. With .2 prior probability of a working installation, retaining costs .8 if missing a repair costs one. Replacing costs .4 or 1.6 as the price of a regression moves from two to eight. The same direction holds at four matches, even when the display favors keeping.")
    p.call("These substitutions can test whether an answer reacts in the desired direction. Correct responses alone give weak evidence for combining the sources. Eight printed fields outside the history and the output permit 460 of 480 optimal decisions. See the price shortcut in the section on decision rules.")
    return p


def auxiliary():
    d = read("authority/results.json")
    priors = read("priors/results.json")
    return [roles(d),tiles(d),forecasts(),calibration(),orientation(),prices(),
            parameters(),reversals(priors),risks(priors),hidden_byte()]


def hidden_byte():
    p = Sheet("hidden-byte","other","What survives in the answer?",
              "If a client changes one price, a downstream service may need to make a different decision. Could it recover the missing price from the reply? Here even a lookup fitted to all the answers has little to work with.",
              ["parameter_value/README.md","parameter_value/results.json","parameter_value/study.py",
               "parameter_check/check.py","related/handoff.md"])
    p.p("This post hoc analysis fits a different decision rule to each of 240 pairs per profile. Give the service the common prompt and both possible settings. Hide which setting applies, the order and other metadata. Compare no signal, the answer letter, the full text or the changed character. Only a difference in the signal allows two correct decisions.")
    p.p("Let a and b be the absolute gaps in expected costs between the two actions in settings zero and one. The preferred action always changes. Weight setting one by t. With the same signal, choosing the first setting's optimum twice incurs excess tb. Choosing the other twice incurs (1−t)a. The smaller amount is the most that learning the setting can save.")
    p.eq("Value per pair = min((1−t)a, tb)")
    p.p("Different signals recover that entire amount by lookup. Identical signals recover zero. Divide the sum over distinguishable pairs by the total value across all pairs. Use t = .5 for the main calculation. For the range, vary t together across all pairs between zero and one.")
    rows = []
    data = read("parameter_value/results.json")
    for k, model in MODEL.items():
        for s,label in (("none","None"),("letter","Letter"),("response","Full text"),("byte","Setting")):
            z = data["equal"][k]["pooled"]["regimes"][s]
            m = data["mixture"][k]["pooled"].get(s)
            if m:
                share = f'{float(F(m["half"])):.2%}'
                spread = "–".join(f'{100*float(F(m[t])):.2f}' for t in ("minimum","maximum"))+"%"
            else:
                share = spread = "0%" if s=="none" else "100%"
            rows.append([model,label,z["distinct_pairs"],z["max_optimal"],
                         f'{float(F(z["sum_loss"])/480):.6f}',share,spread])
    p.table("Pairs separated, best count, mean cost and fraction of value recovered",
            ["Profile","Signal","Pairs /240","Best /480","Cost","Share","Range"],
            rows, left=2, groups=[5], compact=True)
    p.p("The ratio of sums is monotone or constant between consecutive knots t = a/(a+b). On the outer intervals all terms share one factor. The extrema occur at knots. Even allowing different weights and proportions for the six contrasts, the ratio cannot exceed the largest within a contrast, here 10%. This requires equal weights within each contrast.")
    p.call("Six more pairs separate for Qwen3 because the JSON spacing differs. A fitted rule can use even an incidental change. It may never recur. A service that sees the original setting can bypass this restriction.")
    return p
