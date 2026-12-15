"""Observed repetitions, collision limits and the disputed client tests."""
from fractions import Fraction as F

from .schema import Sheet, read
from ..article.handoff import points
from ..article.pilot import MODEL
from ..record import check


def private():
    data = read("reissue/results.json")["profiles"]
    rules = read("global_read/results.json")
    p = Sheet("private-repeats", "histories", "What the new draws rule out",
              "Every reissued choice matched. The test rejects a narrow restriction on how much of the row can be inspected. It leaves simple global summaries available.",
              ["reissue/PROTOCOL.md", "reissue/results.json", "reissue_check/README.md",
               "global_read/README.md", "global_read/results.json"])
    rows, total = [], F(0)
    for k in ("g", "t"):
        a = data[k]
        rho = F(a["minimum_disagreement"])
        ub = (1-rho)**a["n"]
        check(F(a["all_match_bound"]) == ub and rho.denominator in (15, 21), "chance bound")
        total += ub
        rows.append([MODEL[k], 21 if k=="g" else 30, a["n"], a["distinct"], a["same_action"],
                     a["same_text"], f"{float(ub):.6f}"])
    p.table("Support and unique draws count histories. Match refers to the action. Exact requires identical text.",
            ["Profile","Support","Draws","Unique","Match","Exact","Upper bound"], rows)
    p.p("The last column bounds the chance of agreeing on every fresh draw under the restricted explanation. We froze both all-match tests before sampling. Coder received no new draws because constant choices fit its original blocks. No stopping, exclusion or replacement depended on an answer.")
    p.eq(f"Union bound = (20/21)^76 + (14/15)^54 = {float(total):.6f}")
    p.h("After the audit, fit a different kind of rule")
    p.p("Threshold the run of equal letters at the beginning of the active execution row and the count of its more frequent letter. Search 132 settings including constant answers. These rules need no code, request row or display. Allowing a summary of ten letters violates the tested access restriction.")
    rows = []
    for k in ("g", "t"):
        x = rules[k]
        a, n, t, yes, no = x["rule"]
        rows.append([MODEL[k], a*n, t, yes, no, x["raw_matches"], x["lower_risk"], x["repeats"]])
    p.table("Both conditions must hold. Fit and correct are out of 60 initial histories. Repeats count matches.",
            ["Profile","Prefix","Count ≥","Yes","No","Fit","Correct","Repeats"],rows,left=2)
    p.p("One setting per profile fits all choices. The same responses require five adaptive reads if no global information is available. One free bit, whether any letter appears at least seven times, brings the minimum residual depths down to three for Granite and four for Qwen3.")
    p.h("Do these exceptions help elsewhere?")
    p.p("Give the rule each other context’s most frequent answer for free. Return the opposite letter on the fitted trigger. Compare with always returning the most frequent answer. Across 15 blocks of 60, agreement with Granite falls from 837 to 811. Agreement with Qwen3 falls from 874 to 852.")
    p.call("This is a counterexample to a broad interpretation of the private test. Neither the trigger nor the context-specific response was predicted before collection.")
    yield p


