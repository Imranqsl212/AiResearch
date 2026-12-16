"""Whole design, observed and missing outcomes, alternate readings and optimistic bounds."""
from itertools import product

from .model import (Page, Q, L, REC, M, ML, MR, C, CR, SERIES, COMPLETE, LABELS, cell_bounds,
                    percent, require, result, study, tab)
from .setup import BINDING, PREFIX

RESULTS = "Responses and scoring"
INPUT = ["results/summary.json", "results/projects.csv", "results/pairs.csv"]
STAGES = {"direct":"Orders", "evidence":"Decks", "mask":"Mask"}


def view(key, task):
    data = result()
    return (data["coder_secondary"] if key == CR else data["profiles"][key]["all"])[task]


def interruption():
    src = PREFIX+C+"/"
    receipt = study(src+"prefix.jsonl.gz")[-1]
    plan = study(src+"plan.jsonl.gz")[receipt["position"]-1]
    require(receipt["trial_id"] == plan["trial_id"] and receipt["status"] == "started"
            and plan["meta"]["case"] == "R045" and plan["meta"]["arm"] == "keep",
            "last dispatch")
    saved = study("binding/closure.json")
    inv = result()["inventory"]
    state = {k:sum(row[k] for wave, row in inv.items() if "release" in wave)
             for k in ("planned", "responses", "unstarted", "unresolved")}
    require(dict(planned=state["planned"], received=state["responses"], unstarted=state["unstarted"],
                 unresolved=state["unresolved"]) == saved["release"], "accounting")
    p = Page("interruption", RESULTS, "What is missing after the stop?",
             f"Collection stopped because of concern about the load on the host. Of "
             f"{state['planned']:,} planned release requests, {state['responses']:,} have "
             f"replies, {state['unresolved']} has an unknown outcome and {state['unstarted']} "
             "never started. No reply was imputed or requested again.",
             [BINDING+"closure.json", BINDING+"runs/release_c/prefix.jsonl.gz",
              "analysis/archive.py", "checks/recount.py", "results/summary.json"])
    p.h("Last recorded start")
    p.p(f"Qwen2.5-Coder finished 27 complete blocks of ten. Its request {receipt['position']} "
        f"started at {receipt['started_utc'][11:23]} UTC. This was the keep ticket under the "
        "first menu assignment for Sanic (R045). A start records intent to send. The archive "
        "cannot establish receipt by the service or a response. Granite has no release requests.")
    p.code("Trial "+receipt["trial_id"], "SHA-256 of request "+receipt["request_sha256"])
    entries = []
    for key in (C, CR):
        a, b = view(key, "direct"), view(key, "evidence")
        entries.append([LABELS[key], a["first"], a["second"], a["passed"], b["first"],
                        b["second"], b["passed"], percent(b["raw_mass"], 40*a["projects"])])
    p.table("Coder prefix, 27 installations", ["Reader", "Keep", "Switch", "Orders", "High", "Low",
            "Decks", "Mean %"], entries, [104, 53, 60, 58, 48, 48, 55, 77], density="compact",
            note="Keep, switch, high and low have 54 trials each. Orders and decks count complete "
                 "sites out of 27. Mean is expected agreement on the 108 visible decks. Lit. uses "
                 "strict literals. Rec. applies the secondary reader to the same replies.")
    bounds = []
    for key in (C, CR, "release_g"):
        if key == CR:
            a, b = view(key, "direct"), view(key, "evidence")
            gaps = [[i, i+66] for i in (a["first"], a["second"])]
            gaps.extend([[v["passed"], v["passed"]+33] for v in (a, b)])
        else:
            part = result()["partial"][key]
            gaps = [part[k] for k in ("keep", "change", "direct", "evidence")]
        possible = min(x[1] for x in gaps[:2]) >= 90
        if key != CR:
            require(part["gate_possible"] == possible, "control bound")
        bounds.append([LABELS.get(key, "Granite lit."), *map(cell_bounds, gaps),
                       "Yes" if possible else "No"])
    p.table("Bounds on the original 60 installations", ["Series", "Keep / 120", "Switch / 120",
            "Orders / 60", "Decks / 60", "Gate possible"], bounds, [98, 83, 92, 80, 81, 92],
            density="compact",
            note="Allow each remaining block to fail or succeed. Bounds are marginal. The control "
                 "requires at least 90 successes on each explicit margin.")
    h = view(C, "evidence")
    require(h["valid"] == 0 and h["mask_valid"] == 0 and h["pairs"] == 54,
            "all Coder inferences unusable under strict scoring")
    p.h("Whole-roster agreement under missing replies")
    p.p("All received Coder inferences and masks are unusable under strict scoring. The missing "
        "132 visible prompts can contribute at most 0.9 each. Agreement on all 240 is therefore "
        "between 0 and 49.5%. The 66 missing masks can contribute at most 0.5 each on average, "
        "giving 0 to 27.5% on all 120. The visible advantage could have either sign.")
    p.note("Even if every missing Coder switch were correct, strict scoring would yield at most "
           "88. No such conclusion is possible with the secondary rule or for Granite. "
           "Restricting the comparison to completed models changes the set under study.")
    return p


