"""Reader tables for the two-runner crossover, layout controls and vote."""
import argparse
import json
from pathlib import Path

from ..record import ROOT, RUNS, check, create

MODELS = {"t":"Qwen3","g":"Granite"}
TASKS = {"totals":"Python","C07":"JS","C35":"Go","C50":"Java"}
VIEWS = {"raw":"Raw","reordered":"Reordered","probability":"Probability"}
CONTROLS = {"short":"Short","neutral":"Neutral"}
HERE = Path(__file__).resolve().parent


def table(names,rows):
    lines = [names,["---"]*len(names),*rows]
    check(len(lines)>2 and all(len(row)==len(names) for row in lines),"empty or ragged table")
    return "\n".join("| "+" | ".join(map(str,r))+" |" for r in lines)


def interval(a,b):
    return str(a) if a==b else f"{a} to {b}"


def changed(t):
    return t["gain"]+t["loss"]


def cells():
    for k,m in MODELS.items():
        for v,label in VIEWS.items():
            yield k,m,v,label


def sources():
    check(all((RUNS/("crossed_"+k)/"seal.json").is_file() for k in MODELS),"requires two seals")
    def read(key):
        return json.loads((ROOT/key/"results.json").read_bytes())
    return read("crossed"),read("caller_test"),read("layout_vote")["profiles"]


def validate(data,fit,votes):
    for k,m,v,label in cells():
        r = data[k]["all"]
        z = r["by_view"][v]
        c = z["name_conflict"]
        h = fit[k]["views"][v]
        q = h["conflict"]["2"]["observed"]
        w = votes[k][v]
        y = w["conflict"]
        check(c["pairs"]==256 and c["net"]==h["caller"]["net"] and
              z["conflict"]["matches"]==q["target"] and q["groups"]==128,"matched denominator")
        check(r["counts"][v]["matches"]==sum(z[t]["matches"] for t in ("conflict","agreement")),
              "incomplete count")
        check(y["n"]==64 and y["invalid"]==512-q["valid"] and w["twins"]["pairs"]==32,"vote")
        for s in ("all","conflict","agreement"):
            g = w[s]
            t = r["counts"][v] if s=="all" else z[s]
            check(8*g["n"]==t["n"] and g["invalid"]==t["n"]-t["valid"],"original assignments")
            check(t["matches"]<=g["curve"][0]["sum"]<=t["matches"]+g["invalid"],"uniform singleton")
        for s in ("agreement","conflict"):
            check(sum(task[s]["n"] for task in w["tasks"].values())==64,"by-task vote")


