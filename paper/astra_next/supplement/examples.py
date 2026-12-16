"""Tie examples and boundary checks to the actual submitted material."""
from ..record import check
from .schema import Sheet,read


def examples():
    base = read("extra_checks/material.json")
    examples = read("extra_checks/example_returns.json")
    effects = read("extra_checks/impact.json")
    grid = read("independent/boundaries.json")["totals"]
    check(grid["existing"]==dict(pairs=646,original_refused=1) and
          grid["grid"]==dict(pairs=12953,original_mismatch=830,original_values=130),"label audit")
    check(base["totals"]["grid_pairs"]==28064 and base["totals"]["batch_events"]==0 and
          base["totals"]["file_types"]==dict(exact=20,docstring=15,same_syntax=3,other_syntax=4),"files")
    p = Sheet("examples","engineering","Can a working file give a wrong example?",
              "One file says [1, −1, 2] is sorted. The submitted function answers False. It still passes the tests.",
              ["extra_checks/READERS.md","extra_checks/example_returns.json","extra_checks/impact.json",
               "independent/EDGE-RESULTS.md","extra_checks/STORAGE.md"])
    rows = []
    for study,name in (("transfer","Edit"),("clarify","Ticket")):
        for k,model in (("t","Qwen3"),("g","Granite")):
            key = study+"_"+k
            a = base["by_wave"][key]
            b = examples["by_wave"][key]
            check(a["accepted"]==b["accepted"],"inconsistent passes")
            rows.append([name+" "+model,a["assigned"],a["accepted"],a["exact"],
                         b["exposures"]["with_examples"],len(b["trials"])])
    p.table("Deliveries. A pass matches either mode. Exact includes KEEP and exact reference copies.",
            ["Sample","Assigned","Pass","Exact","Examples","Errors"],rows)
    e = examples["other"]
    check([e[x] for x in ("files","affected","wrong_output","syntax","wrong_expression")]==[22,11,6,2,3]
          and not examples["reference"]["affected"],"scripted errors")
    p.p("Examples and Errors count passing replies with prompts and those with at least one new problem, respectively. Among 22 distinct passing files differing from both references, six give a wrong result in an example and five lose a call. Two of those five contain syntax errors. An independent calculation from the examples agrees with all 100 isolated calls across the 42 files.")
    rows = []
    for k,label in (("original","None"),("outputs","Answers"),("prompts","Calls"),("both","Both")):
        r = effects["transfer_t"]
        rows.append([label,*[r[g][k][v]["kept_mass"] for g in ("guarded","strict") for v in ("raw","masked")]])
    p.table("Qwen3 preservation in tenths. Raw out of 1,000 and Masked out of 200 in each pair.",
            ["Require","Raw","Masked","Strict Raw","Strict Masked"],rows)
    p.p("In the first pair of columns, invalid replies leave the installation in place. We asked after inspection what would change if credit also required accurate displayed answers, usable calls or both. Requiring both costs 15 points in each condition. Neither the contrast nor any repair changes. Both affected clarification tickets had already missed the requested mode.")
    p.h("A different question about the same files")
    p.p("All 22 files still matched the same mode on 28,064 further file and input pairs. A separate calculator agreed with the two references on all 646 earlier and 12,953 additional inputs. Extending the old checker beyond its domain gave 130 numeric discrepancies and 700 signed-zero spelling differences. No old label changed.")
    p.call("A boltons edit held 65 references in one group where the installation held two. Both returned [33]. These are measured list lengths before return. Peak memory and speed were not measured.")
    yield p

    b = read("extra_checks/bounds.json")
    f = b["full"]
    p = Sheet("stricter","engineering","Could a stricter test give Raw the lead?",
              "It can reverse the sign. No common file rule gives Qwen3 a five-point guarded gain on these projects.",
              ["extra_checks/BOUNDS.md","extra_checks/BOUND.md","extra_checks/bounds.json",
               "extra_checks/bounds.py","extra_checks/enumerate_rules.py"])
    check(sum(b["variable"].values())==233 and len(b["files"])==15 and
          sum(v["examples_fail"] for v in b["files"].values())==9,"variable file counts")
    p.p("Of 1,440 edits, 845 kept the exact file. Another 233 passed with 15 other files. Any of these can lose credit, with one verdict per task, installation and source across profiles and views. Exact copies, failures and invalid deliveries keep their scores. Repair stays at zero.")
    p.h("A calculation from seven files")
    p.p("Call a file’s working mass in tenths R for Raw and M for Masked. There are 1,000 tenths at risk in Raw and 200 in Masked. Rejecting that file adds 5M − R to the Raw minus Masked numerator over 1,000. Only seven files have a nonzero effect. Reject all files of one sign to attain each endpoint.")
    x = f["guarded"]["t"]["raw_masked"]
    by = {}
    for h,d in x["delta_if_rejected"].items():
        by.setdefault(b["files"][h]["uid"],[]).append(d)
    check(by.keys()=={"U04","U08","U10"} and sum(map(len,by.values()))==7,"file signs")
    rows = []
    for uid,name in (("U04","more-itertools"),("U08","colour"),("U10","boltons")):
        vals = sorted(by[uid])
        rows.append([name,", ".join(f"{n:+d}" for n in vals),sum(min(0,n) for n in vals),
                     sum(max(0,n) for n in vals)])
    p.table("Qwen3 changes from rejecting non-reference files, per 1,000.",
            ["Project","Changes","Minimum","Maximum"],rows)
    p.p("Start at −49 guarded and zero strict. With correct examples required, all files in the first two rows fail and their terms cancel. The last row stays free. That gives the Examples column below. In the last column identical files can lose credit on some trials and retain it on others.")
    rows = []
    for label,policy in (("Guarded","guarded"),("Strict","strict")):
        for c,name in (("raw_masked","Raw − Masked"),("count_masked","Count − Masked"),
                       ("posterior_raw","Posterior − Raw")):
            z = f[policy]["t"][c]
            def interval(a):
                return f"{a[0]} to {a[1]}"
            rows.append([label,name,*[interval([z["bounds"][r][k]["value"] for k in ("min","max")])
                                       for r in ("free","examples")],
                         interval([z["repeated_verdicts_relaxed"][k] for k in ("min","max")])])
    p.table("Qwen3 endpoints per 1,000. Divide by ten for percentage points.",
            ["Scoring","Contrast","File","Examples","Trial"],rows,left=2,groups=(4,),compact=True)
    p.p("All Granite contrasts are zero under each of 32,768 common rules checked independently. These post hoc limits allow tests chosen to favor either view.")
    p.call("Omit Python-Markdown and the guarded upper endpoint rises to 69/900. Requiring good examples caps it at 25/900. Other one-owner omissions do no better under guarded scoring.")
    yield p
