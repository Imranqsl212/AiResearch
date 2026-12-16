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
