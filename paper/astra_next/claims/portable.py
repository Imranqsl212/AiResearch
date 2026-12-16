"""Evidence needed to reproduce a fixed comparison and to run a new service."""
from ..record import check
from .register import RUN


def portable(r):
    base = "lab_js/results.json#/archived/"
    for k,name in (("t","Qwen3"),("g","Granite")):
        def effect(mode):
            return base+k+f"/cells/{mode}/guarded/posterior_minus_raw/success"
        a,b = [r.get(effect(m)) for m in ("one","edit")]
        plan = base+k+"/verification"
        z = r.get(plan)
        check(a[0]==a[1]==a[2] and b[0]<=b[1]<0<b[2]<a[1]
              and z["path"][0]==[b[0],b[2]] and z["path"][-1]==[b[1],b[1]],"incompatible interval")
        r.add("unchecked_files_"+k,
              f'{name} gained {a[1]/10:.1f} expected successes with One. Even the largest compatible '
              f'Edit gain is {b[2]/10:.1f} when the outcomes of {z["files"]} unique files on '
              f'{z["rows"]} assignments are unknown.',
              "JavaScript Posterior minus Raw, exact references and tested literal changes known",
              112,"assignments per view and output",RUN+"lab_js check",
              [effect("one"),effect("edit"),plan],
              "Retrospective bound conditional on this roster. Repeated files in one task have identical behavior. The editing gain itself can have either sign.",
              kind="bound")
    p = base+"t/verification"
    z = r.get(p)
    check(z["best_hindsight"]==z["first_negative"]==8 and z["subsets"][8]==[35,75582]
          and z["range_over_ties"]==[8,9],"ranking or subset count")
    r.add("verification_priority","Only 35 subsets of eight files force a decrease in Qwen3 Edit success. "
          "The ranking by reduction in interval width takes eight or nine files depending on ties.",
          "All subsets of size eight among 19 files without a control",75582,"subsets",
          RUN+"lab_js.verify",[p],
          "Post hoc. The archived test outcomes are revealed for each subset. No new program executions or future cost guarantees.",
          kind="bound")
    paths = [f"carryover/results.json#/waves/{p}_{k}" for p in ("transfer","js_transfer") for k in "tg"]
    waves = [r.get(path) for path in paths]
    check(sum(w["single_user_request_hashes_checked"] for w in waves)==5440 and
          [w["totals"]["earlier_alternative"] for w in waves]==[630,648,190,180] and
          all(w["totals"]["cache_tenths"]==w["totals"]["best_available_tenths"] for w in waves),
          "shared-session exposures")
    r.add("earlier_file","With shared history the other implementation would be available on 630/720 "
          "and 648/720 Python edit requests and on 190/280 and 180/280 JavaScript requests.",
          "Qwen3 then Granite within each language, one hypothetical history per roster",2000,
          "edit requests",RUN+"carryover.verify",paths,
          "Prior user messages only. The prepared requests each carry one message. No carryover in actual decisions is inferred.",
          kind="construction")
    opt = "optin/results.json#/"
    inputs,policy = [r.get(opt+item) for item in ("inputs","policies")]
    n,x = inputs["calls"],inputs["distinguishing"]
    check([n,x,inputs["called_tests"],inputs["selected_tests"]]==[561,150,45,562] and
          [policy[k]["joint_projects"] for k in ("keep","global","optin","compat")]==[0,0,8,2] and
          policy["optin"]["outer_errors"]==2 and policy["optin"]["forward_errors"]==0,
          "two-client workload")
    r.add("known_client",f"Serving both labels required different results for {x} of {n} inputs. "
          f"A keyword on the new side served all {2*n:,} requests and preserved every selected test.",
          "Two clients per input across eight known Python options",2*n,"requests",RUN+"optin.study",
          [opt+"inputs",opt+"policies",opt+"cases"],
          "Post hoc. The adapter knows the option name, settings and client. Outer-only forwarding failed on two extra callbacks.",
          kind="construction")
    g = policy["global"]
    r.add("other_callers",f'A global change failed {g["test_losses"]} of {inputs["called_tests"]} '
          f'calling tests. Explicit compatibility for the old client still failed {policy["compat"]["test_losses"]}.',
          f'{inputs["selected_tests"]} selected tests, including those without exposure',inputs["called_tests"],
          "tests reaching the function",RUN+"optin.study",[opt+"inputs",opt+"policies",opt+"cases"],
          "These project tests called the library directly. Only the two named clients used the adapter. "
          "This new workload neither changes pilot grades nor estimates the cost of updating callers.",
          kind="construction")
    grid = "independent/boundaries.json#/"
    earlier,new = [r.get(grid+"totals/"+v) for v in ("existing","grid")]
    check(earlier==dict(pairs=646,original_refused=1) and
          new==dict(pairs=12953,original_mismatch=830,original_values=130),"label grid")
    r.add("label_boundaries","The earlier checker declined one of 646 old input pairs. On additional "
          "pairs 130 differed numerically and 700 differed only in the spelling of zero. A separate "
          "calculator matched both pinned functions throughout.",
          "Ten Python projects, purposive stress inputs",new["pairs"],"additional input pairs",
          RUN+"independent.boundary",[grid+"totals",grid+"cases/U06/grid",grid+"cases/U10/grid"],
          "The old labels stand. The additional differences concern a secondary checker. The grid "
          "was constructed to concentrate boundary cases.")
    mat = "extra_checks/material.json#/"
    p = r.get(mat+"totals")
    check([p[k] for k in ("new_files","grid_pairs","batch_events")]==[22,28064,0] and
          p["file_types"]==dict(docstring=15,exact=20,same_syntax=3,other_syntax=4),"material")
    r.add("file_boundaries","All 22 distinct passing files differing from both reference files "
          "still agreed with their matched mode. Four differed in syntax beyond the docstring.",
          "Main Python transfer plus implementation tickets, one new grid per exact file",
          p["grid_pairs"],"file and input pairs",RUN+"extra_checks.material",
          [mat+"totals",mat+"files",mat+"by_wave",mat+"receipts"],
          "Repeated deliveries count once. A mode match can be wrong for the intended client. "
          "The labels compare returned values on finite grids.")
    ex = "extra_checks/example_returns.json#/"
    t,g = [r.get(ex+"by_wave/transfer_"+k) for k in "tg"]
    check([len(t["trials"]),t["accepted"],len(g["trials"]),g["accepted"]]==[88,502,0,576] and
          r.get(ex+"reference/affected")==0 and r.get(ex+"other/affected")==11,"affected files")
    r.add("new_examples","New errors in examples affected 88 of 502 Qwen3 and none of 576 Granite "
          "replies that passed for a Python mode.",
          "Python transfer, either mode under the strict grade",t["accepted"]+g["accepted"],
          "accepted deliveries",RUN+"extra_checks.recount_examples --sealed",
          [ex+"by_wave/transfer_t",ex+"by_wave/transfer_g",ex+"reference",ex+"other"],
          "Post hoc. Counts include repeats. Unsupported expressions and wrong outputs are separate. "
          "The printed examples in the submitted files were outside the original criterion.")
    impact = "extra_checks/impact.json#/"
    for label,difference in (("guarded",-49),("strict",0)):
        z = r.get(impact+"transfer_t/"+label)
        a,b = z["original"],z["both"]
        check(a["raw_minus_masked_per_thousand"]==b["raw_minus_masked_per_thousand"]==difference
              and a["raw"]["kept_mass"]-b["raw"]["kept_mass"]==150
              and a["masked"]["kept_mass"]-b["masked"]["kept_mass"]==30,"sensitivity")
    r.add("example_sensitivity","Requiring working examples reduces both Qwen3 preservation "
          "rates by 15 percentage points. The guarded contrast stays at −4.9 points.",
          "Python transfer Edit, 200 Raw and 40 Masked assignments",240,
          "assignments",RUN+"extra_checks.impact",
          [impact+"transfer_t",impact+"transfer_g",ex+"by_wave/transfer_t"],
          "Post hoc. Raw uses 1,000 tenths of expected working starts and Masked uses 200. "
          "The original criterion and scores are unchanged.")
    ctl = "optin/controls.json#/totals/"
    independent = "optin_audit/controls.json#/"
    keys = [ctl+s for s in "AB"]+[independent+"policies",independent+"distinct"]
    for s,miss in zip("AB",(199,204),strict=True):
        a = r.get(ctl+s)
        b = r.get(independent+"policies/"+s)
        check(a["projects"]["passed"]==b["project"]["passed"]==562 and
              a["calls"]["calls"]==b["ordinary"]["calls"]==561 and
              a["calls"]["new_errors"]==b["ordinary"]["migrating_errors"]==0 and
              a["calls"]["legacy_errors"]==b["ordinary"]["legacy_errors"]==150 and
              a["additional"]["calls"]==b["grid"]["calls"]==6701 and
              a["additional"]["new_errors"]==b["grid"]["migrating_errors"]==miss,"overfit control")
    r.add("incumbent_tests","Two fitted policies preserved all 562 tests and all 561 migrating "
          "calls. Each missed 150 legacy requirements on identical arguments.",
          "Eight Python option projects, two authored policies sharing seven functions",
          561,"legacy calls per policy",RUN+"optin.control",keys,
          "Existence example after test inspection. Their sentinel changes introspection. "
          "These constructed programs are outside the model comparison.",kind="construction")
    k = independent+"two_digit"
    ans = r.get(k)
    left,right = (len(ans[s+"_only_old"]) for s in "AB")
    check([left,right,ans["different_outside"],ans["outside"]]==[4,61,65,86] and
          len(ans["both_old"])+len(ans["both_new"])==25,"decimal disagreement")
    r.add("discriminating_inputs",f"Only {left*right} distinct unordered input pairs identify all "
          "four parsing rules. A single input can reject both fitted edits under a hexadecimal request.",
          "Jinja, 90 strings from 10 to 99, two fixed bases and two fitted rules",90*89//2,
          "pairs of distinct strings",RUN+"demo.clients",[k,"optin/controls.json#/cases/U06/two_digits"],
          "Finite domain, fixed four implementations. Identifying the implementation alone does not "
          "identify the intended client behavior.",kind="construction")
    q = "extra_checks/bounds.json#/"
    tables = [r.get(q+"full/"+policy+"/t/raw_masked") for policy in ("guarded","strict")]
    check(all(z["denominator"]==1000 and z["repair_difference"]==0 for z in tables) and
          [z["bounds"][rule][end]["value"] for z in tables for rule in ("free","examples")
           for end in ("min","max")]==[-127,20,-83,-24,-78,69,-34,25],"tightened grading")
    f = r.get(q+"files")
    check(len(f)==15 and sum(v["examples_fail"] for v in f.values())==9 and
          sum(sum(v["rows"].values()) for v in f.values())==233,"distinct passing files")
    r.add("common_grading","No common extra test on an otherwise passing non-reference file "
          "gives Qwen3 a five-point guarded preservation gain. Raw minus Masked ranges "
          "from −12.7 to +2.0 points, or −8.3 to −2.4 if all bad examples must fail.",
          "Guarded Edit in ten Python projects, 15 non-reference files shared across views",
          1<<len(f),"file rules",RUN+"extra_checks.reconcile_bounds",
          [q+k for k in ("files","full/guarded/t/raw_masked","full/strict/t/raw_masked",
                         "full/guarded/g/raw_masked","omit_owner/guarded/t")],
          "Post hoc, 200 Raw and 40 Masked assignments per profile. Fix exact copies, failures and "
          "invalid handling. The strict upper endpoint is +6.9. Dropping Python-Markdown gives "
          "a guarded upper endpoint of +69/900. All repairs stay at zero.",kind="bound")
    trace = "call_trace/results.json#/"
    groups = r.get(trace+"groups")
    p,q = [groups[k+"_pytest"] for k in ("release","alternate")]
    check([p["events"],q["events"]]==[148,153] and
          all(z["calling"]==88 and not z.get("first_visible",0) and
              z["opaque"]==35 and not z.get("opaque_same_first_type",0) for z in (p,q)) and
          r.get(trace+"static")==dict(expected=65,found=65,nodes=88,with_triple=60),"call tracing")
    r.add("typed_overlap","No pytest call matched the first argument of a displayed sample or literal "
          "docstring example in both type and value. Nine separate doctest calls were visible.",
          "88 calling pytest nodes on the released and alternative functions, 148 and 153 calls",
          p["events"]+q["events"],"invocations",RUN+"call_trace.reconcile",
          [trace+k for k in ("groups","static","nonliteral_or_raise","matched","expanded")],
          "Runtime audit after the static check. The first argument was an iterator or a custom object "
          "on 35 calls per behavior, distinct in type from the literals. No conclusion on semantic "
          "similarity, familiarity or all paths through other implementations.")
