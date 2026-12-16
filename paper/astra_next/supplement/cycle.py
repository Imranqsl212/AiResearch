"""Fixed histograms and sensitivity to the matching of low and high histories."""
from ..record import check
from ..readout.panel import LABELS, ORDER
from .schema import Sheet, read


def totals(z):
    t = z["all"]
    a,b = (z["rate"][n] for n in ("4","6"))
    check(t["n"]==640 and a["n"]==b["n"]==320, "balanced counts")
    check(t["optimal"]==a["valid"]-a["follow"]+b["follow"], "balanced net")
    check(4*t["valid"]+2*t["optimal"]==t["expected_tenths"], "target mass")
    counts = [v["optimal"] for v in z["contexts"].values()]
    by_task = [z["task"][k]["optimal"] for k in ORDER]
    check(len(counts)==16 and sum(by_task)==sum(counts)==t["optimal"], "contexts")
    check(z["exceeds_28"]==sum(k>28 for k in counts), "exceedance")
    flat = sum(x["follow"] in (0,40) and x["valid"]==40 for x in z["contexts"].values())
    return ([t["valid"],t["optimal"],a["follow"],b["follow"],t["keep"],t["expected_tenths"]],
            by_task+[flat,min(counts),max(counts),z["exceeds_28"]])


def repeats(z):
    d = z["repeats"]
    check(len(d)==128 and z["different_day"]==sum(r["days"]>0 for r in d), "cycle copies")
    check(z["repeat_valid"]==sum(r["valid"] for r in d) and
          z["repeat_disagree"]==sum(r["valid"] and not r["same"] for r in d), "repeat answers")
    return [z["different_day"],z["repeat_valid"],z["repeat_disagree"],
            sum(t["identical"] for t in d),sum(t["tokens"][0]==t["tokens"][1] for t in d)]


def main_page(data):
    p = Sheet("cycle", "histories", "Can the same counts support opposite choices?",
              "Each row has five A and five B labels. Only the placement of the executions varies.",
              ["balanced_history/PROTOCOL.md", "balanced_history/results.json",
               "balanced_history/study.py","recount_other/tally.py"])
    p.p("Use the 16 Raw code contexts with requests ABAABABBAB. Vary only the active execution row, with 20 distinct words at four matches and 20 at six. Agree counts inversion at four and following at six.")
    rows = {k:totals(data[k]) for k in LABELS}
    p.table("Choices per 640. Follow counts per 320. Expected successes in tenths",
            ["Profile","Valid","Agree","Follow 4","Follow 6","Keep","Expected /6400"],
            [[name,*rows[k][0]] for k,name in LABELS.items()])
    p.p("An agreement earns six tenths and a disagreement four. A fixed choice per context gets 320 agreements and the best four-position reader 448. Reading all five positions requesting A suffices for 640, giving expected success of 60%.")
    p.table("Agreements per task out of 160. Range over 16 contexts of 40",
            ["Profile","Python","JS","Go","Java","Flat","Min","Max","Above 28"],
            [[name,*rows[k][1]] for k,name in LABELS.items()])
    p.p("Flat counts constant contexts. Above 28 counts those exceeding the four-position limit. Compared with Raw, the prompts, schedules, dates and bounds all differ.")
    p.h("A later copy of a request")
    p.table("128 preselected copies per profile, excluded from the 640",
            ["Profile","Later date","Valid pairs","Changed","Equal text","Equal length"],
            [[name,*repeats(data[k])] for k,name in LABELS.items()])
    p.p("Each repeat has the original request digest. Later date uses the civil day of dispatch in Bishkek. Changed counts disagreements between valid decisions. Equal text compares response bytes and equal length compares the service’s input token counts.")
    p.call("Each profile repeated 64 Raw rows, 32 Flags rows and 32 extreme controls. All 384 replies matched byte for byte. This observation cannot establish stability on the new 40-row schedules or on arbitrary requests.")
    return p


def span(t):
    return str(t[0]) if t[0]==t[1] else f"{t[0]} to {t[1]}"


