"""Consequences of real changes with and without an internal caller."""
from ..record import check
from .schema import Sheet, read


def defaults():
    d = read("release_calls/comparison.json")
    w = read("default_audit/totals.json")
    n = d["all_references"]
    p = Sheet("released-defaults","engineering","What if the default really changed?",
              "Six functions changed across five pairs of released versions. A client switch can work while many old calls change.",
              ["release_calls/README.md","release_calls/SOURCES.md",
               "release_calls/oracle.json","release_calls/comparison.json","default_audit/README.md"])
    check(not d["differences"] and n==648 and d["inputs"]==108,"release predictions")
    p.p("An AI scout searched published changes without viewing the editor or its results. A second context read the source and tests before execution. It chose 12 predicted differences and six controls per function. All 648 outcomes matched the predictions. These include expected exceptions. This sample cannot estimate how often defaults matter.")
    p.table("The same 18 inputs per function ran on both versions with three settings",
            ["Package","Function","From","To","Default change"],[
             ["jsons","Date serializer","1.4.2","1.5.0","Keep fractions"],
             ["dycw-utilities","String lookup","0.106.4","0.107.0","Ignore case"],
             ["dycw-utilities","Mapping merge","0.106.4","0.107.0","Ignore case"],
             ["RapidFuzz","QRatio","2.15.1","3.0.0","No preprocessing"],
             ["ftfy","fix_text","3.4.0","4.0.0","NFKC to NFC"],
             ["PyYAML","dump_all","3.13","5.1","Auto to block"]],5)
    p.p("Both directions matter. Without an option the migrating client wants the other release. With an explicit option the client still expects the installed behavior. Test one edited function at a time. A legacy client wants the original results on every call. Of the 216 legacy omissions, 191 returned values. The others raised.")
    rows = []
    def rate(a,b):
        return f"{a}/{b}"
    for key,name in (("unchanged","Keep"),("target","Other release"),("global","Edit default"),
                     ("local","Client option"),("tool","Best proposal")):
        x=w[key]
        rows.append([name,rate(x["pass"],x["directions"]),
                     rate(x["omitted_correct"],x["omitted_total"]),
                     rate(x["explicit_correct"],x["explicit_total"]),
                     rate(x["omitted_legacy_changed_returns"],x["omitted_returns_before"])])
    p.table("Switches passing both tests, target matches, explicit matches and changed legacy returns",
            ["Procedure","Pass","Omitted","Explicit","Changed"],rows)
    p.p("The tool proposed 19 edits in only three directions. Give it the best on all checks. The final row shows those call counts and requires a proposal to pass a direction. Both named interventions know the option and value. A separate reader reconstructed all 3,618 outcomes on these inputs. Reversing call order reproduced them.")
    p.call("The global edit turned 13 earlier returns into exceptions and changed 114 other returns. Passing an option locally leaves legacy calls unchanged by construction. The comparison assumes that the caller and new setting are known.")
    yield p

    d = read("release_calls/caller.json")
    p = Sheet("release-caller","engineering","How did a lookup break a merge?",
              "A caller explicitly requested an insensitive merge. Reverting the lookup default silently changed the answer.",
              ["release_calls/CALLER.md","release_calls/caller.json","release_calls/grid.json.gz",
               "release_calls/caller.py","release_calls/SOURCES.md"])
    p.p('Merge {"A": 1} with {"a": 2} in dycw-utilities 0.107.0. With case_sensitive=False, only the second entry survives. Restore case sensitivity by default in one_str. The merge still requests insensitive behavior, yet both entries survive. All 54 direct lookup checks passed for the migration.')
    p.h("One missing argument")
    p.p("The insensitive branch looks for a key to remove. Release 0.106.4 passed False internally. Release 0.107.0 omitted the argument because lookup ignored case by default. The helper inherited the edit. The unedited merge changed on 9/18 omitted and 9/18 explicit False calls. Restoring both defaults still lost the nine explicit calls.")
    p.p("After inspecting these results we varied three sites per release. Vary each public default independently. Inside the helper pass True, pass False or omit the argument. Score each program against its chosen public defaults and both explicit settings. The second block merges one-entry dictionaries on all 144 ordered pairs of 12 strings, including Unicode cases.")
    check(d["programs"]==24 and d["passing"]==12 and sum(d["totals"].values())==13008,
          "caller grid")
    p.table("Failures out of 542 checks per program, grouped across both releases",
            ["Internal lookup","Merge default","Programs","Direct /108","Pairs /432","Project /2"],[
            ["Insensitive","Either",12,0,0,0],
            ["Sensitive","Sensitive",6,9,10,1],
            ["Sensitive","Insensitive",6,18,20,1]],2)
    p.p("One project example with explicit False detects all 12 failing programs. We extracted the two settings and expected returns from an upstream test. We did not run the rest of that suite. Results match in both call orders across 13,008 calls.")
    costs = {(v["lookup"],v["merge"],v["host"]):v["minimum"] for v in d["changes"]}
    p.table("Fewest changed sites passing all checks in this family",
            ["Lookup","Merge","From 0.106.4","From 0.107.0"],[
                ["Strict" if x else "Ignore case","Strict" if y else "Ignore case",
                 costs[x,y,0],costs[x,y,1]] for x in (True,False) for y in (True,False)],2)
    p.call("Changing both defaults suffices in the forward direction. The reverse migration also requires restoring the internal argument. This count concerns only these three sites and tests.")
    yield p
