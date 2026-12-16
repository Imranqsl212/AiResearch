"""Before and after changes of default in five published releases."""
from ..record import check
from .register import RUN


def defaults(r):
    t = "default_audit/totals.json#/"
    p = "release_calls/comparison.json#/"
    g = "release_calls/caller.json#/"
    a,b,c = [r.get(t+k) for k in ("global","local","tool")]
    check(a["pass"]==b["pass"]==12 and c["pass"]==0 and c["available"]==3 and
          r.get(p+"summary/candidates")==19 and r.get(p+"directions")==12, "direct pass")
    check(r.get(p+"all_references")==648 and not r.get(p+"differences") and
          r.get(p+"executions")==3618,"source checks")
    r.add("release_oracle","The 648 predictions fixed before execution matched all 648 observations.",
          "Six functions in five pairs of releases, 18 inputs per function",648,"calls across two versions and three keyword settings",
          RUN+"release_calls.score",[p+"all_references",p+"observed_match",p+"differences"],
          "An AI reader selected expected differences and controls. Expected exception classes are scored. No model was evaluated.")
    r.add("release_proposals","Changing a named default or passing it for one client passed 12/12 direct migrations each. The pilot tool offered 19 changes in three directions and passed 0/12.",
          "Two directions per function, one public API edited at a time",12,"directions",
          RUN+"release_calls.score",[p+"summary",t+"tool",t+"local",t+"global"],
          "Five selected release pairs. The first two procedures know the requested option and value. No candidate counts as an unsuccessful direction.")
    check(a["omitted_returns_before"]==191 and a["omitted_legacy_changed_returns"]==127 and
          a["omitted_legacy_returns_to_raises"]==13 and b["omitted_legacy_changes"]==0,"legacy changes")
    r.add("prior_returns","The global default edit changed 127/191 formerly returning calls, including 13 that raised a new exception.",
          "Omitted settings on the same releases and inputs",191,"legacy calls that returned a value",
          RUN+"default_audit.verify",[t+"global",t+"local",t+"target"],
          "Deliberate contrasts in 12 of 18 inputs per task. Legacy means a client requiring the original return. The local intervention assumes a separate unchanged client.")
    rows=r.get(p+"other_callers")
    x,=[k for k in rows if k["installed"]=="new" and k["changed"]=="one_str" and k["policy"]=="global"]
    check([len(x["errors"][m]) for m in ("omitted","explicit_old","explicit_new")]==[9,0,9],
          "one helper")
    r.add("reversed_keyword","Restoring the lookup default alone altered 18/54 merge calls on 0.107.0, including 9/18 explicit False calls.",
          "The other function in dycw-utilities",54,"merge calls",
          RUN+"release_calls.score",[p+"other_callers",p+"examples"],
          "These are calls to the unedited neighbor. An explicit keyword on the public merge did not reach its internal lookup.")
    costs=r.get(g+"changes")
    check(r.get(g+"passing")==12 and r.get(g+"programs")==24 and
          sum(r.get(g+"totals").values())==13008 and [c["minimum"] for c in costs]==[2,1,1,0,0,1,2,3],
          "three-site search")
    r.add("transfer_sites","All 12 variants with insensitive internal lookup passed. The reverse migration needed three changed sites and the forward migration two.",
          "Two host releases and 12 combinations per host",24,"programs",
          RUN+"release_calls.caller",[g+"table",g+"totals",g+"changes"],
          "Post hoc. Counts concern only these two public defaults and the keyword argument at their one shared call site.")

    f = "release_defaults/counts.json#/"
    check(r.get(f+"archives")==234 and r.get(f+"intervals/include")==147 and
          r.get(f+"metrics/aligned/functions")==7157 and r.get(f+"metrics/comparable/functions")==2438 and
          r.get(f+"metrics/changes/functions")==21 and r.get(f+"metrics/changes/packages")==10 and
          r.get(f+"counts/parameters")==30 and r.get(f+"counts/boolean_parameters")==0 and
          r.get(f+"counts/radix_parameters")==0 and
          all(r.get(f+"metrics/"+direction+"_full/functions")==0 for direction in ("forward","reverse")),
          "distribution scan")
    r.add("released_scope","Among 21 changed functions in ten packages, none of 30 changed parameters used either supported edit. No proposal reproduced a full target in either direction.",
          "Calendar snapshots of 96 chosen Python distributions with 147 included adjacent comparisons",
          2438,"aligned function pairs with comparable scalar defaults",
          RUN+"release_defaults.report",[f+"metrics",f+"counts",f+"intervals",f+"archives"],
          "Syntax only. No observations measure selection performance for in-family changes.")
