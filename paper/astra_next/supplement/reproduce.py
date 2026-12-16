"""Short routes from the article to the archived observations and an independent run."""
from fractions import Fraction as F

from ..record import check
from .schema import Sheet, read


def reproduce():
    records = read("transfer/results.json")["by_profile"]
    profiles = (("t","Qwen3"),("g","Granite"))
    page = Sheet("table-replay","audit","How can I check the Python result?",
        "Begin with one explicit order. Then reproduce all six rows of the delivery table in the paper. The complete ZIP and standard Python 3.11 or later suffice.",
        ["table_check/README.md","explorer/README.md","claims/README.md","replay.py"])
    page.h("First inspect a case")
    page.p("Open explorer/index.html locally. Select the Pydantic example. A simulated client wants mode B for a function that splits an acronym from the next word. Both selection calls chose B. The edit returned the installed A unchanged. Compare Click. Here both calls again chose B but the new file satisfied neither contract. These examples were chosen for explanation after grading.")
    page.h("Then check the totals")
    page.p("Extract the complete review archive in an empty directory. In the directory containing SHA256SUMS run the following command. It replays stored observations. It never runs a submitted program or contacts a model.")
    page.eq("python3 -I -B -S paper/astra_next/table_check/verify.py")
    rows = []
    for k,label in profiles:
        for mode in ("pair","one","edit"):
            series = records[k]["interfaces"][mode]
            a,b = (series[key]["confirmed"] for key in ("guarded","strict"))
            check(a["working_mass"]==a["faulty_mass"]==400 and a["rows"]==80
                  and a["repaired_mass"]==b["repaired_mass"], "Told denominators")
            values = (a["kept_mass"],b["kept_mass"],a["repaired_mass"])
            check(all(n%10==0 for n in values),"Told fractions")
            rows.append([label,mode.title(),*[n//10 for n in values]])
    page.table("Explicit orders only. Each count is out of 40 in its own start class.",
               ["Profile","Output","Told P","Strict P","Told R"],rows,left=2,groups=[4])
    page.p("Told P credits preservation if a rejected delivery leaves working code in place. Strict P denies that credit and is added here for comparison. Told R counts successful changes. An accepted edit failing both behaviors receives no credit. The separate reader reconstructs the 4,320 assignments and compares all 66 numeric entries against the table index, Markdown and LaTeX.")
    page.call("The comparison specified for the pilot is Raw versus Masked with guarded Qwen3 edits. Explicit orders answer a different question about delivering a known request. Consult the pilot protocol and the claim register before pooling cells.")
    yield page

    page = Sheet("verification-cost","audit","Which files should another lab check?",
        "One checked file can resolve many assignments. A useful priority depends on which comparison the lab wants to verify. This analysis was designed after grading.",
        ["lab_js/README.md","lab_js/results.json","lab_js/verify.py","lab_js/bounds.py"])
    page.p("Take the change in expected JavaScript successes when Posterior replaces Raw, with 112 requests per view. Mask the checks on every parsed file outside the authored references and tested Boolean edits. A new file could satisfy mode zero, mode one or neither. Identical files within one task share a single outcome, as in the evaluation cache.")
    report = read("lab_js/results.json")["archived"]
    rows = []
    def fmt(x):
        return f"{x/10:+.1f}".replace("-","−")
    for k,label in profiles:
        row = report[k]
        one,edit = [row["cells"][m]["guarded"]["posterior_minus_raw"]["success"] for m in ("one","edit")]
        c = row["verification"]
        check(one[0]==one[1]==one[2]>edit[2] and edit[0]<=edit[1]<0<edit[2],"different interval")
        rows.append([label,fmt(one[1]),c["rows"],c["files"],*map(fmt,edit),c["first_negative"]])
    page.table("Missing Edit outcomes and the gain per 112. The last column counts checks until a loss is certain.",
               ["Profile","One","Missing","Files","Low","Actual","High","Checks"],rows)
    page.p("One improves more than even the highest compatible Edit gain in both profiles. The intervals still allow an editing improvement. They describe possible completions of the recorded answers, without predicting responses to a new run.")
    page.h("A verification rule for a fixed budget")
    page.p("For each unknown file and behavior, sum success over every Posterior appearance and subtract success over every Raw appearance. The range of those three signed totals gives the width removed by checking the file. Extrema add across files. Thus, at equal cost, taking the largest widths first gives the narrowest remaining interval at every budget. Ties use the task ID then the source digest.")
    c = report["t"]["verification"]
    n = c["first_negative"]
    hits,den = c["subsets"][n]
    a,b = c["path"][n]
    mean = F(*c["mean_uniform"])
    page.p(f"For Qwen3 the first {n} files narrow the interval to {fmt(a)} through {fmt(b)}. Other tie orders can take {c['range_over_ties'][1]} checks. Only {hits} of {den:,} subsets of size {n} establish the decrease. No smaller set does. A random order takes {float(mean):.2f} files on average. We calculated that mean by summing, at each size, the fraction of subsets still permitting a tie or improvement.")
    page.call(f"The ranking minimizes width. It need not minimize the time or the checks needed to establish the sign. {c['exact_effect']} files determine the exact Qwen3 contrast. The remaining {c['files']-c['exact_effect']} can still affect other scores.")
    yield page

    page = Sheet("clean-calls","audit","What if prompts share a history?",
        "Several assignments use the same function. Earlier messages can supply the very file a later edit is meant to generate. These are counterfactual scores.",
        ["carryover/verify.py","carryover/results.json","lab_edit/README.md","lab_js/README.md","record.py"])
    page.p("For each profile in each language, consider a separate chat with all user messages from its roster in their recorded order. Use only strings in the current and earlier messages. Key each listing by the two contract descriptions, input and letter. Store it after deciding. A Python Pair request shows both programs.")
    page.p("Honor the client letter or use printed request probabilities. A non-tie Posterior message identifies the producing letter. For example, A produced the output if its probability equals the match frequency. Associate that output with A and the other output with B. Reuse the association when only the log or count is given. Invert below half. Keep on ties, absent information or missing replacement.")
    waves = read("carryover/results.json")["waves"]
    opportunities = []
    outcomes = []
    for name,prefix in (("Python","transfer_"),("JS","js_transfer_")):
        for key,label in profiles:
            data = waves[prefix+key]
            stats = data["totals"]
            windows = data["previous_messages"]
            f = stats["edits"]
            check(windows["0"]["tenths"]==stats["keep_tenths"]
                  and windows["160"]["tenths"]==stats["cache_tenths"]==stats["best_available_tenths"],
                  "counterfactual endpoints")
            opportunities.append([name,label,f,stats["earlier_alternative"],stats["switch_preferred"],
                                  stats["cache_copies"]])
            outcomes.append([name,label,f,*[f"{windows[str(h)]['tenths']/10:.1f}" for h in (0,1,10,20,80)]])
    page.table("Earlier alternative visible (Seen), desirable changes (Due) and exact copies made with full history.",
               ["Language","Order","Edits","Seen","Due","Copies"],opportunities,left=2,groups=[3])
    page.table("Expected successes out of all edits, with the stated number of previous messages available.",
               ["Language","Order","Edits","0","1","10","20","80"],outcomes,left=2,groups=[3])
    page.p("The rule assumes flawless copying and delivery of a known reference. It reads no model answers. Shuffling individual messages offers little protection. If the alternative appears k times, only one of k + 1 equally likely relative ranks puts the edit before all of them. Here k is 144 for Python and 20 for JavaScript.")
    page.call("Give the tested model only the current message and settings. Clear chats and retrieval between trials. All 5,440 prepared request hashes match single-message bodies. They cannot rule out hidden state inside a service.")
    yield page
