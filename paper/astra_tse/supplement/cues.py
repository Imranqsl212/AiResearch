"""Two archival pages on varying both the source of the display and its likelihood."""
from .model import Page, require, result

SECTION = "Earlier studies"
PROFILES = (("transfer_t","Python","Qwen3"),("transfer_g","Python","Granite"),
            ("js_transfer_t","JS","Qwen3"),("js_transfer_g","JS","Granite"))


def comparisons():
    data = result("cues")
    p = Page("earlier-cues", SECTION, "What if the prompt gives the probabilities?",
             "Two earlier studies changed both the diagnostic output and its sampling rate. "
             "We revisited their original single-source choices after seeing the release results. "
             "They provide examples of sensitivity to the presentation of evidence.",
             ["analysis/cues.md","reference/cues.jsonl.gz","analysis/cues.py","results/cues.csv",
              "results/cues.json","checks/cues.py"])
    p.p("Each prompt gave one implementation, two possible behaviors and a diagnostic call. "
        "Its output identifies the behavior that ran. A log gives requested and executed "
        "labels for two runners. Only the named runner matters. At one match in ten choose "
        "the opposite behavior. At nine choose the one that ran. Four versus six is a "
        "weaker contrast. Count adds the number of matches. Prob. also gives both "
        "request probabilities, so choosing the more likely label suffices.")
    rows = []
    for wave,lang,model in PROFILES:
        for n in ([1,4] if lang=="Python" else [1]):
            for key,label in (("raw","Log"),("count","Count"),("posterior","Prob.")):
                name = key+"_"+str(n)
                if name not in data[wave]["views"]:
                    require(lang=="JS" and key=="count","missing cue view")
                    continue
                t = data[wave]["views"][name]
                rows.append([lang,model,f"{n}, {10-n}",label,t["pairs"],t["right"],
                             t["wrong"],t["output_pairs"],t["constant"],t["optimal"]])
    p.table("Two ways to change the optimal answer",
            ["Panel","Model","Cards","Form","N","Deck","Rev.","Output","Const.","All 4"],
            rows,[57,65,45,57,39,47,42,58,60,46],left=4,rules=(3,6,9,12,14),density="compact",
            note="Cards gives matches out of ten. Deck counts correct pairs with fixed output and "
                 "opposite rates. Rev. counts pairs answered in the wrong direction. Output counts "
                 "correct pairs with fixed rate and different outputs. Each pair column is out of N. "
                 "Const. and All 4 count constant and fully optimal choices on four prompts, out of N/2.")
    p.p("A complete success needs both rates and both outputs for the same installed task. "
        "The optimal choices occupy opposite corners for each behavior. The primary release "
        "study instead keeps one display and changes the labels. Its four-way score answers "
        "a different question.")
    p.note("We saw complete successes only when the probabilities were given. A rule can use the "
           "probability field without identifying the output producer or interpreting code.")
    return p


def limits():
    data = result("cues")
    p = Page("earlier-contrast", SECTION, "Does the comparison hold across projects?",
             "The Python pilot used ten functions from ten projects. The JavaScript study used "
             "14 authored adapters around seven dependencies. We retained all 2,000 selections "
             "from the interface that showed only the installed source.",
             ["analysis/cues.md","checks/extract_cues.py","checks/cues.py","results/cues.json",
              "reference/MODELS.md"])
    rows, contrasts = [],[]
    for wave,lang,model in PROFILES:
        c = data[wave]["controls"]
        rows.append([lang,model,c["choices"],c.get("ties",0),
                     f'{c["keep_right"]}/{c["keep"]}', f'{c["change_right"]}/{c["change"]}'])
        for n in ([1,4] if lang=="Python" else [1]):
            t = data[wave]["changes"]["raw_"+str(n)]
            d = t["pairs"]
            u = t["units"]
            contrasts.append([lang,model,f"{n}, {10-n}",d["total"],d["gained"],d["lost"],
                              f'{d["omission_min"]} to {d["omission_max"]}',
                              f'{u["omission_min"]} to {u["omission_max"]}'])
    p.table("Explicit requests in the earlier panels",
            ["Panel","Profile","Choices","Ties","Keep","Switch"],rows,
            [90,99,82,65,90,90],left=2,density="compact",rules=(2,),
            note="The total includes all presentations. Ties include masked prompts. Keep and "
                 "Switch count correct answers to explicit orders. JavaScript has only one order "
                 "per fixed installation and output. No row reaches 75% on both margins.")
    p.table("From the log to the two probabilities",
            ["Panel","Profile","Rates","N","Gained","Lost","Omit, pairs","Omit, all"],
            contrasts,[69,74,46,36,62,49,94,86],left=3,density="compact",rules=(2,4,5),
            note="N counts matched rate pairs. Gained and Lost count changes in pair success. "
                 "Omit gives the range of net changes in counts after omitting one project or "
                 "dependency at a time, for pairs and complete four-prompt units respectively.")
    p.p("Removing any one project leaves a positive change in correct pairs in all six "
        "comparisons. At four versus six matches, Granite still solves no complete unit. "
        "Six correct pairs need not include two from the same installation.")
    p.p("Within each rate pair, the input token count was equal. At the same rate and output, "
        "the count version used two additional tokens and the probability version used four "
        "additional tokens relative to the log, despite equal byte lengths.")
    p.p("Sequence equality and choice equality can diverge. In the Qwen3 JavaScript log "
        "condition the two replies were byte-identical in 51 of 56 rate pairs. All 56 pairs "
        "gave the same parsed choice. The JSON object can contain different whitespace.")
    p.note("These studies preceded the release collection. The tasks, response schema, "
           "available information and generation budgets differ. They cannot identify the "
           "effect that giving probabilities would have on a release prompt. They give no "
           "additional control-passing release model.")
    return p


def pages():
    return [comparisons(),limits()]