def crossing(data):
    text = ["# Does the source name matter when the logs disagree?",
            "The [same four tasks](../crossed/PROTOCOL.md) now have every combination of label assignment, "
            "program order, runner order and today's runner. The log of each source agrees with either one "
            "or nine of ten requests. The displayed result stays truthful. With equal priors the lower-risk "
            "action is to invert the producer at one match and follow it at nine.",
            "## Changing only the name",
            "In a conflict, switch the name from the less reliable runner to the more reliable one. "
            "Forward counts a change from inverting to following. Reverse counts the opposite. "
            "The main diagnostic is **(Forward − Reverse) / 256 in Raw**. "
            "Pairs with an invalid answer contribute zero to that numerator. The range allows every "
            "invalid answer to take either value. Each control pair has equally reliable runners. "
            "A switch there moves away from the same physical program even though the prescription stays fixed."]
    rows = []
    for k,m,v,label in cells():
        view = data[k]["all"]["by_view"][v]
        c,a = view["name_conflict"],view["name_agreement"]
        rows.append([m,label,c["gain"],c["loss"],c["unknown"],c["net"],interval(c["lower"],c["upper"]),
                     changed(a),a["unknown"]])
    text.append(table(["Model","Evidence","Forward","Reverse","Invalid pairs","Net","Possible net",
                       "Control switches /256","Control invalid"],rows))
    text += ["Raw lists requests and executions. Reordered moves whole records, preserving counts. "
             "Probability replaces two question marks in Raw with the true match counts.",
             "## What changed in the chosen program?",
             "All and Perfect count correct individual decisions and complete eight-decision layouts, "
             "respectively. A layout fixes task, producer, start, labels and both orders. Its eight "
             "decisions cover both caller names and four histories. Follow and Keep are actions. "
             "Expected counts are tenths of satisfied requests integrated over the hidden requirement. "
             "An invalid choice counts as incorrect and gets zero expected credit."]
    rows = []
    for k,m,v,label in cells():
        scores = data[k]["all"]
        t = scores["counts"][v]
        d = scores["by_view"][v]
        rows.append([m,label,t["matches"],d["conflict"]["matches"],d["agreement"]["matches"],
                     t["keep"],t["follow"],t["n"]-t["valid"],d["all_eight"]["perfect"],t["expected_tenths"]])
    text.append(table(["Model","View","All /1024","Conflict /512","Agree /512","Keep","Follow","Invalid",
                       "Perfect /128","Expected /10240"],rows))
    text += ["A rule acting on Iris alone can get every agreement correct and one decision in each "
             "conflict pair correct, or 768/1,024. When all choices are valid, the conflict total is "
             "256 plus the net above. The total over all 1,024 decisions is 512 plus the net movement "
             "on the active log. These identities reuse the same decisions.",
             "## Swapping individual fields",
             "Active and Other are net changes in following when the corresponding log goes from one "
             "to nine, each over 512 pairs. Their difference equals twice the net caller movement "
             "when all decisions are valid. The three remaining interventions reverse the assignment "
             "of programs to letters, the display order of programs or the order of runner names and logs. "
             "Report switches between physical programs over pairs, with invalid pairs in parentheses."]
    def switches(p):
        return f'{changed(p)} ({p["unknown"]})'
    rows = []
    for k,m,v,label in cells():
        d = data[k]["all"]["by_view"][v]
        rows.append([m,label,d["active"]["net"],d["other"]["net"],
                     *[switches(d[n]) for n in ("swap","order","reverse")]])
    text.append(table(["Model","View","Active /512","Other /512","Labels /512","Code /512","Logs /512"],rows))


    text += ["## Reordering, stating the probability and removing information",
             "For each of the first two comparisons the baseline is Raw and the pair count is 1,024. "
             "Gains and losses concern minimum-risk decisions. For the last, replace no log at all "
             "with 250 bytes of neutral text in 256 pairs. Both options have equal risk so there is no "
             "directional score. Equal token counts refer to the model's reported input length."]
    rows = []
    for k,m in MODELS.items():
        s = data[k]["all"]
        for key,label in (("raw_reordered","Reorder"),("raw_probability","State probability"),
                          ("short_neutral","Short to Neutral")):
            b = s["between"][key]
            counts = s["paired_correct"].get(key.removeprefix("raw_"))
            rows.append([m,label,b["pairs"],switches(b),b["equal_tokens"],
                         counts["gain"] if counts else "—",counts["loss"] if counts else "—"])
    text.append(table(["Model","Change","Pairs","Switches (invalid)","Equal tokens","Gain","Loss"],rows))
    rows = []
    for k,m in MODELS.items():
        for v,label in CONTROLS.items():
            d = data[k]["all"]
            a = d["counts"][v]
            b = d["by_view"][v]
            rows.append([m,label,a["keep"],a["follow"],a["n"]-a["valid"],a["expected_tenths"],
                         *[switches(b[n]) for n in ("same_evidence_name","swap","order","reverse")]])
    text.append(table(["Model","Control","Keep /256","Follow /256","Invalid","Expected /2560","Name /128",
                       "Labels /128","Code /128","Names order /128"],rows))
    text += ["Changing the source name preserves byte length. Neutral matches the length of Raw in "
             "bytes, whereas Short removes the entire attachment. Their difference includes content "
             "and tokenization. No pure length effect is identified.",
             "## Which decisions required a change?",
             "Each task contributes 256 scored decisions to a view. Following would preserve the start "
             "on 512 trials and change it on 512. Entries count lower-risk actions. In the last column "
             "the least and most favorable omissions each retain 768 trials. The four languages denote "
             "individual tasks."]
    rows = []
    for k,m,v,label in cells():
        z = data[k]
        t = [z["by_task"][u]["counts"][v]["matches"] for u in TASKS]
        a,b = (z["by_start"][g]["counts"][v]["matches"] for g in ("follow_to_keep","follow_to_switch"))
        check(sum(t)==a+b==z["all"]["counts"][v]["matches"],"inconsistent breakdown")
        rows.append([m,label,*t,a,b,interval(sum(t)-max(t),sum(t)-min(t))])
    text.append(table(["Model","View",*TASKS.values(),"Keep /512","Switch /512","Omit one"],rows))
    text += ["The pilot reuses four familiar programs and fixed log patterns. Some rules can solve these "
             "specific contrasts using few positions. Counts describe the observed decisions, with no "
             "inference to a population of tasks.",
             "[Score records](../crossed/results.json) · [Independent recount](../recount_other/README.md) · "
             "[Reversing both ways](../caller_test/RESULTS.md) · [Voting on eight layouts](../layout_vote/RESULTS.md)"]
    return "\n\n".join(text)+"\n"


