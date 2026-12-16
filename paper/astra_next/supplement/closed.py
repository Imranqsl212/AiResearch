"""Partial implementation orders, source coverage and realized resource counts."""
import gzip
import json
from ..record import ROOT, check
from .schema import Sheet, read


def instructions():
    d = json.loads(gzip.decompress((ROOT/"wording/results.json.gz").read_bytes()))
    check(d["status"]=="partial","instruction status")
    p = Sheet("instructions","requests","Does spelling out the change help?",
              "Both profiles finished the same five of ten projects. The comparison concerns separate implementation tickets with no history, example output or feedback.",
              ["wording/PROTOCOL.md","wording/results.json.gz","retirement/decision.json",
               "retirement/score.py","wording_audit/audit.py"])
    p.h("Three changes to the final instruction")
    p.p("Read the digits in order. A one repeats the target behavior in words instead of a letter, requires replacement even on a working start, or explicitly permits changing defaults while honoring explicit arguments. Every cell combines the three clauses. The original ticket is 000. The primary descriptive contrast was Qwen3 repair in 111 against 000.")
    rows = []
    for prof,label in (("t","Qwen3"),("g","Granite")):
        f = d["profiles"][prof]
        check(f["drift"]["same_text"]==f["drift"]["observed"]==20,"ticket repeats")
        a = f["results"]["all"]
        for metric,term in (("repair","repair"),("preserve","keep")):
            for policy in ("guarded","strict"):
                v = a[metric][policy]["cells"]
                check(all(c["observed"]==c["missing"]==10 for c in v.values()),"missing plans")
                rows.append([label,term,policy,*[v[k]["passed"] for k in sorted(v)]])
    p.table("Passed orders among ten observed in each cell",
            ["Model","Goal","Scoring",*[format(i,"03b") for i in range(8)]],rows,left=3,groups=[2,4,6])
    p.p("Each model answered 160/320 assignments. Neither reached the length limit. All 20 repeated baseline replies per model exactly matched their earlier tickets. These differ from the 40 change orders per profile in the principal Python comparison. When a replacement is required, KEEP is invalid. The guard retains the installation after invalid replies.")
    p.h("What remains unknown")
    p.p("An external request ended collection after the fifth paired project, before inspection of either set of answers. Add zero through ten successes to any cell for its full twenty orders. In the ten observed repair pairs, Qwen3 gained one and lost none. Granite gained three and lost none. The respective full net counts lie in [−9,11] and [−7,13].")
    p.call("For guarded preservation Qwen3 lost three and Granite lost none. Neither gained. The full net bounds are [−13,7] and [−10,10]. No direction is established for all ten projects.")
    yield p


def account():
    f = read("retirement/final.json")
    p = Sheet("close","audit","What actually ran?",
              "The 51 local assignment lists include conditional studies. Only the 29 complete lists and two observed prefixes supply measured usage.",
              ["retirement/final.json","wording/final.json","disposition/series.md",
               "release_defaults/README.md","release_defaults/counts.json"])
    rows = []
    for k,label in (("q","Coder"),("g","Granite"),("t","Qwen3"),("all","Total")):
        c = f["combined"] if k=="all" else f["combined_by_profile"][k]
        rows.append([label,*[f"{c[z]:,}" for z in
                              ("assigned","received","no_record","input_tokens","output_tokens")]])
    p.table("Local assignment and token counts",
            ["Profile","Assigned","Replies","Unissued","Input","Output"],rows,groups=[3])
    p.p("No dispatch is unresolved. Service counters use different tokenizers. The sum of client waiting times is %.3f seconds. This omits design, grading and analysis. These totals exclude historical services, the research assistants and standalone replication examples." % (c["client_us"]/1e6))
    p.p("The first 37 lists closed with 31,078 replies and 7,960 unissued assignments. After 320 implementation tickets, an external request ended the collection. Another 320 tickets and 10,382 assignments in five later diagnostics were withdrawn. All schedules and observed prefixes remain available.")
    p.h("An independent denominator for the default editor")
    s = read("release_defaults/counts.json")
    m = s["metrics"]
    p.p("For 96 chosen distributions take the highest eligible numeric release before 2020, 2023 and 2026. Compare adjacent snapshots, retaining 147 eligible comparisons in 79 packages. Parse 234 distinct source archives without installation. Of 8,471 selected modules, 39 were unreadable.")
    p.table("Publicly spelled top-level function comparisons",
            ["Condition","Function pairs","Packages"],
            [[label,f"{m[key]['functions']:,}",m[key]["packages"]] for key,label in (
                ("common","Same file and name"),("aligned","Matched signature"),
                ("comparable","Comparable scalar defaults"),("changes","Changed scalar default"),
                ("forward_any","At least one forward proposal"),("forward_full","Forward syntax matched"))])
    p.call("None of the 30 changed parameters required a Boolean flip or base exchange. The editor could not reach any target even with perfect selection. Its accuracy when an eligible edit exists remains unknown. Syntax alone cannot establish behavior.")
    yield p

