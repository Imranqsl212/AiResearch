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