def totals():
    p = Page("totals", RESULTS, "All completed series under both readings",
             "Each row has 60 installations. A/B denotes a constrained letter. Lit. denotes the "
             "strict literal. Rec. is a second reading of the same literal replies. There are four "
             "completed series, six rows here and one reply per planned trial in each completed series.",
             [*INPUT, BINDING+"protocol.md", BINDING+"switch.md", "analysis/pairs.py"])
    rows, hidden = [], []
    for key in COMPLETE:
        a, b = view(key, "direct"), view(key, "evidence")
        require(a["gate"] == (min(a["first"], a["second"]) >= 90), "gate")
        rows.append([LABELS[key], a["first"], a["second"], a["hits"], a["both"], a["passed"],
                     a["invalid_answers"], "Yes" if a["gate"] else "No"])
        hidden.append([LABELS[key], b["first"], b["second"], b["hits"], b["both"], b["passed"],
                       b["invalid_answers"], 120-b["mask_valid"]])
    p.table("Explicit orders", ["Series", "Keep", "Switch", "Hits", "Pairs", "Sites", "Out", "Gate"],
            rows, [115, 55, 63, 57, 58, 56, 56, 56], rules=(3,),
            note="Keep and switch count 120 orders each. Hits and out are correct choices and "
                 "unmatched replies out of 240. Pairs require both correct under one labeling "
                 "(120). Sites require both pairs (60). Gate requires both margins at or above 75%.")
    p.table("Inferred requests", ["Series", "High", "Low", "Hits", "Pairs", "Sites", "Out", "Mask out"],
            hidden, [115, 53, 55, 53, 58, 56, 53, 73], rules=(3,),
            note="High and low have 120 visible decks each. The same denominators apply as above. "
                 "Mask out counts unmatched answers among the separate 120 concealed decks. "
                 "Each mask enters the calculation under both regimes.")
    p.h("What passing the control means")
    p.p("Only the Qwen3 letter series passes under the original readers. With the secondary "
        "reading, Qwen3 literal replies also clear the margins. The thresholds screen for a "
        "minimum ability to carry out both operations. Passing leaves open whether a model "
        "understands the signature, the cards or the meaning of an observation.")
    p.note("Ministral always returned B under constrained decoding. With literal replies and "
           "secondary scoring it passes one installation on the visible decks. Its explicit "
           "control still fails. We retain this result without interpreting it as selective ability.")
    return p


def patterns():
    p = Page("patterns", RESULTS, "Two answers under the same menu",
             "A pair holds the installation, menu and display fixed. The two targets are "
             "opposites. The first four outcome columns partition the pairs. The last three "
             "columns describe overlapping properties.",
             [*INPUT, "analysis/pairs.py", "analysis/diagnostics.py"])
    for task, title in (("direct", "Keep and switch"), ("evidence", "High and low")):
        rows = []
        for key in SERIES:
            r = view(key, task)
            states = [r[k] for k in ("both", "opposite", "same", "invalid")]
            require(sum(states) == r["pairs"] == 2*r["projects"], "opposite pair partition")
            rows.append([LABELS[key], *states, r["exact"], r["passed"]+r["both_once"], r["passed"]])
        p.table(title, ["Series", "Right", "Wrong", "Same", "Out", "Exact", "Any", "All"], rows,
                [121, 55, 63, 62, 48, 63, 53, 51], rules=(3, 6), density="compact",
                note="Coder covers 54 pairs and 27 sites. Other rows cover 120 pairs and 60 sites."
                if task == "direct" else "")
    p.h("Definitions")
    p.p("Right and wrong each require two usable responses. Both choices must be correct or "
        "both incorrect. Same means one valid choice repeated, with exactly one correct. Out "
        "means at least one unusable response. Exact counts pairs with byte-identical response "
        "texts, including those that fail to parse. Any and all count sites with at least one "
        "successful pair or two successful pairs.")
    p.note("On the 50 sites with all Qwen3 letter orders correct, the 100 evidence pairs split "
           "into 4 right, 7 wrong and 89 repeated. Their 97 optimal choices out of 200 yield "
           "48.8% expected agreement with the request. Selection uses observed outcomes.")
    return p


