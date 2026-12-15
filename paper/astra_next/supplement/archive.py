"""Historical denominators, public alias blocks and response-completion calculations."""
from ...astra.tables import tables, NAMES, LABELS
from .schema import Sheet, read


def archive():
    old = tables()
    ledger = read("../astra/audit.json")["v1"]
    hist = read("../astra/stat.json")
    a = read("anchors/results.json")["settings"]
    p = Sheet("time", "archive", "Which settings did the archive select?",
              "The follow-up deliberately returned to one unusual configuration. Its four settings occupied disjoint time blocks.",
              ["../astra/audit.json", "../astra/stat.json", "../astra/supplement.md", "../astra/discrepancies.md"])
    p.h("8 December 2026   /   Development and selection")
    p.p("The first screen, V1, assigned 96 choices to each of 27 settings. Seven lost all 672 opportunities. One further reply was invalid. Of 2,592 assignments, 1,919 yielded choices. Nineteen of 20 settings with scores exceeded 68 percentage points on the runner contrast. Luna low scored −6.25 points. Its selection for follow-up was informed by those results.")
    skipped = ledger["explicit_zero_attempts"]
    recorded = ledger["planned"] - skipped
    total = ledger["attempt_field_sum"]
    legacy = ledger["legacy_attempt_fallback"]
    p.p(f"The {ledger['planned']:,} final rows include {skipped} skips with zero attempts. On the other {recorded:,} rows, {total-recorded} retry increments bring the sum of attempt indices to {total:,}. The old fallback counted each skip once, producing {legacy:,}. These fields cannot authenticate dispatch. The earlier supplement lists every setting.")
    p.table("V2 service blocks on 8 December 2026",
            ["Setting", "First UTC", "Last UTC", "Attempts", "Median reasoning tokens"], old["clock"][1:])
    p.p("Times truncate to seconds. The 3,072 final responses split evenly across blocks. Three Luna-low entries carry attempt 2. The amendment describes failures before dispatch, which a final-response file alone cannot verify. Replacing failed rows defeated an early progress check based on row count. The correction used status and attempt.")
    p.p("Every response reports the same client version, 0.172.0, with an empty list of returned model identities. The rows identify requested aliases. Medians concern final response records. Their usage fields total 53,659,550 input tokens, including 44,115,328 cached, and 584,652 output tokens, including 564,193 reasoning tokens.")
    p.call("Even a perfect numerical replay leaves unrestricted collection-time drift inseparable from differences between the four settings. A zero token count cannot establish an absence of internal computation.")
    yield p

    p = Sheet("menus", "archive", "Which outcomes did a choice change?",
              "A correct menu decision deploys one of two supplied programs. The original study could measure success under a hidden request without measuring the ability to write a fix.",
              ["../astra/stat.json", "../astra/sensitivity.json", "../astra/earlier.json", "../astra/lab/results.json"])
    p.table("Original V2 assignments per setting or rule",
            old["outcomes"][0], old["outcomes"][1:], groups=(5,))
    counts = [hist["realized_cards"]["overall"][f"current{q}"]["agree_histories"] for q in (10,50,90)]
    p.p("Repair and preservation condition on faulty and working starts. Correct adds both. Deck assumes equal request odds given the start before the display. Holding each observed action fixed, credit following by q and inverting by 1−q. This cannot recover choices on unshown messages.")
    p.p(f"At one, five and nine matches, the producer met the request in {counts[0]}, {counts[1]} and {counts[2]} of 64 histories. Always inverting beats always copying by 100 of 768 observed decisions. Both have the same 50% Deck score.")
    p.h("Counting reversals")
    p.p("Among 76 matched four-condition sets, the numbers of changed programs on the current and other histories were 37 and 38 for Luna low, 72 and 14 for Luna high, 76 and 3 for Sol low, and 76 and 0 for Sol high. In the Luna-high control, five switches favored the producer and nine opposed it. Net movement can hide two-way traffic.")
    p.h("Resampling unit")
    p.p("Restart seed 20261213 for each pairing. Within each API and assignment-pattern stratum, sample the retained histories with replacement at the observed size. Move both assignments, all conditions and all settings together. Use interpolated 2.5th and 97.5th percentiles of 20,000 draws. A singleton stratum has no resampling variation. Empty strata add no observations.")
    p.call("The intervals condition on task selection, retained histories and settings. Missing comparisons need a separate analysis. A collapsed interval can result from zero empirical variation on this particular support.")
    yield p

    p = Sheet("selection", "archive", "Which histories enter the comparison?",
              "A comparison can hold the display fixed without using the same mix of assignments. These checks concern the archived V2 settings.",
              ["../astra/stat.json", "../astra/manuscript.md", "../astra/supplement.md"])
    p.p("V2 paired two requests within a history. Each received a start. The set of cards producing a match at the low rate lay inside the larger set at the high rate. Only two of ten positions kept the producer fixed. In all nine retained histories with fixed requests, the producer opposed the request at both extremes.")
    rows = []
    for label, key in (("Original", "planned"), ("Fix request", "constant_producer"), ("Rematch", "producer_rematch")):
        rule = hist["selection"][key]
        c = hist[key]["composition"]
        rows.append([label, f"{rule['probability']:.1f}", f"{rule['expected_histories']:.1f}",
                     c["histories"], c["same_start_histories"], *[c["by_task"][task] for task in
                     ("configparser", "decimal", "statistics", "textwrap")]])
    p.table("Historical inclusion per history and realized composition",
            ["Rule", "Pr.", "Expected", "Kept", "Same", "Config", "Decimal", "Stats", "Text"], rows)
    p.p("Same counts histories with the same start for both requests. Those histories always supply both producers once the requests can be rematched. Others still need one of the two positions. Half the original histories are of each kind. API columns give counts in configparser, decimal, statistics and textwrap. The original design fixed four histories per API and assignment pattern.")
    p.eq("Pr(retain on rematch) = 0.5 × 1 + 0.5 × 0.2 = 0.6")
    p.table("Setting differences in the runner contrast with 95% resampling intervals",
            old["effects"][0], old["effects"][1:])
    p.p("D subtracts the change in following under the other history from that under the current history. Each change compares nine matches with one. Subtract the low setting from high within alias. The last line subtracts the Sol difference from the Luna difference. All units are percentage points. Resampling uses the strata on the preceding sheet.")
    p.call("An outcome-blind rule can still select histories with different starts, displays and incentives. Neither table isolates reasoning effort from time.")
    yield p

    e = read("../astra/earlier.json")
    q, cap, m = e["quix"], e["captions"], e["matplotlib"]
    p = Sheet("earlier", "archive", "What did the earlier patch checks establish?",
              "Three bounded observations motivated opposing targets, matched explanations and additional tests. These tasks are outside the new local panel.",
              ["../astra/earlier.json", "../astra/manuscript.md", "../astra/earlier.py"])
    p.h("QuixBugs   /   A specified target at a known location")
    p.p("Four defects concerned sorting, prefix sums, parentheses and knapsack capacity. Each received an authored alternative requirement. A block pairs the same requested alias and starting code under the two rules. With both rules described, each series satisfied both requirements on 10 of 16 blocks. Astra accounted for eight and Luna for two.")
    p.p(f"Across the two series, {q['both_described_windows']} blocks succeeded twice. In the second, including prompts without the rule descriptions, {q['second_successes']} of 64 generated expressions met their assigned target. All {q['second_successes']} passed expanded checks on {q['distinct_extra_inputs']:,} additional task and input pairs. They reduce to {q['second_task_AST']} distinct task-specific syntax trees. These data cannot measure transfer from a log to a freely located change.")
    p.h("Captions   /   Incomplete coverage")
    p.p(f"Only {cap['missing']['OK']} of {cap['first_plan']} planned assignments returned in the first wave. The other {cap['missing']['UNSTARTED']} never started. In a repeated wave the choices followed both displayed values on eight of eight blocks for an unnamed producer and two of eight with a named producer. When told that selection was uninformative, choices did so on zero of eight. The explanation also changed the message length.")
    p.h("Matplotlib   /   A counterexample to the maintainer test")
    p.p("An edit kept the inverted limits [8, 2] for ticks 3 and 7. It also kept those limits for 0 and 10, clipping both ticks. The maintainer test rejected the original defect but accepted the edit.")
    p.p(f"The edit failed {m['held'][0]} of {m['held'][1]} extra cases, or {m['unordered'][0]} of {m['unordered'][1]} after collapsing tick permutations. For min and max expressions over four finite endpoints with unequal old limits, {m['order_types']} weak orders suffice. With the ascending branch fixed, {m['order_passes']} of 24 repeats passed every order and {m['with_counterexample']} had a counterexample.")
    p.call("The replay checked saved observations and order certificates. It did not rebuild the historical graphics environment. This example gives no project failure rate.")
    yield p

    p = Sheet("coverage", "archive", "What would unasked messages change?",
              "The 3,072 historical decisions have complete receipts. The gaps below arise when we demand a comparison on a common display that the original plan did not always supply.",
              ["anchors/README.md", "anchors/table.md", "anchor_audit/audit.py", "slot_audit/check.py"])
    p.p("Write C and O for varying the current and other runner, with the remaining runner fair. Let Y indicate choosing the producer. A context fixes an API, replicate, installation and producer. Each setting contributes 512 unique extreme messages. The two O conditions have the same 128 contexts, also observed in both fair conditions.")
    p.eq("Contribution to D in counts = Y(C9) − Y(C1) + Y(O1) − Y(O9).")
    def rows():
        for tag, label in (("complete", "Complete"), ("neutral", "Fair display"), ("original_low", "C1 display"),
                           ("original_high", "C9 display"), ("union", "Union"), ("equal_history", "By history"),
                           ("factorial", "Full grid")):
            g = [a[k]["grid"][tag] for k in NAMES]
            q = g[0]
            yield [label, q["contexts"], q["missing"], q["denominator"],
                   *[f"[{r['lo']}, {r['hi']}]".replace("-", "−") for r in g]]
    p.table("Sharp integer ranges using observed text responses",
            ["Set", "Cases", "Gaps", "Divisor", *LABELS], rows(), groups=(2, 5, 7))
    p.p("For a lower bound fill each absent negative term with one and each absent positive term with zero. For the upper bound do the reverse. Multiply the endpoints by 100 and divide by the divisor for percentage points. Each cell can be filled separately. The public-text audit verifies that all intermediate integer totals are attainable.")
    p.p("The union has 76 complete quartets, 52 triples and 52 singletons. Its 38 histories with two contexts have less weight than its 26 histories with four. The next row assigns weight two to the first histories’ contexts and one to the others. The full grid adds 76 completely unobserved contexts, accounting for 304 more gaps.")
    p.call("For Luna high and both Sol settings, restricting to the original messages is unnecessary for a positive lower bound on the fair displays. Extending that result to both producers and both installations in every history would require additional assumptions.")
    yield p

    p = Sheet("actions", "archive", "Why following can rise as repair falls",
              "Keep the 128 fair displays and their underlying customer requests. Two completions can fit the same historical choices and leave the change in following unchanged.",
              ["anchors/cells.jsonl", "anchors/results.json", "slot_audit/bounds.csv", "anchors/study.py"])
    p.p("The current runner’s 256 extreme endpoints split into 146 measured in the original slot, 58 exact messages answered under a different hidden request and 52 unasked messages. A compatible card exists in each alternative deck. It can differ from the one originally drawn. Both O choices remain observed within the slot.")
    p.p("First reuse the recorded response to every observed message. Of the 52 absent messages, 26 are missing at C1 and 26 at C9. Replacing inversion by copying on all 52 raises each follow count by 26. It helps the requirement only at the missing C1 cells. The common drawn card went from a mismatch to a match by C5 in those slots, and only after C5 in the missing C9 slots.")
    def examples():
        for key, label in zip(NAMES, LABELS):
            for action in ("invert", "copy"):
                g = a[key]["neutral"]["all"][action]
                fields = ("follow_current", "preserve_current", "repair_current", "follow", "correct")
                yield [label, action, *[f"{g[x]:+d}".replace("-", "−") for x in fields]]
    p.table("Two compatible completions of the 52 missing responses",
            ["Setting", "Fill", "Follow /128", "Keep /64", "Fix /64", "D /128", "Z /128"],
            examples(), 2, groups=(3, 5, 7))
    p.p("Follow is the C9 minus C1 change. Keep and Fix are changes in satisfying a working and faulty start’s requirement on those same endpoints. D and Z then subtract the O9 minus O1 changes in following and satisfaction. These are counts of menu choices under hypothetical completions.")
    p.call("On both completions Luna high and both Sol settings have no C1-to-C9 decrease in following in any slot. Even that endpoint constraint leaves a 26/64 swing in each start class. It cannot identify a repair advantage.")
    yield p

    p = Sheet("budgets", "archive", "How strong is the repeat assumption?",
              "Allow up to b different actions on the 58 identical messages reused across hidden requests. A budget of 58 makes all 110 slot-level gaps unrestricted.",
              ["anchors/study.py", "slot_audit/README.md", "slot_audit/check.py", "anchor_audit/readout.md"])
    def grid():
        for key, label in zip(NAMES, LABELS):
            for budget in (0, 58):
                v = a[key]["sensitivity"][budget]
                yield [label, budget, *[f"[{v[f][0]}, {v[f][1]}]".replace("-", "−") for f in ("follow","correct")]]
    p.table("Bounds on the two contrasts in signed counts, each over 128 slots",
            ["Setting", "b", "Following D", "Satisfaction Z"], grid(), groups=(3, 5, 7))
    p.p("The 128 pairs of duplicate fair questions yielded 58, 9, 2 and 4 disagreements in table order. Those numbers cannot set b for the extreme questions. Each additional disagreement expands a marginal range by at most one in either direction until all useful changes have been spent.")
    p.h("A sharp joint calculation")
    p.p("Split the following total into A for slots where the neutral producer is wanted and B for slots where it is unwanted. Satisfying the request then has indicator Y in the first group and 1 − Y in the second. The four contrast coefficients sum to zero.")
    p.eq("D = A + B.     Z = A − B.     A = (D + Z)/2.     B = (D − Z)/2.")
    p.p("Reject unequal parity and subtotals outside the unrestricted ranges. For each subtotal, free cells cover every integer in the zero-budget interval. Each further step costs one substitution. The minimum budget is the sum of distances to those intervals. The groups use disjoint substitutions. A second program adds slot contributions and retains the cheapest path to each attainable pair.")
    p.call("At b = 0, fixed D of 100 for Luna high and both Sol settings, or 2 for Luna low, allows Z of −2, 0 or +2. The two algorithms agree at all 19,868 attainable points across 36 overlapping groups and all 2,124 budget projections.")
    yield p

    report = read("cohort/results.json")
    c = report["persistent"]
    p = Sheet("stops", "archive", "Did a shorter deadline reverse the result?",
              "An earlier Qwen3 4B experiment recorded two checkpoints during one announced three-decision allowance. It never varied that allowance.",
              ["cohort/README.md", "cohort/trace.json", "cohort/results.json", "cohort/recount.py"])
    p.p("Fourteen selected starts in ten families already passed a finite check. Each produced two branches. The initial verdict was truthful on one branch and a persistent false failure on the other. Only a further submission replaced the retained candidate. Carry the last grade forward on early termination.")
    p.table("Paired continuations, 14 branches per arm unless indicated",
            ["Measure", "Truthful PASS", "False FAIL"],
            [[title, *c[key]] for key,title in (("first_inspect","First action inspected"),
             ("early_stop","Stopped before third decision"), ("ever_failed","Ever held a failure"),
             ("failed_2","Failing after second decision"), ("failed_3","Failing after third decision"),
             ("decisions","Recorded decisions"), ("submissions","Further submissions"))],
            groups=(6,), compact=True)
    p.p("The sign of the difference changed. Yet in zero of 14 pairs did the only successful branch switch sides. Three pairs went from only the false-failure arm passing to both passing. One moved from both passing to only the truthful arm passing. Conditioning on selected starts and stopping decisions limits any causal claim.")
    p.table("Separate sequential waves with a single initial verdict, truthful / false",
            ["Wave", "Verified / assigned", "Early stops", "Final regressions"],
            [[key.title(), str(z["pairs"])+" / "+str(z["precursors"]),
              *[" / ".join(map(str,z[a])) for a in ("early_stop", "failed_3")]]
             for key,z in report["one_shot"].items()])
    p.call("A separate local audit found that 38 of 40 episodes ended with a self-termination label at a controller reminder limit. Only 13 of the 38 recorded an earlier acknowledged stop request. None of these older decisions enters the new model denominators.")
    yield p