def messages():
    data = read("mailbox_control/results.json")
    p = Sheet("reply-limit", "engineering", "What can be recovered from the reply?",
              "Fix the task, installation, producer and fair log. Change a single letter to request the other behavior. A tool gets only the reply and the part of the prompt that stays fixed.",
              ["mailbox_control/README.md", "mailbox_control/results.json", "article/handoff.py",
               "mechanical/README.md"])
    rows = []
    for k, name in MODEL.items():
        a = data[k]["confirmed"]["sensitivity"]["all"]
        c = a["counts"]
        r = data[k]["views"]["confirmed"]["replies"]
        rows.append([name, c["all_same"], c["same_only_when_told"], c.get("distinct",0),
                     *[r[mode]["constant"] for mode in ("edit","one","pair")]])
    p.table("Exact responses per 40 pairs. The first three categories partition the Edit observations.",
            ["Profile","A = B = ?","A = B only","A differs","Edit same","One same","Pair same"],rows)
    p.p("The neutral prompt has a question mark instead of A or B. In the middle category a reply distinguishes a binding order from no order while failing to distinguish A from B. All comparisons retain spaces and rejected source. For the bound we use only the 80 binding orders.")
    p.h("Sharp in-sample ceiling")
    p.p("A pair with two distinct answers can support both actions by memorization. A pair with the same answer can support only one. To meet a preservation constraint, satisfy all distinct pairs and use the smallest necessary number of identical pairs for preservation. Timing, row identifiers, the original letter and later messages cannot reach this decoder.")
    p.eq("Maximum repairs for at least k preservations = min(40, 80 − identical pairs − k)")
    rows = []
    for k, name in MODEL.items():
        a = data[k]["confirmed"]["sensitivity"]
        d = points(data[k])
        deleted = [q["one"]["unique"]["success_gap"] for t, q in a.items() if t != "all"]
        check(len(deleted) == 9 and min(deleted)>0, "owner omission")
        for rule, field in (("Guarded Edit","edit"), ("Edit limit at k","boundary"),
                            ("One + tool","one"), ("Client + tool","client")):
            u,v = d[field]
            rows.append([name, rule, u, v, u+v, d["maximum"]])
    p.table("k is the preservation count of One + tool. The last column limits Edit decoders alone.",
            ["Profile","Decision","Keep / 40","Repair / 40","Total / 80","Edit limit"],rows,left=2,groups=[5])
    p.p("The tool tries admissible defaults without being given the parameter. It acts on an unambiguous switch. After each single owner deletion the total advantage of One + tool over the bound is 4 to 7 for Qwen3 and 3 to 5 for Granite on the 64 or 72 remaining orders.")
    p.call("This post hoc limit applies to these fixed texts. Sharing the original order removes the restriction. The tool was developed on these tasks.")
    yield p

    prices = read("mailbox_control/prices.json")
    p = Sheet("reply-costs", "engineering", "When does the comparison reverse?",
              "Hold the forty pairs fixed. Let a damaged working start cost r times as much as a missed repair. One plus the tool uses the actual choices. An ideal Edit decoder may adjust its lookup table for every price.",
              ["mailbox_control/PRICES.md","mailbox_control/prices.json","mailbox_control/test_prices.py"])
    p.p("A pair with different Edit replies need cost nothing. A pair with identical replies must pay the cheaper error. Let c count these identical pairs, a the damaging switches by One plus the tool and b its missed repairs. It beats the Edit limit only in the open interval below. The interval is empty if a + b reaches c.")
    p.eq("a r + b < c min(r, 1)      exactly for      b / (c − a) < r < (c − b) / a      when a + b < c")
    rows = []
    for k, name in MODEL.items():
        z = prices[k]
        for key,label in (("all","Project"),("equal_owner","Owner")):
            a = z["costs"][key]
            rows.append([name,label,a["total"],a["collisions"],a["damage"],a["missed"],*a["wins"]])
    p.table("Weighted pairs. Equal owner weights halve each Pallets project's contribution. Endpoints are ties.",
            ["Profile","Weight","Pairs","c","a","b","Lower","Upper"],rows,left=2,groups=[3])
    low = max(F(z["common_interval"][0]) for z in prices.values())
    high = min(F(z["common_interval"][1]) for z in prices.values())
    p.p(f"Intersect both weightings and all nine single-owner deletions for both profiles. The common interval is {low} < r < {high}. At equal prices, all 36 two-owner deletions preserve each advantage. For each profile one of 84 three-owner deletions gives a tie. These are subsets of the same pilot.")
    p.h("Allow different losses on each order")
    p.p("Let both costs vary independently in [1, K] in each context. The loss difference for one context is concave in its two weights. Its minimum occurs at a corner of this square. The four corner values are affine in K and meet at one. Take the smallest slope context by context and sum.")
    rows = []
    for k, name in MODEL.items():
        a = prices[k]["heterogeneity"]
        b = prices[k]["exceptions"]
        rows.append([name,a["gap_at_one"],a["slope"],a["tie_at"],
                     len(b["edit_cannot_reproduce_one_action"]),len(b["one_action_cannot_reproduce_edit"])])
    p.table("Gap is the minimum Edit loss minus actual tool loss at K = 1. Only One and Only Edit count pairs out of 40 where just that interface varies. We use the One action and literal Edit text.",
            ["Profile","Gap","Slope","Tie at K","Only One","Only Edit"],rows)
    p.p("In the two reverse cases for Qwen3, One repeats its choice. Edit varies between KEEP and a faulty function in U09, and changes only the wrapping of a docstring in U10. Both differences count in favor of the ideal decoder.")
    p.call("These are sensitivity analyses on recorded decisions. A new price in the prompt could change the decisions themselves.")
    yield p

    p = Sheet("hidden-order", "engineering", "When the client does not answer",
              "The score here is expected mass. A decoder knows the task context and evidence format but cannot inspect the varying history, count or probabilities within that format.",
              ["mailbox_control/study.py", "mailbox_control/results.json", "transfer/results.json",
               "mechanical/controls.json"])
    p.p("For one fixed context, partition five histories by the exact response string. For each class sum the probability mass on the installation and on the alternative. A decoder seeing only the common fields and that string can achieve at most the larger sum. A retrospective table can attain it, including by using incidental differences in whitespace.")
    p.eq("Best total = sum over distinct (context, response) of max(installed mass, other mass)")
    rows = []
    for k, name in MODEL.items():
        for view in ("raw","count","posterior"):
            a = data[k]["views"][view]
            def score(x):
                return x["kept"]+x["repaired"]
            tab = a["replies"]["edit"]
            check(a["per_endpoint"] == 1000, "expected mass")
            rows.append([name, view.title(), tab["constant"], score(a["guarded_edit"]), tab["ceiling"],
                         *[score(a["policies"][j]["unique"]) for j in ("one","likely")]])
    p.table("Flat counts contexts with identical Edit text across all five histories, out of 40. Other scores use 2,000 tenths of expected assignments.",
            ["Model","View","Flat","Edit","Limit","One + tool","Rule + tool"],rows,left=2,groups=[4])
    p.p("Edit is the deployed answer under guarded grading. Limit is the ideal decoder of the Edit text. One + tool applies an unambiguous default change when the separately elicited choice requests a switch. Rule + tool uses the more likely behavior given the history and the runner model, retaining the installation at a tie.")
    p.h("When the tool helps")
    p.p("With an explicit posterior, One + tool exceeds the Edit limit by 44 and 48 tenths for Qwen3 and Granite. In Raw, it falls 20 tenths short or ties. The contrast depends on what is supplied. Rule + tool has access to the changing evidence, so the bound need not apply to it.")
    p.p("For an independent check, enumerate all 52 partitions of five histories and every binary decoder on their classes. The maximum over decoders equals the sum of the larger masses. No model response is required for that arithmetic check.")
    p.call("These are maximum scores on existing groups. An unseen reply has no fitted action. A repeat sample could produce new groups and a different limit.")
    yield p

    x = read("file_audit/counts.json")
    rec = read("file_audit/recovery.json")
    p = Sheet("file-exceptions","engineering","Do weaker checks uncover any repairs?",
              "Reconstruction used the archived responses, independent predictions of input behavior and test receipts. Every field of all 1,440 original edit records agreed.",
              ["file_audit/README.md", "file_audit/counts.json", "file_audit/recovery.json",
               "file_audit/verify.py", "file_audit/recover.py"])
    rows = []
    for k, name in MODEL.items():
        q = x[k]["kinds"]
        cell = [q.get(t, 0) for t in ("keep", "same", "cosmetic", "logic", "syntax", "context")]
        check(sum(cell)==720, "partition")
        rows.append([name,*cell])
    p.table("Each response enters one column. Same uses installed imports. The last two columns are rejections.",
            ["Profile","KEEP","Same","Format or docs","Logic","Syntax","Imports"],rows)
    rows = []
    for label, metric in (("Displayed input","delivered_shown"), ("Default calls","delivered_defaults"),
                          ("Original tests","delivered_primary"), ("Independent","delivered_independent"),
                          ("Joint","delivered_joint")):
        cells=[]
        for k in MODEL:
            a = x[k]["outcomes"][metric]
            check(a.get("switch",0)==0, "switched")
            cells.extend([a["start"],a["neither"]])
        rows.append([label,*cells])
    p.table("Guarded results per 720. Neither indicates failure on both targets. The other target had zero matches throughout.",
            ["Client checks","Qwen3 old","Neither","Granite old","Neither"],rows)
    p.h("The exception that passes the source criterion")
    switches = [x[k]["outcomes"]["upstream"]["switch"] for k in MODEL]
    check(switches==[24,36],"source exceptions")
    p.p("In Python-Markdown, 24 Qwen3 and 36 Granite replies are compatible with only the opposite reference on the selected project tests. Every one raises ValueError on the displayed string None. Each triggers 17 exceptions in 63 calls. The reference already fails the Boolean parsing test. Our compatibility criterion permits this failure.")
    p.h("An exception that changes the default")
    entry, = rec["programs"].values()
    check(len(rec["salvaged"]) == 36 and entry["integration"]["failed_tests"] == 1, "recovery")
    p.p("One more-itertools reply appears 36 times. Its partial import omits one comparison function. Retaining the installed imports and recovering the body gives the other default in 29 of 29 calls. But the new body reverses the flag. It passes only 14 of 26 original and four of eight independent explicit calls. The only selected project test fails as well.")
    p.call("We executed this one recovered body separately. Recovery cannot explain the absence of full repairs. Syntax errors remain errors under the import-only change.")
    yield p
