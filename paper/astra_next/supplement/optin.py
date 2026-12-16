"""A two-client control in the eight libraries with a documented option."""
from .schema import Sheet,read
from ..record import check


def optin():
    s = read("optin/results.json")
    x,policies = s["inputs"],s["policies"]
    check(s["orders_match"] and s["processes"]==64 and x["calls"]==561 and
          x["selected_tests"]==562 and x["called_tests"]==45,"package coverage")
    names = ["inflection","more-itertools","Python-Markdown","Jinja","TextBlob","colour","python-slugify","boltons"]
    rows = []
    for label,item in zip(names,s["cases"].values(),strict=True):
        a,b = item["inputs"],item["policies"]
        check(b["optin"]["joint_projects"]==1 and b["global"]["test_losses"]==a["node_examples"],
              "legacy test witnesses")
        rows.append([label,a["calls"],b["optin"]["extra_keywords"],a["distinguishing"],
                     a["selected_tests"],a["called_tests"],a["node_examples"]])
    rows.append(["Overall",*[sum(r[i] for r in rows) for i in range(1,7)]])
    p = Sheet("optin","engineering","Which client needs the new default?",
              "Passing the option at the boundary served both callers. Unidentified users still got the installed default.",
              ["optin/DESIGN.md","optin/results.json","optin/witnesses.md","optin_audit/verify.py","optin/CONTROL-RESULTS.md"])
    p.p("Parsing the string 20 in Jinja, one client needs 20 and the other 32. Supply base 16 just for the latter. This post hoc experiment assumes known options and client labels.")
    p.table("Two requests per input. Reached counts selected project tests that called the function.",
            ["Project","Inputs","Omitted","Conflict","Tests","Reached","Lost"],rows,groups=(8,),compact=True)
    p.p("Lost counts tests broken by the revised default. Of 561 calls, 263 omit the option. We preserve explicit arguments. A function of input and project alone must miss at least one client per conflict. Both defaults attain this minimum.")
    data = []
    for key,label in (("keep","Keep"),("global","Global"),("optin","Opt-in"),("compat","Compatibility")):
        z = policies[key]
        data.append([label,z["legacy_errors"],z["new_errors"],z["test_losses"],z["joint_projects"]])
    for key,f in read("optin/controls.json")["totals"].items():
        x,y = f["calls"],f["projects"]
        check([x["legacy_errors"],x["new_errors"],y["passed"],y["all_passed"]]==[150,0,562,8],
              "test control")
    data.append(["Fitted A or B",x["legacy_errors"],x["new_errors"],y["tests"]-y["passed"],0])
    p.table("Errors by client and test. A project must pass every check to count in the last column.",
            ["Policy","Legacy / 561","New / 561","Lost / 562","Pass / 8"],data,compact=True)
    p.p("Opt-in routes the new client on the release. Compatibility routes the old one on the revision. Project tests call the library directly. Reversing the order of tests and clients gave identical results for the first four rows.")
    p.p("Two rules fitted after inspection use only argument properties. Both meet every migration check and incumbent test, yet fail on all legacy conflicts. Only Jinja differs. They disagree on 65 of 90 two-digit strings. Try 13 and 60 in demo/clients.html.")
    p.call("Two extra examples require passing the option into a nested call from a callback. Supplying the option only at the outer call fails.")
    return [p]