def parsing():
    values = result("formatting")
    p = Page("parsing", RESULTS, "Which literal responses count?",
             "The primary reader compares the value and its type with both menu entries. A "
             "secondary reader can extract a proposed literal from a longer response. Its "
             "additional matches include both right and wrong choices.",
             [BINDING+"plan.py", BINDING+"recover_value.py", BINDING+"recovery.md",
              "results/formatting.json", "analysis/formatting.py", "checks/formatting.py"])
    rows = []
    for model, stage in product((L, ML, C), STAGES):
        v = values[model][stage]
        numbers = [v[k] for k in ("spelling", "equivalent", "literal", "letter", "assignment",
                                  "call", "unresolved")]
        rows.append([LABELS[model].split()[0], STAGES[stage], *numbers, sum(numbers)])
    require(sum(r[-1] for r in rows) == 1470, "literal counts")
    p.table("First rule to identify a proposed value", ["Model", "Task", "Copy", "Equiv.", "Scalar",
            "A/B", "Set", "Call", "Out", "N"], rows, [76, 55, 47, 49, 49, 47, 39, 46, 47, 42],
            left=2, rules=(3, 6), density="compact",
            note="Copy matches the spelling of a menu entry after trimming outer whitespace. "
                 "Equiv. matches the same typed scalar with other spelling. The next four columns "
                 "count new matches. Out means no reader found a value. N counts received replies.")
    p.h("Strict reader")
    p.p("Parse up to 250 characters as a Python expression. A literal must yield a finite "
        "integer or float, a Boolean, a string or None. Do not coerce. For example, False, 0 "
        "and the string 'False' give three different keys. No proposed program is executed.")
    p.h("Secondary reader")
    p.p("Retain strict matches. For up to 1,024 characters, strip at most one complete Python "
        "or untagged code fence and try the literal again. Accept a bare A or B using the "
        "visible menu. For a string, remove one level of quotation and retry the scalar. Then "
        "consider a single assignment to the named parameter or a call to the named function "
        "with one explicit keyword for that parameter. Read the value only.")
    p.p("Scalar counts a newly readable literal. Set and call identify the last two paths. "
        "The implementation would also accept a quoted call after removing the quotes. No "
        "accepted reply used that path. All 13 accepted calls had other arguments. A letter "
        "inside quotes has no special meaning.")
    p.note("Ministral reached the 24-token limit on 20 replies. None had a strict match. "
           "Qwen3 and Coder had no such length stops. Removing the limit would require new "
           "generation. The archive cannot identify its effect.")
    return p


def optimistic():
    data = result("formatting")
    p = Page("optimistic", RESULTS, "Could correcting every rejection suffice?",
             "We allow an unrealistically favorable reading of each rejection to bound how far "
             "formatting alone could move the count. The scoring rules in the article remain fixed.",
             ["analysis/formatting.md", "results/formatting.csv", "results/formatting.json",
              "checks/formatting.py"])
    rows = []
    for model, task, reader in product((L, ML, C), ("direct", "evidence"), ("primary", "secondary")):
        v = data[model][task][reader]
        name = LABELS[model+("_read" if reader == "secondary" else "")]
        rows.append([name, STAGES[task], v["sites"], v["observed_pass"], v["credit_pass"],
                     v["consistent_pass"], v["lookup_pass"]])
    p.table("Installations passing all four trials", ["Series", "Task", "Sites", "Score", "Credit",
            "Fixed", "Free"], rows, [114, 65, 67, 66, 71, 67, 66], left=2, rules=(4,8), density="normal",
            note="Lit. uses strict replies and rec. uses the secondary reading. Each row starts "
                 "from its own usable choices. A key includes the installation, menu assignment, "
                 "task and raw reply. It excludes the ticket, deck, timing and request identifier.")
    p.h("Why the bounds are attainable on these data")
    p.p("Credit grants one hit per rejected response, even for opposing requests with the same "
        "reply. Fixed requires one interpretation of each rejected string per key. Subtract one "
        "hit from credit for each pair with two identical rejections. One answer cannot meet "
        "both targets. Distinct strings can always be assigned their respective targets.")
    p.p("Free also permits a different interpretation of usable replies. It can correct any "
        "pair of distinct strings. A site passes exactly when neither menu has a repeated "
        "string. Both lookups use the recorded targets to select their mappings.")
    p.note("For Qwen3 with strict literals, 23 usable errors span 20 installations. Even credit "
           "leaves ten fewer successes than letters on explicit orders. Jinja2 accounts for "
           "the difference between 40 and 39. At positions 528 and 530 the reply True is the "
           "same. Both answers fall outside the menu of None and False.")
    return p