def checks():
    data = read("referee_checks/history.json")
    p = Sheet("nine","audit","Nine histories behind eighteen sets",
              "The strict V2 restriction holds both the request and display fixed. Table 1 conditions on assignment patterns. These retrospective checks vary that choice.",
              ["referee_checks/history.py","referee_checks/history.json","referee_checks/README.md"])
    p.p("For each history sum C9 + O1 − C1 − O9 over both assignments, scoring producer choices as one. Multiply the total by 100/18. Columns name replicates of configparser, decimal, statistics and textwrap.")
    groups = data["same_request_and_display"]
    rows, intervals = [], []
    for name,r in groups.items():
        nums = r["joint_numerator_by_api_replicate_start_target"]
        check(r["sets"]==18 and len(nums)==9,"joint histories")
        rows.append([name.replace("_"," "), *nums.values(),sum(nums.values())])
        first,second = r["api_and_pattern"],r["api_only"]
        check((first["ordered_draws"],second["ordered_draws"])==(4,6912),"ordered draws")
        intervals.append([name.replace("_"," "),f'{r["estimate_pp"]:+.1f}',
                          *(f'[{a:+.1f}, {b:+.1f}]' for a,b in
                            (first["interval95_pp"],second["interval95_pp"]))])
    p.table("Contributions to the signed numerator, by history",
            ["Setting","cfg1","cfg10","cfg15","dec4","st5","st6","st8","st15","txt14","Sum"],rows)
    p.p("Seven singletons and one pair yield four ordered whole-history resamples. Keeping only interface sizes 3, 1, 4 and 1 gives 27 × 256 = 6,912. We used the first values reaching 2.5% and 97.5% cumulative mass.")
    p.table("Conditional 95% intervals in percentage points",
            ["Setting","Estimate","Interface and pattern","Interface only"],intervals)
    p.h("How much can a fixed rule score without the rows?")
    p.p("Delete the indicated rows, retaining every other prompt byte. Use one action per distinct remaining text. Its control terms cancel either way. Maximizing separately for each text attains the upper bound, minimizing the lower.")
    short = [data["drop_requested_and_executed"],data["drop_executed"]]
    p.table("Rows removed for both runners, same 128 sets",
            ["Removed","Texts","Minimum","Maximum"],
            [[name,x["residual_prompts"],x["min_numerator"],x["max_numerator"]]
             for name,x in zip(("Requests and executions","Executions"),short)])
    p.call("Singleton strata can give narrow intervals. Bounds for fixed rules do not measure behavior on new trials.")
    yield p

    d = read("referee_checks/edit.json")
    p = Sheet("directions","audit","Which change was requested?",
              "We split Python order pairs by starting letter and source. Each pair includes a keep and a change order. These comparisons are retrospective.",
              ["referee_checks/edit.py","referee_checks/edit.json","mechanical/controls.json",
               "ticket_audit/results.json","referee_checks/README.md"])
    rows,js = [],[]
    for k,model in (("t","Qwen3"),("g","Granite")):
        z = d[k]["python"]
        for group,label in (("A","A to B"),("B","B to A"),("release","Releases"),("default","Defaults")):
            c = z[group]
            rows.append([model,label,c["n"],c["one_changed"],c["tool_kept"],c["tool_changed"],
                         c["tool_total"],c["ceiling"],f'{c["surplus"]:+d}'])
        for a in "AB":
            c,f = (d[k]["javascript"][a+"_"+i] for i in ("one","edit"))
            js.append([model,a,c["raw"],c["posterior"],f["raw"],f["posterior"]])
    p.table("One counts correct change selections. Keep, fix and sum count tool deliveries",
            ["Model","Split","Pairs","One","Keep","Fix","Sum","Limit","Gain"],rows,
            left=2,groups=[3,5,7],compact=True)
    p.p("Gain compares the sum with the limit from Edit and fixed context. Each model’s two partitions cover the same 40 pairs. Neither release task offers a qualifying tool change. Within project, direction fixes both letter and operation.")
    p.h("Which letter minimizes expected loss on adapters?")
    p.table("Lower-risk decisions per 56 JavaScript assignments, with fallback",
            ["Model","Target","One raw","One post.","Edit raw","Edit post."],js,left=2,groups=[3])
    p.p("Posterior adds counts and probabilities. The One gain concentrates on B. A letter effect would require switching labels at fixed operation.")
    p.h("Always asking under the Standard offer")
    q,g = [d[k]["always_ask"] for k in "tg"]
    check(all(v["perfect_net"]>0>v["delivered_net"] for r in (q,g) for v in r["by_project"].values()),
          "fixed ask signs")
    p.p("Against the matched coin, always asking saves 9.120 points with perfect changes but loses 16.360 for Qwen3 and 15.632 for Granite with the files. Signs hold on all ten projects. With no repairs, gross savings cannot exceed 100 × 0.8 × 0.25 = 20, the price.")
    p.call("Among immediate decisions, choosing the less costly action with perfect changes costs 30 points on average. Beating the matched coin alone does not establish a reason to ask.")
    yield p