def choices(data,paired):
    p = Sheet("cycle-pairs", "histories", "What can choosing pairs change?",
              "Match every four-agreement row to a six-agreement row by exchanging exactly two execution letters. A gain changes from inverting to following. A loss does the reverse.",
              ["balanced_history/PAIRING.md","balanced_history/pairing.json",
               "balanced_history/pairing.py","exchange_check/README.md"])
    m = paired["matchings"]
    check((paired["words"],paired["edges"],m,paired["per_column"])==(40,70,16829,4),
          "swap design")
    p.p("We specified this exploratory analysis during collection before inspecting the new responses. There are 70 possible exchanges per context. We enumerate all 16,829 ways to pair the rows without reusing an endpoint. Use the same pairing across tasks, installations, producers and profiles. Every pairing corrects four mismatches at each position since that position matches in eight low and twelve high rows.")
    rows = []
    for k,name in LABELS.items():
        d = paired["profiles"][k]
        check(d["n"]==320 and d["primary"]==data[k]["all"]["optimal"],"paired scores")
        check(d["gain"][2]-d["loss"][2]==d["net"][2] and
              sum(d[x][2] for x in ("gain","loss","same","missing"))==320*m,"paired sums")
        rows.append([name,*(span(d[x]) for x in ("gain","loss","same","missing","net")),
                     f'{d["gain"][2]/m:.2f}',f'{d["loss"][2]/m:.2f}'])
    p.table("Sharp ranges per 320 pairs. Means give every matching equal weight",
            ["Profile","Gain","Loss","Same","Missing","Net","Mean G","Mean L"],rows)
    p.p("Same counts identical decisions. Missing counts pairs with an invalid answer. Net counts gains less losses on complete pairs. When all decisions parse, every high follow contributes one and every low follow subtracts one, regardless of its partner.")
    p.eq("With complete answers, policy agreements = 320 + gains − losses.")
    p.h("Comparisons under a common pairing")
    rows = []
    for tag, counts in paired["contrasts"].items():
        x,y = tag.split("-")
        a,b = [paired["profiles"][k]["gain"] for k in (x,y)]
        check(a[0]-b[1]<=counts[0]<=counts[1]<=a[1]-b[0] and
              a[2]-b[2]==counts[2],"common pairing bounds")
        rows.append([LABELS[x],LABELS[y],counts[0],counts[1],f"{counts[2]/m:.2f}"])
    p.table("Difference in gain counts, first minus second, per 320 pairs",
            ["First","Second","Minimum","Maximum","Mean"],rows,left=2)
    p.p("Subtract within a matching before looking for extremes. Choosing a favorable pairing for one profile and an unfavorable one for another may be impossible under a common comparison. A separate assignment calculation checks the attainable endpoints.")
    p.call("Across all pairings Granite made at least three more gains than Qwen3. It also made more errors in the reverse direction. The net difference was always two. The 16,829 matchings measure sensitivity to pairing and supply no new observations.")
    return p


def cycle():
    data = read("balanced_history/results.json")
    yield main_page(data)
    yield choices(data,read("balanced_history/pairing.json"))
    yield imitation()


def imitation():
    z = read("shortcuts/cycle.json")
    p = Sheet("cycle-fit", "histories", "Can a shortcut get every switch right?",
              "A rule that reads just one letter can make four gains and no losses on every pairing of the forty rows. It never changes its answer in the wrong direction.",
              ["balanced_history/PAIRING.md","paired_design/README.md","rule_check/README.md",
               "shortcuts/README.md","shortcuts/cycle.json"])
    p.p("Choose a fixed column. Follow the displayed program if that column matches the old request, otherwise invert. Every exchange either corrects the column or leaves it alone. Four of the twenty exchanges correct it. The remaining sixteen pairs have the same answer on both sides and consequently one error each.")
    p.eq("Correct direction when switching     4/4      Policy agreements     24/40")
    p.p("The next table separates choosing correctly from imitating observed decisions. We allow a separate lookup for each of the 16 contexts. Ceiling counts correct policy decisions. Other cells give the fewest errors reproducing observed choices, then prediction errors with one fifth held out in turn.")
    rows = []
    for key,title in (("positions_0","Constant"),("positions_1","One position"),
                      ("positions_2","Two positions"),("positions_3","Three positions"),
                      ("positions_4","Four positions"),("bigrams","Adjacent counts"),
                      ("runs","Adjacent counts and runs"),("agreements","Agreement count")):
        x = [z[k]["total"][key] for k in LABELS]
        check(len({a["policy_ceiling"] for a in x})==1,"different words")
        rows.append([title,x[0]["policy_ceiling"],*(f'{a["fit_errors"]} / {a["held_errors"]}' for a in x)])
    for k in LABELS:
        a = z[k]["total"]
        check(z[k]["n"]==z[k]["valid"]==640 and all(
              a[f"positions_{i}"]==a[f"histogram_{i}"] for i in range(5)), "fixed histogram fits")
    p.table("Ceiling and imitation errors, fitted / held out, per 640 choices",
            ["Visible information","Ceiling","Coder","Granite","Qwen3"],rows)
    p.p("Fit the indicated number of fixed positions. Break ties between positions by the smallest mask with the first position worth one. Report the majority choice for each observed feature value. Ties and unseen values predict the installation. Assign a history and its complement to the same fold so neither predicts its opposite.")
    p.p("The adjacent feature counts AA, AB, BA and BB neighbors in the executed row. Runs adds the unordered list of lengths of consecutive identical letters with their labels. These features may use the whole row. Adding its A count cannot change any fit because that count is fixed.")
    p.call("The folds test other histories on the same four programming examples. A rule that imitates a model’s choice can still have low decision value. High accuracy conditional on switching can hide many missed opportunities.")
    return p