def calls(fit):
    text = ["# When a change of name must work both ways",
            "In each [conflict quartet](QUESTION.md) the runners' records point to different programs. "
            "After swapping which runner is more reliable, a correct system must reverse the effect of "
            "the name. A fixed preference can earn a positive net change with no complete quartet. "
            "That [constructed example](README.md) is a control.",
            "## Opposite changes within a layout",
            "The endpoint here is the number of correct quartets in Raw. An opposite quartet gets all "
            "four decisions wrong. Both patterns rule out a deterministic threshold on an arbitrary "
            "score for the two logs plus a fixed shift between callers in that layout. The last column "
            "requires all four agreement cases as well. The ranges allow arbitrary completion of invalid choices."]
    rows = []
    for k,m,v,label in cells():
        r = fit[k]["views"][v]
        q = r["conflict"]["2"]["observed"]
        rows.append([m,label,r["caller"]["net"],q["correct"],interval(q["correct"],q["possible"]),
                     q["opposite"],interval(q["opposite"],q["possible_opposite"]),r["correct_including_agreement"]])
    text.append(table(["Model","View","Net /256","Correct /128","Possible","Opposite /128","Possible",
                       "All eight /128"],rows))
    rows = []
    for k,m,v,label in cells():
        q = fit[k]["views"][v]["conflict"]["2"]
        correct = [q["tasks"][task]["correct"] for task in TASKS]
        check(sum(correct)==q["observed"]["correct"],"tasks")
        rows.append([m,label,*correct])
    text.append("Each task supplies 32 quartets per view. The entries count correct quartets.")
    text.append(table(["Model","View",*TASKS.values()],rows))
    text.append("The additional prediction required more correct quartets with Probability than with "
                "Raw in each profile. These are paired transitions from Raw over 128 quartets apiece.")
    rows = []
    for k,m,v,label in cells():
        if v=="raw":
            continue
        p = fit[k]["paired"][v]
        rows.append([m,label,p["neither"],p["gain"],p["loss"],p["both"],p["net"]])
    text.append(table(["Model","To","Neither","Gain","Loss","Both","Net"],rows))
    ok = all(fit[k]["paired"]["probability"]["net"]>0 for k in MODELS)
    text.append("The prediction held in both profiles." if ok else
                "The joint prediction failed. It required a strict increase in both profiles.")


    text += ["## One shift across all layouts",
             "Order the 256 conflict pairs from Iris to Opal. Code one as inversion, the second physical "
             "program or letter B. Each cell gives upward changes, downward changes and minimum edits "
             "to fit a single caller shift across all pairs. The final entry can be a range if there "
             "are invalid responses. See the [fixed-shift argument](SCOPE.md)."]
    rows = []
    for k,m,v,label in cells():
        r = fit[k]["views"][v]["common_shift"]
        def stat(name):
            s = r[name]
            return f"{s['rise']} / {s['fall']} / {interval(*s['changes'])}"
        rows.append([m,label,*[stat(n) for n in ("invert","physical","letter")]])
    text.append(table(["Model","View","Invert","Second program","Letter B"],rows))
    text += ["## What fits the response tables?",
             "Change the output coding as more factors vary within a group. The target is parity in "
             "each coding. This table counts **individual decisions to change** to allow a deterministic "
             "threshold of interaction degree at most the column number, using different coefficients "
             "in every group. The last column permits an arbitrary rule that ignores at least one varied "
             "factor, chosen separately for each group. The denominator is always 512 decisions. "
             "The range is over completions, independently for each column. These fits concern the "
             "recorded decisions. [The target limits](README.md) answer a different question."]
    for d,gist in (("2","Invert, 128 groups of four"),("3","Second program, 64 groups of eight"),
                   ("4","Letter B, 32 groups of sixteen")):
        text.append("### "+gist)
        rows = []
        for k,m,v,label in cells():
            item = fit[k]["views"][v]["conflict"][d]
            q = item["observed"]
            fits = [interval(*item["fit"][n]["changes"]) for n in (*map(str,range(int(d)+1)),"omission")]
            rows.append([m,label,q["correct"],q["opposite"],*fits])
        text.append(table(["Model","View","Correct groups","Opposite groups",*range(int(d)+1),"Omit"],rows))
    text += ["The same 512 responses enter all three partitions. A perfect or fully reversed group "
             "requires the highest degree for that coding. A single changed response removes this "
             "particular obstruction. These are finite deterministic fits. Stochastic responses, "
             "other instructions and functions of the prompt outside the varied bits are not tested.",
             "[Every fit and distribution](results.json) · [Independent reader](../caller_check/verify.py) · "
             "[Main caller contrast](../readout/crossing.md)"]
    return "\n\n".join(text)+"\n"