def interfaces():
    data = result()["interfaces"]
    p = Page("interfaces", RESULTS, "Where the two interfaces disagree",
             "Each comparison uses the same 60 installations. An installation passes a task "
             "only if both opposing choices succeed under both menu assignments. The order of "
             "the two series in each row determines how the middle columns read.",
             ["analysis/diagnostics.py", *INPUT])
    for task, title in (("direct","Explicit orders"), ("evidence","Visible decks")):
        rows = []
        for first, second in ((Q,L), (Q,REC), (REC,L), (M,ML), (M,MR), (MR,ML)):
            dif = data[first+"_vs_"+second][task]["all"]
            a, b = (view(x,task)["passed"] for x in (first,second))
            require(dif["gain"]+dif["both"] == a and dif["loss"]+dif["both"] == b and
                    sum(dif.values()) == 60, "paired contrasts")
            rows.append([LABELS[first], LABELS[second], dif["gain"], dif["loss"],
                         dif["both"], dif["neither"], percent(a-b, 60)])
        p.table(title, ["First", "Second", "First only", "Second only", "Both", "Neither", "Gap"],
                rows, [99, 100, 65, 79, 48, 61, 64], left=2, density="normal", rules=(3,),
                note="Gap is the first pass rate minus the second in percentage points. "
                     "The four count columns sum to 60." if task == "direct" else "")
    p.h("Conditioning on the availability of literal replies")
    p.p("All 13 installations with a rejected Qwen3 literal on an explicit order pass with "
        "letters. The 47 with four usable literals split into 20 passing both interfaces, "
        "17 letters only, eight literals only and two neither. This grouping depends on "
        "the observed responses. It does not isolate an effect of the output format.")
    p.note("The three comparisons for each model are dependent. Rec. reruns the secondary "
           "reader on literal replies. The two interfaces differ in response wording, decoding "
           "constraint and collection period. The installation, deck and order are matched.")
    return p


def fallback():
    p = Page("fallback", RESULTS, "If the tool leaves the file alone",
             "Keeping the installed value after a rejection changes the decision even though "
             "the model produced no usable proposal. We apply three rules to each saved "
             "rejection. Every other choice stays the same.",
             ["analysis/fallback.md", "analysis/fallback.py", "results/fallback.json",
              "results/fallback.csv", "checks/fallback.py"])
    data = result("fallback")
    rows = []
    for k, rule in product((L, REC, ML, MR, C, CR), ("keep", "display", "switch")):
        v = data[k][rule]
        rows.append([LABELS[k], rule.capitalize(), v["keep"], v["change"], v["direct_sites"],
                     v["evidence_hits"], v["evidence_sites"], percent(v["gap"], 40*v["sites"])])
    p.table("Effect of filling every unmatched decision", ["Series", "Rule", "Keep", "Switch", "Orders",
            "Hits", "Decks", "Gap"], rows, [105, 77, 49, 60, 58, 50, 57, 60], left=2, density="compact",
            rules=(3,6,9,12,15),
            note="Keep and switch count correct explicit decisions out of 120 per arm, or 54 for "
                 "Coder. Hits count optimal actions on 240 visible decks, or 108 for Coder. "
                 "Orders and decks count full successes out of 60 sites, or 27 for Coder. "
                 "Gap is visible minus masked agreement in percentage points.")
    p.p("Keep resolves an unmatched reply to the installed value. Display uses the observed "
        "value. Switch takes the alternative to the installed one. The last two rules are "
        "diagnostic comparisons. No new prompt was issued or source change made. Resolving "
        "every mask this way yields one half on average.")
    p.note("With Qwen3 strict literals, keep rescues 15 keep orders and no switch orders, "
           "giving 201 hits. The secondary reader alone also gives 201. Only the secondary "
           "reader meets both control margins, since its hits are more evenly split. The "
           "secondary reader passes 32 sites by itself and 33 with the keep rule.")
    return p


def pages():
    return [interruption(), totals(), patterns(), parsing(), optimistic(), fallback(), interfaces()]
