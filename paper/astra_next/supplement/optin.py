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
              ["optin/DESIGN.md","optin/results.json","optin/witnesses.md","optin_audit/verify.py"])
    p.p("A legacy and a migrating client both ask Jinja to parse the string 20. One needs 20 and the other 32. A single global default fails one of them. Knowing the label, we can pass base 16 just for the migrating client. This post hoc control uses eight libraries with known option names, values and client labels.")
    p.table("Two requests per input. Reached counts selected project tests that called the function.",
            ["Project","Inputs","Omitted","Conflict","Tests","Reached","Lost"],rows,groups=(8,))
    p.p("Lost counts incumbent tests broken by the revised default. Conflict counts inputs demanding opposite results. Of 561 inputs, 263 omit the option. We preserve all explicit arguments. Any function of input and project alone must miss at least one request per conflict. Both fixed installations attain that minimum.")
    data = []
    for key,label in (("keep","Keep"),("global","Global"),("optin","Opt-in"),("compat","Compatibility")):
        z = policies[key]
        data.append([label,z["legacy_errors"],z["new_errors"],z["test_losses"],z["joint_projects"]])
    p.table("Errors by client and test. A project must pass every check to count in the last column.",
            ["Policy","Legacy / 561","New / 561","Lost / 562","Pass / 8"],data)
    p.p("Keep and Global use the released and revised defaults. Opt-in keeps the release and explicitly routes the migrating client. Compatibility reverses these roles. Unlabelled project tests use the installed library in every policy. Reversing the order of tests, clients and fixtures left the results unchanged.")
    p.call("A boundary option can be lost on re-entry. In two constructed callbacks it took forwarding the client label into the nested call to reproduce both requested behaviors. These stress tests are separate from the 561 inputs.")
    return [p]