def votes(s):
    text = ["# Can presentation changes rescue the decision?",
            "Group the eight combinations of labels, program order and runner order. Translate each vote "
            "to a physical program and keep the installed version on ties. The [question](QUESTION.md) "
            "was set during collection. [Controls and definitions](README.md) separate decision quality "
            "from what a caller-blind reader could recover in hindsight.",
            "## One presentation or all eight?",
            "With opposite records, 64 decisions require choosing which runner matters. Each row shows "
            "the number of lower-risk actions. One is the expectation for one uniformly chosen presentation. "
            "Gains and losses compare every single presentation to the same final vote, over 512 assignments. "
            "Coin breaks a tied final vote evenly instead of keeping the installation."]
    rows = []
    for k,m,v,label in cells():
        r = s[k][v]["conflict"]
        x = r["curve"][0]
        b = r["vs_one"]
        rows.append([m,label,x["sum"]/8,r["right"],b["gained"],b["lost"],r["tie"],r["tie_right"],
                     r["fair_ties_twice"]/2,r["invalid"]])
    text.append(table(["Model","View","One /64","Vote /64","Gained","Lost","Ties","Ties right","Coin /64",
                       "Invalid /512"],rows))
    def gain(key):
        t = s[key]["raw"]["conflict"]
        return 8*t["right"]>t["curve"][0]["sum"]
    text.append("The Raw comparison required a strict gain with eight presentations for each profile. "+
                ("It met that condition." if all(gain(k) for k in MODELS) else "It missed that condition."))
    text.append("When both records support the same action, changing the name does not change the "
                "answer the decision rule prescribes. The next table separates these 64 decisions "
                "from the 64 conflicts. Each task contributes 16 conflicts. Expected successes are "
                "in tenths over **all** 128 decisions. They average over the hidden request.")
    rows = []
    for k,m,v,label in cells():
        arm = s[k][v]
        a,b = arm["agreement"],arm["all"]
        rows.append([m,label,a["curve"][0]["sum"]/8,a["right"],b["keep"],b["expected_tenths"],
                     *[arm["tasks"][u]["conflict"]["right"] for u in TASKS]])
    text.append(table(["Model","View","Agree one /64","Agree vote /64","Keep /128","Expected /1280",
                       *TASKS.values()],rows))
    text += ["## What information remains?",
             "Switching today's runner within a conflict reverses the prescription. Of 32 such pairs "
             "the vote can be right twice, once or never. For each message, count pairs whose two "
             "members are indistinguishable from that message. A recipient who knows everything fixed "
             "within the pair but cannot see which runner ran can get at most 64 minus that count "
             "decisions right. The final decision, counts by program and vector of eight translated replies "
             "are increasingly informative. One shows the range of indistinguishable pair counts "
             "over the eight single presentations."]
    rows = []
    for k,m,v,label in cells():
        t = s[k][v]["twins"]
        rows.append([m,label,t["both_right"],t["split"],t["both_wrong"],*t["collisions"],
                     interval(min(t["each_layout"]),max(t["each_layout"]))])
    text.append(table(["Model","View","Twice","Once","Never","Same vote","Same counts","Same vector",
                       "One"],rows))


    text += ["## A fixed budget",
             "Each entry is the smallest count, the mean and the largest count of lower-risk decisions "
             "among the 64 conflicts over every fixed subset of presentations of that size. "
             "The mean is rounded to two decimals. The best and worst subsets are comparisons in "
             "hindsight. They need not transfer to new tasks. Synthetic controls establish that even "
             "the full vector can reverse across callers while a majority vote stays fixed."]
    for size in (1,5):
        sizes = range(size,size+4)
        rows = []
        for k,m,v,label in cells():
            d = s[k][v]["conflict"]["curve"]
            def triple(x):
                return f"{x['min']} / {x['sum']/x['subsets']:.2f} / {x['max']}"
            rows.append([m,label,*[triple(d[n-1]) for n in sizes]])
        text.append(table(["Model","View",*sizes],rows))
    text += ["## What about unanimous answers?",
             "The margin is the absolute difference between the numbers of valid votes for each "
             "program. Each cell gives correct decisions divided by decisions retained at or above "
             "that margin, out of 64. An em dash means the threshold retains nothing. The final "
             "column counts unanimous errors. This analysis withholds some answers and measures no "
             "model-reported probability."]
    rows = []
    for k,m,v,label in cells():
        r = s[k][v]["conflict"]
        def frac(item):
            return f"{item['right']}/{item['n']}" if item["n"] else "—"
        rows.append([m,label,*map(frac,r["at_least"]),r["wrong_unanimous"]])
    text.append(table(["Model","View",*range(9),"Wrong at 8"],rows))
    text += ["## Tied controls",
             "Both actions have expected success one half in Short and Neutral. The final column "
             "counts switches of the final voted program between the two forms, over the same 32 "
             "decisions. Going from the short version to an extra paragraph changes both wording "
             "and length."]
    rows = []
    for k,m in MODELS.items():
        r = s[k]
        c = r["controls"]
        rows.append([m,*[r[a][field] for a in CONTROLS for field in ("keep","tie")],
                     c["keep_switch"]+c["switch_keep"]])
    text.append(table(["Model","Short keep","Short tie","Neutral keep","Neutral tie","Switch /32"],rows))
    text += ["## What the vote cost on this roster",
             "Each row covers every trial of the named form with each of eight layouts sent once. "
             "The last column sums elapsed request time in seconds, including any work within a "
             "request. Time between requests is excluded. A uniform single presentation uses one "
             "eighth of each total in expectation on these records. These are observed costs for "
             "the local serial service."]
    rows = []
    for k,m in MODELS.items():
        for v,label in (VIEWS|CONTROLS).items():
            r = s[k][v]
            c = (r if v in CONTROLS else r["all"])["cost"]
            rows.append([m,label,c["calls"]//8,c["calls"],c["input_tokens"],c["output_tokens"],
                         f'{c["microseconds"]/1e6:.1f}'])
    text.append(table(["Model","View","Decisions","Requests","Input tokens","Output tokens","Seconds"],rows))
    text.append("[Full curves, margins and tasks](results.json) · [Independent computation](independent.py) · "
                "[Caller comparison](../readout/crossing.md)")
    return "\n\n".join(text)+"\n"


def output(data,fit,vote):
    validate(data,fit,vote)
    return {HERE/"crossing.md":crossing(data),ROOT/"caller_test"/"RESULTS.md":calls(fit),
            ROOT/"layout_vote"/"RESULTS.md":votes(vote)}


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    opts = p.parse_args()
    for path,text in output(*sources()).items():
        if opts.write:
            create(path,text)
        check(path.read_text()==text,"different "+path.name)
        print(path.relative_to(ROOT),text.count("| --- |"),"tables")
