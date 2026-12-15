"""Closed history-panel accounting, with the design and later cuts labeled separately."""
from ..readout.panel import LABELS, ORDER, VIEWS, COUNTS
from .schema import Sheet, read


def histories():
    data = read("readout/panel.json")
    rec = read("recount_panel/results.json")["profiles"]
    swaps = read("transpositions/results.json")
    fits = read("shortcuts/panel.json")

    def each():
        for k, name in LABELS.items():
            for tag, label in VIEWS.items():
                yield name, label, data[k]["views"][tag]

    p = Sheet("panel", "histories", "How much did a closer call change?",
              "A 60-row test held the display fixed. Even the highest agreement in any one of the 144 model, prompt and context combinations was 36 of 60.",
              ["PANEL.md", "panel.json", "readout/panel.json", "recount_panel/results.json"])
    p.p("All 11,040 assignments produced valid choices. Coder is Qwen2.5-Coder 1.5B, Granite is Granite 4.0 Micro and Qwen3 is 4B Instruct 2507. Raw shows both implementations and the logs. Map replaces code with a dictionary of printed outputs. Flags retains the code but supplies agreement indicators. Sixteen contexts cross four tasks with two installations and two producers.")
    p.table("Choices per profile and view, 960 decisions in 16 blocks",
            ["Profile", "View", "Agree", "Follow 4", "Follow 6", "Retain", "Pick A", "Flat", "Best"],
            [[m, a, *[z[x] for x in ("agree", "at4", "at6", "keep", "choose_a", "constant", "max_block")]]
             for m,a,z in each()], left=2, groups=(4,7))
    p.p("Follow 4 and Follow 6 are out of 480 each. Retain and Pick A are out of 960. Flat counts blocks with a constant choice. Best gives the largest block agreement. Blindly following in every case and keeping every installation both yield 480/960. The table includes 8,640 choices. Separate controls and reissues account for 2,400 other deliveries.")
    p.eq("Expected successes in tenths = 4 × 960 + 2 × agreements.")
    p.p("A policy match has .6 probability of satisfying the request. A mismatch has .4. No hidden targets were drawn. On Raw the expected numerators in table order are 4,800, 4,814 and 4,804 out of 9,600. Using all 16 contexts, a best four-query rule reaches 5,120. The ideal rule reaches 5,760.")
    p.call("The Raw agreement count is the prospective outcome. Map can remove the need to evaluate code while changing the instructions, length and other visible cues. These format contrasts cannot isolate a mechanism.")
    yield p

    p = Sheet("contexts", "histories", "Where did the seven extra matches come from?",
              "Granite exceeded the within-context constant policy by seven decisions on Raw. Three tasks contributed positively and one negatively.",
              ["readout/panel.json", "recount_panel/results.json", "panel_score.py", "PANEL.md"])
    p.table("Policy matches out of 240 per task, 480 per start relation and 720 retained",
            ["Model", "View", "Py", "JS", "Go", "Java", "Change", "Keep", "Drop one"],
            [[m, a, *[z["by_task"][t] for t in ORDER], z["edit"], z["hold"],
              f'{min(z["omissions"].values())}–{max(z["omissions"].values())}'] for m,a,z in each()],
            left=2, groups=(4,7), compact=True)
    p.p("Each language represents one task. Py accumulates values, JS parses duplicate headers, Go formats CSV and Java splits text into chunks. Change and Keep condition on whether following the display would replace or retain the installation. The last column drops each task in turn.")
    p.table("Exact complements in Raw, 480 pairs per profile",
            ["Model", "Both right", "Both wrong", "Constant", "Fixed fit", "Adaptive fit"],
            [[m, z["gains"], z["losses"], 480-z["gains"]-z["losses"], z["fixed4"], z["adaptive4"]]
             for m,a,z in each() if a == "Raw"])
    p.p("Each four-match log has a six-match partner that reverses every executed label. A constant response gets one right. Only a change from inverting to following gets both right. The reverse gets both wrong. The difference is exactly agreement less 480.")
    p.call("Fit counts the fewest mistakes in reproducing 960 observed choices from four positions. Each context can have its own deterministic rule. A positive minimum rules out a perfect deterministic fit under those restrictions. It can also arise through variation between evaluations.")
    yield p

    p = Sheet("producer", "histories", "What if the producer is easy to see?",
              "With the output dictionary, Qwen3 identified the producer on 16 of 16 direct questions. Its 195 changed decisions all moved toward that producer.",
              ["recount_panel/results.json", "readout/panel.py", "readout/panel.json"])
    rows = []
    for k, name in LABELS.items():
        for tag, label in (("both", "Code"), ("map", "Map")):
            c = rec["panel_"+k]["controls"][tag]
            rows.append([name, label, c["recognition"]["correct"],
                         *[c[v][n]["follow"] for v in ("current", "other") for n in ("1","9")],
                         str(c["difference_of_changes"]["numerator"]).replace("-", "−"),
                         *[", ".join(str(c[v][n]["follow"]) for n in COUNTS) for v in ("tally", "chance")]])
    p.table("Recognition and following, 16 decisions per cell or list entry",
            ["Profile", "View", "Find", "C1", "C9", "O1", "O9", "D", "Tally", "Probability"],
            rows, left=2, groups=(3,5), compact=True)
    p.p("Find counts correct producer identifications. C varies the current runner while the other remains at five. O varies the other runner with current at five. D is the numerator C9−C1+O1−O9. Tally and Probability show how often the producer was chosen at one, four, five, six and nine agreements. Each entry is a separate set of 16 choices.")
    rows = []
    for k, name in LABELS.items():
        for tag in ("map", "flags"):
            z = data[k]["matched"][tag]
            rows.append([name, VIEWS[tag], z["toward"], z["away"], z["up"], z["down"],
                         str(z["up"]-z["down"]).replace("-","−")])
    p.table("After readout, pair each Raw response with the same history in another view",
            ["Profile", "To", "Toward", "Away", "Corrected", "Spoiled", "Net /960"], rows,
            left=2, groups=(3,5))
    p.p("Toward and Away refer to following the display. Corrected and Spoiled track the optimal decision. Each row compares 960 matched pairs. A change can count toward the producer and still spoil a decision when the record has four matches.")
    p.call("For Qwen3, presenting the dictionary corrected 97 and spoiled 98. Correctly naming who printed a value leaves the question of whether a client wants it unresolved.")
    yield p

    p = Sheet("swap", "histories", "What if only two letters move?",
              "The same 960 Raw responses per profile also allow a narrower check. Exchange two different executed labels, keeping the total number of each letter fixed.",
              ["transpositions/README.md", "transpositions/results.json", "transposition_audit/verify.py"])
    rows = []
    for key, label in (("swap","All swaps"), ("boundary","Fix ends"), ("adjacent","Fix pairs"),
                       ("run","Fix runs"), ("disjoint","Disjoint")):
        z = [swaps[k]["both"][key]["all"] for k in LABELS]
        rows.append([label, z[0]["n"], z[0]["unique_endpoints"],
                     *(f'{a["gain"]} / {a["loss"]}' for a in z)])
    p.table("From four to six, moves toward / away from the producer",
            ["Restriction", "Pairs", "Prompts", "Coder", "Granite", "Qwen3"], rows, groups=(5,))
    p.p("Each request string has five A and five B positions. Every pair of positions differs on exactly two edges connecting a four to a six, and 25 position pairs allow a swap. Thus 50 swaps per context qualify. Two edges can reuse an endpoint. This analysis was specified during collection after one profile had closed and before any results were inspected.")
    p.h("What the restrictions preserve")
    p.p("Fix ends also keeps the first and last executed letters. Fix pairs further preserves the counts of AA, AB, BA and BB neighbors. Fix runs adds the unordered lengths of maximal runs with their letters. A deterministic response that depends only on these summaries and the fixed context cannot change on the respective pairs.")
    p.p("Disjoint uses Fix pairs without the run restriction. A maximum matching selects 152 edges with no reused decision. A vertex cover of the same size certifies maximal cardinality. Enumeration across 331,776 combinations of maximum matchings gives a net of zero for Coder, one or two for Granite and one for Qwen3.")
    p.call("The number of eligible changes falls with each restriction. A surviving switch can also reflect position, another unmeasured feature or repeated evaluation noise. The 800 pairs reweight existing responses. They supply no extra projects.")
    yield p

    p = Sheet("fitting", "histories", "Which simple rules fit the responses?",
              "A feature can predict what a model chose and still fail to identify the better action. Here the labels for fitting are the model’s own Raw choices.",
              ["shortcuts/README.md", "shortcuts/census.json", "shortcuts/panel.json", "shortcuts/verify.py"])
    rows = []
    for key, title in (("positions_0", "Constant"), ("positions_4", "Four fixed positions"),
                       ("histogram_0", "A count"), ("histogram_4", "A count and four positions"),
                       ("bigrams", "Adjacent counts"), ("runs", "Adjacent counts and runs"),
                       ("agreements", "Agreement count")):
        z = [fits[k]["total"][key] for k in LABELS]
        rows.append([title, z[0]["policy_ceiling"], *(f'{v["fit_errors"]} / {v["held_errors"]}' for v in z)])
    p.table("Best policy score and imitation errors, fitted / held out, each of 960",
            ["Visible information", "Ceiling", "Coder", "Granite", "Qwen3"], rows)
    p.p("For each context, choose columns and majority actions within cells. For held-out predictions, hash each complementary pair of histories and deal sorted pairs to five folds in turn. Train on four folds. An unseen cell or tie predicts the installation. Column ties use the smallest bit mask. The fitted column uses all histories in the block. The input token count was constant within each block. The tokens themselves could vary.")
    p.h("The histogram can interact with individual bits")
    p.p("Let X contain all agreements and R the positions requesting A. With five of each request letter and h executions of A, |X| = 5−h + 2|R intersect X|. Enumerating all 252 request strings gives the best policy scores below when h is provided.")
    p.table("Maximum policy score per 60 with a free executed A count",
            ["Request set", "Strings", "Count only", "Fixed four", "Adaptive four", "Five"],
            [["Contains a block", 180, 30, 52, 56, 60], ["No block", 72, 30, 48, 56, 60]])
    p.call("Greater flexibility reduces training errors but can cost dearly on unseen cells. These folds reuse the same APIs. They give no test of transfer to new projects.")
    yield p

    tests = read("noise_floor/results.json")["profiles"]
    p = Sheet("repeats","histories","Can exact repeats hide variation?",
              "Every profile repeated the same text in 224 out of 224 comparisons. Only 64 pairs per profile came from the 960 primary Raw choices.",
              ["noise_floor/README.md","noise_floor/results.json","noise_floor/construct.py","noise_floor/certificates.json"])
    p.p("The repeat set has four preselected indices per context in each of three views, plus 32 fair controls. Fit each function to the recorded response vector again. This time constrain every selected repeat to match. A context can have its own function. The distance to the nearest adaptive four-position rule stays unchanged.")
    p.table("Fewest imitation errors in 960 Raw choices, original / constrained",
            ["Profile", "Fixed four", "Adaptive four", "Selected changes"],
            [[name, f"{f} / {fc}", f"{a} / {ac}", "0 / 64"]
             for k,name in LABELS.items() for f,fc,a,ac in [tests[k]["totals"]["code"]]])
    p.h("A constructed example after readout")
    p.p("In canonical order the four selected histories begin with 11, 00, 01 and 10. A table using those two bits can therefore reproduce any four labels. Choose one column below uniformly per call. Read two more bits and flip the base answer when the corresponding entry is one, indexed by 00, 01, 10, 11. All positions start at one.")
    p.table("Flip masks by prefix and two further positions",
            ["Prefix", "5 and 6", "5 and 7", "6 and 7", "6 and 9"],
            [["00","0100","0110","1110","1000"], ["01","0001","0110","1101","0100"],
             ["10","1000","0110","1011","0010"], ["11","0010","0110","0111","0001"]], compact=True)
    p.p("On each repeated row none of the four columns flips the result. On every other row exactly two columns flip it. Thus a fresh answer is deterministic on all 64 repeated rows and a fair coin on all 896 others.")
    p.call("Under independent binary draws from a stable law for each prompt, the chance of disagreement is at most one half. This construction reaches 448/960 on average while guaranteeing agreement on the selected repeats. It would fit the near-constant observed choices poorly.")
    yield p

    p = Sheet("game","histories","Where should a repeat audit look?",
              "Once the original answers are fixed, a future sample can test whether a randomized four-position rule could keep producing those same choices.",
              ["noise_floor/verify.py","noise_floor/certificates.json","reissue/PROTOCOL.md","reissue/design.py"])
    p.p("Let y be the vector of observed decisions for a profile, including errors. Choose weights on the rows and minimize the weight of disagreement with y over adaptive depth-four trees. Call this minimum t. Its maximum over weights gives the strongest guaranteed discrepancy on a fresh draw. The tree can depend on context, so a weighted average over contexts cannot beat the single best one.")
    p.h("Two exact certificates")
    p.p("For a lower bound, assign mass to histories. Find the least disagreement over all allowed trees by splitting cells on every possible next position. For the converse, mix trees so that every history has error probability at most the same value. Any distribution over histories then has a tree with at most that much error. The two certificates coincide in all ten Raw contexts with positive distance. The other 38 admit exact fits.")
    p.table("Guaranteed disagreement and draws for an all-match event of at most 1/40",
            ["Profile", "Uniform", "Best context", "Maximum t", "Draws"],
            [["Coder","0 / 960","None","0","No finite count"],
             ["Granite","9 / 960","Go, start 0, producer 0","1 / 21",76],
             ["Qwen3","6 / 960","Go, start 0, producer 1","2 / 30",54]], left=1)
    p.p("Draw privately with replacement. Permit knowledge of y, the distribution and all past events, plus fresh randomness independent of the coming draw. On every round the conditional probability of a match is at most 1−t. Multiplying these bounds gives at most (1−t) to the power m for all m matches. The sum of the two bounds is below .05.")
    p.call("This conditional test requires fresh outcomes. Choosing rows from the earlier data does not create new observations. A full prompt lookup, global statistic or average read budget falls outside the tested class. Matching a bad decision still counts as a match.")
    yield p
